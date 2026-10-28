const localApi = "http://127.0.0.1:4000";

export async function GET(_request: Request, { params }: { params: Promise<{ id: string }> }): Promise<Response> {
  const { id } = await params;
  if (!/^[a-f0-9-]{36}$/i.test(id)) return Response.json({ error: "Report not found." }, { status: 404 });
  const origin = process.env.TRUTHLENS_API_URL ?? (process.env.NODE_ENV === "development" ? localApi : null);
  if (!origin) return Response.json({ error: "The verification service is not configured on this deployment." }, { status: 503 });
  try {
    const upstream = await fetch(`${origin}/api/analyses/${id}`, { signal: AbortSignal.timeout(10000) });
    return new Response(upstream.body, { status: upstream.status, headers: { "content-type": "application/json" } });
  } catch {
    return Response.json({ error: "The verification service is unavailable." }, { status: 503 });
  }
}
