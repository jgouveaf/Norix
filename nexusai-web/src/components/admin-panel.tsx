"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
type User = { id: string; name: string; email: string; credits: number; isAdmin: boolean };
export default function AdminPanel({ children }: { children: React.ReactNode }) {
  const [users, setUsers] = useState<User[]>([]); const [error, setError] = useState("");
  useEffect(() => { fetch("/api/admin/users").then(async response => { if (!response.ok) throw new Error("Não foi possível carregar usuários."); setUsers((await response.json()).users); }).catch(cause => setError(cause.message)); }, []);
  return <main className="mx-auto max-w-4xl p-6 md:p-12"><Link href="/" className="text-sm text-indigo-300">← Voltar ao chat</Link><h1 className="mt-8 text-3xl font-semibold">Administração</h1><p className="mt-2 text-zinc-400">Contas locais e estado do sistema.</p>{error && <p role="alert" className="mt-6 rounded-xl bg-red-500/10 p-3 text-red-300">{error}</p>}
    {children}
    <div className="mt-8 space-y-3">{users.map(user => <div key={user.id} className="flex flex-wrap items-center gap-3 rounded-2xl border border-white/10 bg-[#191a20] p-4"><div className="min-w-0 flex-1"><div className="font-medium">{user.name} {user.isAdmin && <span className="text-xs text-indigo-300">Admin</span>}</div><div className="truncate text-sm text-zinc-400">{user.email}</div></div></div>)}</div>
  </main>;
}
