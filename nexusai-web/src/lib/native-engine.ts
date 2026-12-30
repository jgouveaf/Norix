const base = new URL(process.env.NEXUS_ENGINE_URL || "http://127.0.0.1:8002");
if (!["localhost", "127.0.0.1", "[::1]"].includes(base.hostname) || base.protocol !== "http:") {
  throw new Error("NEXUS_ENGINE_URL deve apontar para HTTP local.");
}

export const engineUrl = (path: string) => new URL(path, base).toString();

export function engineHeaders() {
  const token = process.env.NEXUS_ENGINE_TOKEN;
  if (!token || token.length < 32) throw new Error("Configure NEXUS_ENGINE_TOKEN no .env.");
  return { "X-Nexus-Token": token };
}

export async function installedModels(): Promise<string[]> {
  const response = await fetch(engineUrl("/api/tags"), { headers: engineHeaders(), cache: "no-store", signal: AbortSignal.timeout(6000) });
  if (!response.ok) throw new Error("Motor Nivulora indisponível.");
  const data = await response.json() as { models?: { name?: string }[] };
  return (data.models || []).map(m => m.name).filter((name): name is string => !!name);
}
