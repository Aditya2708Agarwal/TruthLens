const localApi = "http://127.0.0.1:4000";

function apiOrigin(): string | null {
  return process.env.TRUTHLENS_API_URL ?? (process.env.NODE_ENV === "development" ? localApi : null);
}

export async function GET(request: Request): Promise<Response> {
  const origin = apiOrigin();
  if (!origin) return Response.json({ error: "The report service is not configured on this deployment." }, { status: 503 });
  try {
    const query = new URL(request.url).search;
    const upstream = await fetch(`${origin}/api/analyses${query}`, { signal: AbortSignal.timeout(10000) });
    return new Response(upstream.body, { status: upstream.status, headers: { "content-type": "application/json" } });
  } catch {
    return Response.json({ error: "Report history is unavailable. Start the API and database, then retry." }, { status: 503 });
  }
}

export async function POST(request: Request): Promise<Response> {
  const origin = apiOrigin();
  if (!origin) return Response.json({ error: "The verification service is not configured on this deployment." }, { status: 503 });
  const body = await request.text();
  if (body.length > 20000) return Response.json({ error: "The response is too long." }, { status: 413 });
  try {
    const upstream = await fetch(`${origin}/api/analyses`, {
      method: "POST", headers: { "content-type": "application/json" }, body,
      signal: AbortSignal.timeout(305000),
    });
    return new Response(upstream.body, { status: upstream.status, headers: { "content-type": "application/json" } });
  } catch {
    return Response.json({ error: "The verification service is unavailable. Start the API and ML service, then retry." }, { status: 503 });
  }
}
