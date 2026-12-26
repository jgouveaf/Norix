"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

type Event = { agent: string; kind: string; message: string; iteration: number; created_at: string };
type Task = { state: { task_id: string; status: string; iteration: number; open_issues: string[]; artifacts: { path: string; description: string }[] }; events: Event[] };

export default function TaskPanel() {
  const [goal, setGoal] = useState("");
  const [research, setResearch] = useState(false);
  const [pageMode, setPageMode] = useState(true);
  const [taskId, setTaskId] = useState<string | null>(null);
  const [task, setTask] = useState<Task | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [sandbox, setSandbox] = useState<{ sandbox_ready: boolean; detail: string } | null>(null);
  const [checkingSandbox, setCheckingSandbox] = useState(false);
  const status = task?.state.status;
  const statusLabel: Record<string, string> = {
    RUNNING: "Em execução", APPROVED: "Aprovada", BLOCKED: "Bloqueada",
    WAITING_APPROVAL: "Aguardando aprovação",
  };

  useEffect(() => {
    const timer = setTimeout(() => setTaskId(localStorage.getItem("nexus2-last-task")), 0);
    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    let active = true;
    async function check() {
      try {
        const response = await fetch("/api/tasks/status");
        const data = await response.json();
        if (active) setSandbox({ sandbox_ready: response.ok && data.sandbox_ready === true,
          detail: data.detail || data.error || "Não foi possível verificar o sandbox." });
      } catch {
        if (active) setSandbox({ sandbox_ready: false, detail: "Runtime Nexus 2.0 indisponível." });
      }
    }
    void check();
    return () => { active = false; };
  }, []);

  async function refreshSandbox() {
    setCheckingSandbox(true);
    try {
      const response = await fetch("/api/tasks/status");
      const data = await response.json();
      setSandbox({ sandbox_ready: response.ok && data.sandbox_ready === true,
        detail: data.detail || data.error || "Não foi possível verificar o sandbox." });
    } catch {
      setSandbox({ sandbox_ready: false, detail: "Runtime Nexus 2.0 indisponível." });
    } finally { setCheckingSandbox(false); }
  }

  useEffect(() => {
    if (!taskId) return;
    let active = true;
    const poll = async () => {
      try {
        const response = await fetch(`/api/tasks/${taskId}`);
        if (response.status === 404) return;
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Falha ao consultar a tarefa.");
        if (active) setTask(data);
      } catch (cause) {
        if (active) setError(cause instanceof Error ? cause.message : "Falha ao consultar a tarefa.");
      }
    };
    void poll();
    const timer = setInterval(() => { if (!status || status === "RUNNING") void poll(); }, 2000);
    return () => { active = false; clearInterval(timer); };
  }, [taskId, status]);

  async function submit() {
    if (busy || status === "RUNNING" || (!pageMode && !sandbox?.sandbox_ready) || goal.trim().length < 3) return;
    setBusy(true); setError(""); setTask(null); setTaskId(null);
    try {
      const response = await fetch("/api/tasks", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ goal: goal.trim(), research: !pageMode && research, static: pageMode }) });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Não foi possível iniciar a tarefa.");
      localStorage.setItem("nexus2-last-task", data.task_id);
      setTaskId(data.task_id);
      setGoal("");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Falha ao iniciar.");
    } finally { setBusy(false); }
  }

  return <main className="min-h-dvh bg-[#0c0d10] px-5 py-8 text-zinc-100">
    <div className="mx-auto max-w-3xl">
      <Link href="/" className="text-sm text-indigo-300 hover:underline">← Voltar ao chat</Link>
      <h1 className="mt-7 text-3xl font-semibold">Nexus 2.0 · Equipe local</h1>
      <select aria-label="Tipo de tarefa" className="mt-5 rounded-lg bg-zinc-800 p-3" value={pageMode ? "page" : "docker"} onChange={e => setPageMode(e.target.value === "page")}>
        <option value="page">Página informativa</option><option value="docker">Projeto com Docker</option>
      </select>
      {pageMode ? <p className="mt-3 text-sm text-zinc-400">O modelo local cria título, introdução e até seis cartões em um layout fixo. A equipe revisa a página antes do download. Sem scripts ou pesquisa externa.</p> :
      <div className="mt-5 flex items-center justify-between gap-3 rounded-xl border border-white/10 bg-[#191a20] p-3 text-sm">
        <span className={sandbox?.sandbox_ready ? "text-emerald-300" : "text-amber-300"}>{sandbox ? sandbox.detail : "Verificando o sandbox..."}</span>
        <button type="button" onClick={refreshSandbox} disabled={checkingSandbox} className="shrink-0 rounded-lg border border-white/20 px-3 py-1.5 disabled:opacity-50">{checkingSandbox ? "Verificando..." : "Verificar novamente"}</button>
      </div>}
      <div className="mt-7 rounded-2xl border border-white/10 bg-[#191a20] p-5">
        <label htmlFor="goal" className="block text-sm font-medium">O que a equipe deve criar?</label>
        <textarea id="goal" value={goal} onChange={event => setGoal(event.target.value)} maxLength={pageMode ? 800 : 12000} rows={4}
          placeholder="Ex.: Crie uma landing page simples para meu projeto" className="mt-3 w-full rounded-xl border border-white/15 bg-[#101116] p-3 text-sm outline-none focus:border-indigo-400" />
        {!pageMode && <label className="mt-3 flex items-center gap-2 text-sm text-zinc-300"><input type="checkbox" checked={research} onChange={event => setResearch(event.target.checked)} />Pesquisar documentação com SearXNG local</label>}
        {pageMode && goal.length > 800 && <p>Reduza o pedido para 800 caracteres.</p>}
        <button onClick={submit} disabled={busy || status === "RUNNING" || (pageMode ? goal.length > 800 : !sandbox?.sandbox_ready) || goal.trim().length < 3} className="mt-4 rounded-xl bg-indigo-500 px-4 py-2 text-sm font-medium disabled:opacity-50">{busy ? "Iniciando..." : "Iniciar tarefa"}</button>
      </div>
      {error && <p role="alert" className="mt-4 rounded-xl bg-red-500/10 p-3 text-sm text-red-300">{error}</p>}
      {task && <section className="mt-6 rounded-2xl border border-white/10 bg-[#191a20] p-5">
        <div className="flex items-center justify-between gap-4"><h2 className="font-semibold">Acompanhamento</h2><span className="rounded-full bg-white/10 px-3 py-1 text-xs">{statusLabel[task.state.status] || task.state.status}</span></div>
        <p className="mt-2 text-xs text-zinc-500">Tarefa {task.state.task_id} · rodada {task.state.iteration}/4</p>
        {task.state.open_issues.map((issue, index) => <p key={index} className="mt-3 text-sm text-amber-300">{issue}</p>)}
        <div className="mt-5 space-y-3">{task.events.map((event, index) => <div key={index} className="rounded-xl border border-white/5 bg-[#111218] p-3"><div className="text-xs font-semibold uppercase tracking-wider text-indigo-300">{event.agent} · {event.kind} · rodada {event.iteration}</div><p className="mt-1 whitespace-pre-wrap text-sm text-zinc-300">{event.message}</p></div>)}</div>
        {task.state.artifacts.length > 0 && <div className="mt-5 text-sm"><h3 className="font-medium">Arquivos criados no sandbox</h3>{task.state.artifacts.map((artifact, index) => <p key={index} className="mt-1 text-zinc-400">{artifact.path} — {artifact.description}</p>)}</div>}
        {status === "APPROVED" && task.state.artifacts.some(a => a.path === "index.html") &&
          <a download href={`/api/tasks/${task.state.task_id}?download=1`} className="mt-4 inline-block text-indigo-300 underline">Baixar página aprovada</a>}
      </section>}
    </div>
  </main>;
}
