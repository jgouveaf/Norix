import { readdir, stat } from "node:fs/promises";
import { freemem, totalmem } from "node:os";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { join } from "node:path";
import { prisma } from "@/lib/db";
import { installedModels } from "@/lib/native-engine";
import releases from "../../../releases.json";

async function backupStatus() {
  if (process.env.NEXUS_DEV === "1") return "Desativado em desenvolvimento";
  if (process.env.DATABASE_URL !== "file:./nexusai.db") return "Banco alternativo";
  try {
    const dir = join(process.cwd(), "..", ".nexus-local", "backups");
    const files = await readdir(dir);
    const last = files.filter(f => /^nexus-\d{8}-\d{6}-\d{6}\.zip$/.test(f)).sort().at(-1);
    if (files.includes("error.txt")) return "Falha na última tentativa";
    return last ? (await stat(join(dir, last))).mtime.toLocaleString("pt-BR") : "Sem cópia";
  } catch { return "Indisponível"; }
}

async function gpu() {
  if (process.platform !== "win32" || !process.env.SystemRoot) return "Indisponível";
  try {
    const path = join(process.env.SystemRoot, "System32", "nvidia-smi.exe");
    const {stdout} = await promisify(execFile)(path, ["--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"], {windowsHide:true, timeout:2500});
    const [used,total] = stdout.split("\n")[0].split(",").map(Number);
    if (total > 0) return used + " / " + total + " MiB";
  } catch {}
  return "Indisponível";
}

async function queryEngine() {
  const start = performance.now();
  const models = await installedModels();
  return { models, ms: Math.round(performance.now() - start) };
}

export default async function Overview() {
  const [engine, users, chats, interrupted, backup, vram] = await Promise.all([
    queryEngine().catch(() => null),
    prisma.user.count(), prisma.chat.count(),
    prisma.message.count({ where: { role: "assistant", content: { endsWith: "[Resposta interrompida]" } } }),
    backupStatus(), gpu(),
  ]);
  const metrics = [
    ["RAM livre do PC", (freemem()/2**30).toFixed(1) + " / " + (totalmem()/2**30).toFixed(1) + " GiB"],
    ["VRAM em uso no PC", vram],
    ["Contas", users], ["Conversas", chats], ["Respostas marcadas como interrompidas", interrupted],
    ["Consulta ao catálogo local", engine ? engine.ms + " ms" : "Motor indisponível"],
    ["Último backup local", backup],
    ["Versões disponíveis", engine?.models.join(", ") || "Nenhuma"],
  ];
  return <section className="mt-6">
    <h2 className="font-semibold">Saúde da Nivulora {releases[0].version}</h2>
    <dl className="mt-3 grid gap-3 sm:grid-cols-3">
      {metrics.map(([label, value]) => <div key={label} className="rounded-xl border border-white/10 p-4">
        <dt className="text-sm text-zinc-400">{label}</dt><dd className="mt-2 break-words">{value}</dd>
      </div>)}
    </dl>
  </section>;
}
