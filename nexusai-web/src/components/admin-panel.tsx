"use client";
import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
type User = { id: string; name: string; email: string; credits: number; isAdmin: boolean };
export default function AdminPanel({ children }: { children: React.ReactNode }) {
  const [users, setUsers] = useState<User[]>([]); const [amounts, setAmounts] = useState<Record<string, string>>({}); const [error, setError] = useState(""); const [busy, setBusy] = useState("");
  const load = useCallback(async () => { const response = await fetch("/api/admin/users"); if (!response.ok) throw new Error("Não foi possível carregar usuários."); setUsers((await response.json()).users); }, []);
  useEffect(() => { fetch("/api/admin/users").then(async response => { if (!response.ok) throw new Error("Não foi possível carregar usuários."); setUsers((await response.json()).users); }).catch(cause => setError(cause.message)); }, []);
  async function add(userId: string) { const amount = Number(amounts[userId]); if (!Number.isInteger(amount) || amount < 1 || amount > 10000) { setError("Digite um valor inteiro entre 1 e 10000."); return; } setBusy(userId); setError("");
    try { const response = await fetch("/api/admin/users", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ userId, amount }) }); if (!response.ok) throw new Error((await response.json()).error); await load(); setAmounts(previous => ({ ...previous, [userId]: "" })); } catch (cause) { setError(cause instanceof Error ? cause.message : "Falha ao adicionar créditos."); } finally { setBusy(""); } }
  return <main className="mx-auto max-w-4xl p-6 md:p-12"><Link href="/" className="text-sm text-indigo-300">← Voltar ao chat</Link><h1 className="mt-8 text-3xl font-semibold">Administração</h1><p className="mt-2 text-zinc-400">Adicione créditos às contas cadastradas.</p>{error && <p role="alert" className="mt-6 rounded-xl bg-red-500/10 p-3 text-red-300">{error}</p>}
    {children}
    <div className="mt-8 space-y-3">{users.map(user => <div key={user.id} className="flex flex-wrap items-center gap-3 rounded-2xl border border-white/10 bg-[#191a20] p-4"><div className="min-w-0 flex-1"><div className="font-medium">{user.name} {user.isAdmin && <span className="text-xs text-indigo-300">Admin</span>}</div><div className="truncate text-sm text-zinc-400">{user.email}</div></div><span className="text-sm text-zinc-300">{user.credits} créditos</span><input aria-label={`Créditos para ${user.email}`} type="number" min="1" max="10000" value={amounts[user.id] || ""} onChange={event => setAmounts(previous => ({ ...previous, [user.id]: event.target.value }))} placeholder="Quantidade" className="w-32 rounded-lg border border-white/15 bg-[#25262e] p-2"/><button onClick={() => add(user.id)} disabled={busy === user.id} className="rounded-lg bg-indigo-500 px-4 py-2 text-sm font-medium">Adicionar</button></div>)}</div>
  </main>;
}
