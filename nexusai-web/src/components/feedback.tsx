"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { statuses, type FeedbackData, type Rating } from "@/lib/evaluation";

export function Feedback({id,initial,edit=false}:{id:string;initial?:FeedbackData|null;edit?:boolean}) {
  const router=useRouter();
  const [value,setValue]=useState(initial);
  const [note,setNote]=useState(initial?.criterion || "");
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState("");
  async function save(status:Rating) {
    setBusy(true); setError("");
    try {
      const res = await fetch("/api/feedback",{method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({messageId:id,status,criterion:edit?note:undefined})});
      if(!res.ok) throw Error();
      const result=await res.json();
      setValue(result);
      if(edit) router.refresh();
      if(result.status!==status) setError("Confira a fonte ou a resposta interrompida antes de aprovar.");
    } catch {setError("Não consegui salvar. Tente novamente.");}
    finally {setBusy(false);}
  }
  return <div className="mt-3 text-xs">
    {edit && <label className="block text-zinc-300">Resposta esperada ou critério
      <textarea maxLength={600} value={note} onChange={e=>setNote(e.target.value)} disabled={busy}
        className="mt-2 block w-full rounded-lg border border-white/15 bg-black/30 p-3 text-sm" />
    </label>}
    <div className="mt-2 flex flex-wrap items-center gap-2">
      {(["pass","adjust","fail"] as const).map(s=><button key={s} disabled={busy} type="button"
        className="rounded-lg border border-white/10 px-2 py-1 text-zinc-400 hover:text-white aria-pressed:border-emerald-500 aria-pressed:text-emerald-300"
        aria-pressed={value?.status===s} onClick={()=>save(s)}>{s==="pass"?"👍 Funcionou":s==="fail"?"👎 Errou":"Em ajuste"}</button>)}
      {edit && value && <button disabled={busy || note===value.criterion} onClick={()=>save(value.status)} className="rounded-lg bg-emerald-300 px-3 py-1 font-medium text-black disabled:opacity-40">Salvar critério</button>}
      <span aria-live="polite">{busy?"Salvando…":value?statuses[value.status]:""}</span>
    </div>
    {error && <p role="alert" className="mt-1 text-amber-300">{error}</p>}
  </div>;
}
