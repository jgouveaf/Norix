import Link from "next/link";
import { redirect } from "next/navigation";
import { currentUser } from "@/lib/auth";
import { prisma } from "@/lib/db";
import { statuses, type Rating } from "@/lib/evaluation";
import { Feedback } from "@/components/feedback";
import initial from "../../../scripts/nexus-1.3-language.json";
import extra from "../../../scripts/nexus-1.3-extra.json";
import final from "../../../scripts/nexus-1.3-final.json";

export default async function Evaluations({searchParams}:{searchParams:Promise<{status?:string;page?:string}>}) {
  const user=await currentUser();
  if(!user) redirect("/login");
  const params=await searchParams;
  const status = params.status && Object.hasOwn(statuses,params.status) ? params.status as Rating : undefined;
  const where={message:{chat:{userId:user.id}}};
  const counts=await prisma.feedback.groupBy({by:["status"],where,_count:true});
  const count=(s:Rating)=>counts.find(c=>c.status===s)?._count??0;
  const total=counts.reduce((sum,c)=>sum+c._count,0);
  const last=Math.max(1,Math.ceil((status?count(status):total)/20));
  const page=Math.min(last,Math.max(1,Number.parseInt(params.page||"1",10)||1));
  const rows=await prisma.feedback.findMany({where:{...where,status},orderBy:[{updatedAt:"desc"},{messageId:"asc"}],take:20,skip:(page-1)*20,
    include:{message:{select:{content:true,replyToRequestId:true,chat:{select:{model:true,title:true}}}}}});
  const prompts=await prisma.message.findMany({where:{chat:{userId:user.id},role:"user",requestId:{in:rows.map(r=>r.message.replyToRequestId??"")}},
    select:{requestId:true,content:true}});
  const questions=new Map(prompts.map(q=>[q.requestId,q.content.split("\n\n📎 ")[0]]));
  const href=(n:number)=>"/avaliacoes?page="+n+(status?"&status="+status:"");
  return <main className="min-h-dvh overflow-y-auto bg-[#090c10] text-zinc-100 h-dvh">
    <div className="mx-auto max-w-4xl px-5 py-10">
      <Link href="/app" className="text-sm text-emerald-300">← Voltar ao chat</Link>
      <p className="mt-10 text-xs tracking-[.3em] text-emerald-300">NORYZI</p>
      <h1 className="mt-2 text-3xl font-semibold">Avaliações</h1>
      <p className="mt-2 text-sm text-zinc-400">Só sua conta vê estas avaliações. Ao excluir a conversa, você também remove as avaliações dela.</p>
      <div className="my-6 grid gap-3 sm:grid-cols-3">
        {(["pass","adjust","fail"] as const).map((s,i)=><Link key={s} href={"/avaliacoes?status="+s} aria-current={s===status?"page":undefined}
          className={"flex items-center justify-between rounded-xl border bg-white/[.03] p-4 hover:bg-white/5 "+(s===status?"border-emerald-300":"border-white/10")}>
          <span className="text-sm">{statuses[s]}</span><b className={["text-emerald-300","text-amber-300","text-rose-300"][i]+" text-2xl"}>{count(s)}</b></Link>)}
      </div>
      <div className="flex items-center justify-between"><h2 className="font-semibold">{status?statuses[status]:"Minhas respostas avaliadas"}</h2>
        <Link href="/avaliacoes" className="text-sm text-emerald-300">Todas ({total})</Link></div>
      <p className="my-3 text-sm leading-6 text-zinc-400">Antes de aprovar, confira conteúdo, fonte, tom e formato. Se faltar uma referência necessária, marque Em ajuste. Registre o resultado esperado para repetir o teste.</p>
      {!rows.length && <div className="rounded-xl border border-dashed border-white/15 p-6 text-sm text-zinc-400">{total?"Nenhuma avaliação neste filtro.":"Use Funcionou ou Errou abaixo de uma resposta no chat para começar."}</div>}
      {rows.map(r=><article key={r.messageId} className="my-3 rounded-xl border border-white/10 bg-white/[.025] p-4">
        <div className="mb-2 text-xs text-zinc-400">{r.message.chat.model.replace(/^nexus-/,"Noryzi ")} · {r.updatedAt.toLocaleString("pt-BR")}</div>
        <h3 className="break-words font-medium">{questions.get(r.message.replyToRequestId)??"Conversa anterior · "+r.message.chat.title}</h3>
        <details className="mt-2 text-sm text-zinc-300"><summary className="cursor-pointer">Ver resposta e fontes</summary>
          <p className="mt-3 whitespace-pre-wrap break-words">{r.message.content}</p></details>
        <Feedback edit id={r.messageId} initial={{status:r.status as Rating,criterion:r.criterion}}/>
      </article>)}
      <nav className="flex justify-between py-3 text-sm text-emerald-300">{page>1&&<Link href={href(page-1)}>Anterior</Link>}{page<last&&<Link href={href(page+1)}>Próxima</Link>}</nav>
      <details className="mt-6 border-t border-white/10 py-5">
        <summary className="cursor-pointer font-semibold">Gabarito de linguagem · 28 diálogos sintéticos</summary>
        <p className="my-4 text-sm text-zinc-400">Revisão histórica da 1.3, anterior à correção de Eclipse. Esses resultados não entram nos totais da sua conta.</p>
        {[...initial,...extra,...final].map((row,i)=><details key={i} className="border-t border-white/10 py-3 text-sm">
          <summary className="cursor-pointer">{i+1}. {row.label} · {row.label==="Correção coloquial"?statuses.fail:statuses.pass}</summary>
          <p className="my-2 text-emerald-200">Critério · {row.target==="?"?"Pedir esclarecimento":row.target}</p>
          {row.trace.map((t,j)=><div key={j} className="my-3 break-words"><b>{t.content}</b><p className="mt-1 whitespace-pre-wrap text-zinc-400">{t.answer}</p></div>)}
        </details>)}
      </details>
    </div>
  </main>;
}
