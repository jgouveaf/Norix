import { spawn } from "node:child_process";
import { currentUser } from "@/lib/auth";

let reading = false;
const error = (error: string, status: number) => Response.json({ error }, { status });

function parse(bytes: Buffer, ext: string) {
  return new Promise<{text: string; partial: boolean}>((resolve, reject) => {
    const windows = process.platform === "win32";
    const child = spawn(windows ? "py" : "python3", [
      ...(windows ? ["-3.12"] : []), "-X", "utf8", "native_engine/read_file.py", ext
    ], { timeout: 15000, windowsHide: true, stdio: ["pipe", "pipe", "ignore"] });
    let output = "";
    child.stdout.setEncoding("utf8").on("data", chunk => { output += chunk; });
    child.once("error", reject);
    child.stdin.on("error", () => child.kill());
    child.stdin.end(bytes);
    child.once("close", code => {
      if (code !== 0) return reject();
      try { resolve(JSON.parse(output)); } catch { reject(); }
    });
  });
}

export async function POST(request: Request) {
  if (!await currentUser()) return error("Entre na sua conta.", 401);
  const ext = new URL(request.url).searchParams.get("ext") || "";
  if (!/^[a-z]{1,5}$/.test(ext)) return error("Extensão inválida.", 400);
  const length = Number(request.headers.get("content-length"));
  if (!Number.isInteger(length) || length < 1 || length > 2000000) return error("Envie até 2 MB.", 413);
  if (reading) return error("Outra leitura em andamento. Tente novamente.", 429);
  const bytes = Buffer.from(await request.arrayBuffer());
  if (reading) return error("Outra leitura em andamento. Tente novamente.", 429);
  reading = true;
  try {
    return Response.json(await parse(bytes, ext), { headers: { "Cache-Control": "no-store" } });
  } catch {
    return error("Sem texto legível. Verifique o formato, a proteção do arquivo e a instalação do leitor local. PDF exige texto e até 60 páginas.", 422);
  } finally { reading = false; }
}
