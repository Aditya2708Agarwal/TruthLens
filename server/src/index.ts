import { randomUUID } from "node:crypto";
import cors from "cors";
import express from "express";
import mongoose from "mongoose";
import { z } from "zod";
import type { Claim, VerificationReport } from "../../lib/types";
import { extractClaims } from "./claims";
import { currentReportScore, makeReport, summarizeReport, type MlResult } from "./report";

const app = express();
const port = Number(process.env.TRUTHLENS_API_PORT ?? 4000);
const mongoUri = process.env.MONGODB_URI ?? "mongodb://127.0.0.1:27017/truthlens";
const mlServiceUrl = process.env.ML_SERVICE_URL ?? "http://127.0.0.1:8000";
const origins = (process.env.CLIENT_ORIGINS ?? "http://localhost:3000,http://127.0.0.1:3000").split(",");

const ReportModel = mongoose.model("VerificationReport", new mongoose.Schema({
  id: { type: String, required: true, unique: true },
  report: { type: mongoose.Schema.Types.Mixed, required: true },
}, { timestamps: true }));

const analyzeSchema = z.object({
  question: z.string().trim().max(2000).optional(),
  response: z.string().trim().min(40).max(12000),
  mode: z.enum(["general", "academic", "uploaded"]).default("general"),
});

app.use(cors({ origin: origins }));
app.use(express.json({ limit: "20kb" }));

app.get("/health", async (_request, response) => {
  let ml = "unavailable";
  try {
    const check = await fetch(`${mlServiceUrl}/health`, { signal: AbortSignal.timeout(2000) });
    if (check.ok) ml = "available";
  } catch { /* health reports the unavailable dependency */ }
  response.json({ status: "ok", database: mongoose.connection.readyState === 1 ? "connected" : "unavailable", ml });
});

app.post("/api/analyses", async (request, response) => {
  const parsed = analyzeSchema.safeParse(request.body);
  if (!parsed.success) {
    response.status(400).json({ error: "Enter an AI response between 40 and 12,000 characters.", details: parsed.error.flatten() });
    return;
  }
  if (parsed.data.mode === "uploaded") {
    response.status(422).json({ error: "Uploaded Sources is not ready yet. Choose General or Research / Academic." });
    return;
  }
  const candidates = extractClaims(parsed.data.response);
  if (candidates.length > 20) {
    response.status(422).json({ error: "This response has more than 20 checkable statements. Split it into smaller sections so every statement is assessed." });
    return;
  }
  if (!candidates.length) {
    response.status(422).json({ error: "No checkable statements were found. Try a response with complete factual sentences." });
    return;
  }
  try {
    const mlResponse = await fetch(`${mlServiceUrl}/verify`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ claims: candidates.map(({ id, text }) => ({ id, text })), mode: parsed.data.mode, question: parsed.data.question }),
      signal: AbortSignal.timeout(300000),
    });
    if (!mlResponse.ok) throw new Error(`ML service returned ${mlResponse.status}`);
    const result = await mlResponse.json() as MlResult;
    if (!Array.isArray(result.claims) || result.claims.length !== candidates.length) throw new Error("ML response did not match extracted claims");
    const positions = new Map(candidates.map(({ id, start, end }) => [id, { start, end }]));
    result.claims = result.claims.map((claim: Claim) => ({ ...claim, ...positions.get(claim.id) }));
    let uncertainty: { status: "not_configured" | "completed" | "failed"; score: number | null } = { status: "not_configured", score: null };
    if (parsed.data.question) {
      try {
        const uqResponse = await fetch(`${mlServiceUrl}/uncertainty`, {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ question: parsed.data.question, response: parsed.data.response }),
          signal: AbortSignal.timeout(30000),
        });
        if (!uqResponse.ok) throw new Error(`UQLM service returned ${uqResponse.status}`);
        uncertainty = await uqResponse.json() as typeof uncertainty;
      } catch {
        uncertainty = { status: "failed", score: null };
      }
    }
    const report = makeReport({ id: randomUUID(), question: parsed.data.question, response: parsed.data.response, mode: parsed.data.mode, result, uncertainty });
    await ReportModel.create({ id: report.id, report });
    response.status(201).json({ id: report.id, report });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Unknown verification error";
    response.status(503).json({ error: "Analysis is temporarily unavailable. Check that the verification service and database are running.", detail: message });
  }
});

app.get("/api/analyses", async (request, response) => {
  const limit = Number(request.query.limit ?? 20);
  const offset = Number(request.query.offset ?? 0);
  if (!Number.isInteger(limit) || limit < 1 || limit > 50 || !Number.isInteger(offset) || offset < 0 || offset > 10000) {
    response.status(400).json({ error: "Invalid report history pagination." });
    return;
  }
  try {
    const records = await ReportModel.aggregate<{ report: VerificationReport }>([
      { $sort: { createdAt: -1, _id: -1 } },
      { $skip: offset },
      { $limit: limit + 1 },
      { $project: {
        _id: 0, "report.id": 1, "report.question": 1, "report.response": 1,
        "report.createdAt": 1, "report.mode": 1, "report.claims.verdict": 1,
      } },
    ]);
    response.json({
      items: records.slice(0, limit).map((record) => summarizeReport(record.report)),
      hasMore: records.length > limit,
      nextOffset: offset + Math.min(records.length, limit),
    });
  } catch {
    response.status(503).json({ error: "Report history is unavailable. Check the database connection." });
  }
});

app.get("/api/analyses/:id", async (request, response) => {
  if (!/^[a-f0-9-]{36}$/i.test(request.params.id)) {
    response.status(404).json({ error: "Report not found." });
    return;
  }
  try {
    const record = await ReportModel.findOne({ id: request.params.id }).lean();
    if (!record) response.status(404).json({ error: "Report not found." });
    else response.json(currentReportScore(record.report as ReturnType<typeof makeReport>));
  } catch {
    response.status(503).json({ error: "Report storage is unavailable." });
  }
});

async function start() {
  await mongoose.connect(mongoUri, { serverSelectionTimeoutMS: 5000 });
  app.listen(port, () => console.log(`TruthLens API ready at http://localhost:${port}`));
}

start().catch((error) => { console.error("TruthLens API could not start:", error); process.exitCode = 1; });
