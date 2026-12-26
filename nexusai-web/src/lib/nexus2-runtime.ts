const runtime = "http://127.0.0.1:8010";

export async function nexus2Request(path: string, init?: RequestInit): Promise<Response> {
  if (process.env.NEXUS_DEV === "1") return new Response(null, { status: 403 });
  const token = process.env.NEXUS_ENGINE_TOKEN;
  if (!token || token.length < 32) throw new Error("Token local do Nexus 2.0 ausente.");
  return fetch(runtime + path, {
    ...init,
    headers: { "X-Nexus-Token": token, "Content-Type": "application/json", ...init?.headers },
    cache: "no-store",
    signal: AbortSignal.timeout(15_000),
  });
}
