"use client";
import { useState, type FormEvent } from "react";
import { signIn } from "next-auth/react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Sparkles } from "lucide-react";
export default function AuthForm({ mode }: { mode: "login" | "register" }) {
  const router = useRouter(); const [error, setError] = useState(""); const [busy, setBusy] = useState(false);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(""); setBusy(true);
    const form = new FormData(event.currentTarget); const email = String(form.get("email") || ""); const password = String(form.get("password") || "");
    try {
      if (mode === "register") { const response = await fetch("/api/register", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name: String(form.get("name") || ""), email, password }) }); if (!response.ok) throw new Error((await response.json()).error || "Não foi possível cadastrar."); }
      const result = await signIn("credentials", { email, password, redirect: false }); if (result?.error) throw new Error("E-mail ou senha incorretos."); router.push(new URLSearchParams(window.location.search).get("next")==="/app" ? "/app" : "/"); router.refresh();
    } catch (cause) { setError(cause instanceof TypeError ? "Sem conexão com o servidor local. Tente entrar novamente." : cause instanceof Error ? cause.message : "Ocorreu um erro."); } finally { setBusy(false); }
  }
  return <main className="flex min-h-screen items-center justify-center p-5"><div className="w-full max-w-md rounded-3xl border border-white/10 bg-[#17181e] p-8 shadow-2xl">
    <div className="mb-8 flex items-center gap-3"><span className="rounded-xl bg-indigo-500/20 p-2 text-indigo-300"><Sparkles size={22}/></span><span className="text-xl font-bold">Nexus 2.0</span></div>
    <h1 className="text-2xl font-semibold">{mode === "login" ? "Bem-vindo de volta" : "Criar sua conta"}</h1><p className="mt-2 text-sm text-zinc-400">{mode === "login" ? "Entre para continuar suas conversas." : "Guarde suas conversas e imagens neste computador."}</p>
    <form onSubmit={submit} className="mt-7 flex flex-col gap-4">
      {mode === "register" && <label className="text-sm text-zinc-300">Nome<input name="name" required minLength={2} maxLength={80} className="mt-2 w-full rounded-xl border border-white/15 bg-[#202128] px-4 py-3 text-white"/></label>}
      <label className="text-sm text-zinc-300">E-mail<input name="email" type="email" autoComplete="email" required className="mt-2 w-full rounded-xl border border-white/15 bg-[#202128] px-4 py-3 text-white"/></label>
      <label className="text-sm text-zinc-300">Senha<input name="password" type="password" autoComplete={mode === "login" ? "current-password" : "new-password"} required minLength={8} className="mt-2 w-full rounded-xl border border-white/15 bg-[#202128] px-4 py-3 text-white"/></label>
      {error && <p role="alert" className="rounded-xl bg-red-500/10 p-3 text-sm text-red-300">{error}</p>}
      <button disabled={busy} className="mt-2 rounded-xl bg-indigo-500 px-4 py-3 font-semibold hover:bg-indigo-400">{busy ? "Aguarde..." : mode === "login" ? "Entrar" : "Criar conta"}</button>
    </form><p className="mt-6 text-center text-sm text-zinc-400">{mode === "login" ? "Ainda não tem conta? " : "Já tem conta? "}<Link className="text-indigo-300 hover:underline" href={mode === "login" ? "/register" : "/login"}>{mode === "login" ? "Cadastre-se" : "Entrar"}</Link></p>
  </div></main>;
}
