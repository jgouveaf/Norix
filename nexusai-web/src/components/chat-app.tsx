"use client";
import { webIntent } from "@/lib/web-intent";
import { memo, isValidElement, useCallback, useEffect, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import { Feedback } from "./feedback";
import type { FeedbackData } from "@/lib/evaluation";
import { Hud } from "./hud";
import { imageRequest } from "@/lib/image-request";
import { formats, styles } from "@/lib/image-options";
import { Attachment } from "./attachment";
import Link from "next/link";
import { signOut } from "next-auth/react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import Image from "next/image";
import { Palette, Download, ImagePlus, Globe, Copy, Check, LogOut, Menu, Plus, Send, Sparkles, Trash2, X } from "lucide-react";

import releases from "../../releases.json";

const networkFailure = (error: unknown) => error instanceof TypeError || error instanceof SyntaxError ||
  (error instanceof Error && /failed to fetch|networkerror|load failed|aborted|timeout|terminated/i.test(error.message));
const SCHOOL = "nexus-escola-0.9.3";
const releaseFor = (id: string) => releases.find(row => row.id === id);
const labelFor = (id: string) => {
  const row = releaseFor(id);
  if (row) return "Norix " + row.version;
  if (id === SCHOOL) return "Norix Escola 0.9.3 · própria";
  if (id === "nexus-code-static-v1") return "Analisar código Python";
  return id === "nexus-original-v1" ? "Norix Original · experimental" : id;
};

type User = { id: string; name: string; email: string; credits: number; isAdmin: boolean };
type Chat = { id: string; title: string; model: string };
type Message = { feedback?:FeedbackData | null; pending?:boolean; requestId?: string | null; generated?: {messageId:string} | null; id: string; role: string; content: string };
type StreamEvent = { messageId?:string; type: "delta" | "meta" | "done" | "error"; text?: string; credits?: number; message?: string; savedMemory?: string };
type Memory = { id: string; content: string };

function codeText(node: ReactNode): string {
  if (typeof node === "string" || typeof node === "number") return String(node);
  if (Array.isArray(node)) return node.map(codeText).join("");
  if (isValidElement<{ children?: ReactNode }>(node)) return codeText(node.props.children);
  return "";
}
function CodeBlock({ children }: { children: ReactNode }) {
  const [copied, setCopied] = useState(false);
  const text = codeText(children).replace(/\n$/, "");
  return <div className="my-4 overflow-hidden rounded-xl border border-white/10 bg-[#15161c]"><div className="flex items-center justify-between border-b border-white/10 px-4 py-2 text-xs text-zinc-400"><span>Código</span><button className="flex items-center gap-1 hover:text-white" onClick={() => { navigator.clipboard.writeText(text); setCopied(true); setTimeout(() => setCopied(false), 1800); }}>{copied ? <Check size={14}/> : <Copy size={14}/>} {copied ? "Copiado" : "Copiar"}</button></div><pre>{children}</pre></div>;
}
const MessageView = memo(function MessageView({ message, model }: { message: Message; model: string }) {
  return <div className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}><div className={`max-w-[88%] md:max-w-[80%] ${message.role === "user" ? "rounded-3xl bg-[#262832] px-5 py-3" : "py-2"}`}>
    {message.role === "assistant" && <div className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-indigo-300"><Sparkles size={14}/> {labelFor(model)}</div>}
    {message.generated && <figure className="mb-3 max-w-lg overflow-hidden rounded-2xl border border-white/10 bg-white/5">
      <Image src={"/api/images?id="+message.id} alt="Imagem gerada pela Norix" width={512} height={512} unoptimized className="h-auto w-full"/>
      <figcaption className="flex justify-end p-3"><a className="flex items-center gap-2 text-sm text-indigo-200 hover:underline" href={"/api/images?id="+message.id} download={"norix-"+message.id+".png"}><Download size={16}/> Baixar PNG</a></figcaption>
    </figure>}
    <div className="prose-nexus text-[15px]">{message.role === "user" && message.content.includes("\n\n📎 ") ? <div className="whitespace-pre-wrap break-words">{message.content.split("\n\n📎 ")[0]}<details className="mt-2"><summary className="cursor-pointer">📎 {message.content.split("\n\n📎 ")[1].split("\n")[0]}</summary><pre className="max-h-52 overflow-auto whitespace-pre-wrap text-xs">{message.content.slice(message.content.indexOf("📎 "))}</pre></details></div> : <ReactMarkdown remarkPlugins={[remarkGfm]} components={{ a: ({href,children}) => <a href={href} target="_blank" rel="noopener noreferrer" className="text-indigo-300 underline">{children}</a>, img: ({ alt }) => <span>{alt}</span>, pre: ({ children }) => <CodeBlock>{children}</CodeBlock> }}>{message.content}</ReactMarkdown>}</div>
    {message.role==="assistant" && !message.pending && !message.generated && <Feedback id={message.id} initial={message.feedback}/>}
  </div></div>;
});

export default function ChatApp({ initialUser, hud=false }: { initialUser: User; hud?:boolean }) {
  const user = initialUser;
  const [chats, setChats] = useState<Chat[]>([]);
  const [nextCursor, setNextCursor] = useState<string | null>(null);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [format, setFormat] = useState("square");
  const [style, setStyle] = useState("natural");
  const [steps, setSteps] = useState(4);
  const [seed, setSeed] = useState("");
  const [review, setReview] = useState(false);
  const [creating, setCreating] = useState(false);
  const [draw, setDraw] = useState(false);
  const [photo, setPhoto] = useState("");
  function addPhoto(file: File) {
    if (busyRef.current || reading || web || attachment || !release?.vision) return;
    if (!["image/jpeg","image/png","image/webp"].includes(file.type) || !file.size || file.size > 5000000) {
      setError("Escolha PNG, JPEG ou WebP de até 5 MB."); return;
    }
    const reader = new FileReader();
    setReading(true); setError("");
    reader.onerror = () => setError("Não foi possível ler a imagem.");
    reader.onload = () => setPhoto(String(reader.result));
    reader.onloadend = () => setReading(false);
    reader.readAsDataURL(file);
  }
  const [webChoice, setWebChoice] = useState<boolean | null>(null);
  const [sendingWeb, setSendingWeb] = useState(false);
  const [attachment, setAttachment] = useState("");
  const [reading, setReading] = useState(false);
  const [revision, setRevision] = useState(0);
  function resetFile() { setReview(false); setSeed(""); setFormat("square"); setStyle("natural"); setSteps(4); setDraw(false); setPhoto(""); setWebChoice(null); setAttachment(""); setRevision(v => v + 1); }
  const [models, setModels] = useState<string[]>([]);
  const [model, setModel] = useState("");
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const versions = useRef<HTMLDialogElement>(null);
  const memoryPanel = useRef<HTMLDialogElement>(null);
  const [memories, setMemories] = useState<Memory[]>([]);
  const [memoryStatus, setMemoryStatus] = useState("");
  const [saved, setSaved] = useState("");
  useEffect(() => {
    if (!saved) return;
    const timer = setTimeout(() => setSaved(""), 5000);
    return () => clearTimeout(timer);
  }, [saved]);
  async function showMemories() {
    memoryPanel.current?.showModal();
    setMemories([]); setMemoryStatus("Carregando…");
    try {
      const response = await fetch("/api/memories", { cache: "no-store" });
      if (!response.ok) throw new Error();
      setMemories(await response.json()); setMemoryStatus("");
    } catch { setMemoryStatus("Não foi possível consultar as memórias."); }
  }
  async function forget(id: string) {
    try {
      const response = await fetch("/api/memories?id=" + encodeURIComponent(id), { method: "DELETE" });
      if (!response.ok && response.status !== 404) throw new Error();
      setSaved(""); setMemoryStatus("");
      setMemories(rows => rows.filter(row => row.id !== id));
    } catch { setMemoryStatus("Falha ao esquecer. Tente novamente."); }
  }
  const release = releaseFor(model);
  const school = model === SCHOOL;
  const search = webIntent(input);
  const web = busy ? sendingWeb : webChoice ?? Boolean(release?.internet && search.auto && !draw && !attachment && !photo && !review);
  const reviewing = !!(review && release?.review && !draw && !web && !attachment && !photo);
  function choose(id: string) {
    if (reading || busyRef.current || !models.includes(id)) return; resetFile();
    setModel(id); setActiveId(null); setMessages([]); setError(""); setSidebarOpen(false);
    versions.current?.close();
  }
  const modelAvailable = models.includes(model);
  const composer = useRef<HTMLTextAreaElement>(null);
  const endRef = useRef<HTMLDivElement>(null);
  const busyRef = useRef(false);
  const activeIdRef = useRef(activeId);
  useEffect(()=>{ activeIdRef.current = activeId; },[activeId]);
  const [offline, setOffline] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const pending = useRef<{chatId: string; requestId: string; content: string} | null>(null);
  const loadChats = useCallback(async () => { const response = await fetch("/api/chats"); if (response.ok) { const data = await response.json(); setChats(data.chats); setNextCursor(data.nextCursor); } }, []);
  async function loadMore() { if (!nextCursor) return; const response = await fetch(`/api/chats?cursor=${encodeURIComponent(nextCursor)}`); if (!response.ok) return; const data = await response.json(); setChats(previous => [...previous, ...data.chats.filter((chat: Chat) => !previous.some(existing => existing.id === chat.id))]); setNextCursor(data.nextCursor); }
  useEffect(() => {
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout>;
    let retries = 0;
    async function connect() {
      try {
        const response = await fetch("/api/models", {cache:"no-store",signal:AbortSignal.timeout(12000)});
        if (cancelled) return;
        if (response.status === 401) {
          setError("Sessão encerrada. Entre novamente na sua conta.");
          setOffline(false);
          return;
        }
        const data = await response.json();
        if (!response.ok || !Array.isArray(data.models)) throw new TypeError();
        const lost = pending.current;
        if (lost && lost.chatId === activeIdRef.current) {
          const history = await fetch("/api/chats/"+lost.chatId,{cache:"no-store",signal:AbortSignal.timeout(10000)});
          if (history.ok) {
            const messages: Message[] = (await history.json()).chat.messages;
            if (cancelled) return;
            if (lost === pending.current && activeIdRef.current === lost.chatId && !busyRef.current) {
              const index = messages.findIndex(m=>m.requestId===lost.requestId);
              if (index >= 0) {
                setMessages(messages);
                setInput(value=>value.trim()===lost.content ? "" : value);
                pending.current = null;
                setError(messages[index+1]?.role === "assistant" ? "" : "Mensagem recebida. Reabra a conversa para conferir a resposta.");
              }
            }
          }
        }
        if (cancelled) return;
        setModels(data.models);
        setModel(current => current || releases.find(row => data.models.includes(row.id))?.id || data.models[0] || "");
        setOffline(false);
        void loadChats().catch(()=>undefined);
      } catch {
        if (cancelled) return;
        setOffline(true);
        timer = setTimeout(connect, Math.min(10000, 1000 * 2**retries++));
      }
    }
    void connect();
    return () => {cancelled=true; clearTimeout(timer);};
  }, [attempt,loadChats]);
  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);
  async function openChat(chat: Chat) { if (reading || busyRef.current) return; setError(""); setSidebarOpen(false); const response = await fetch(`/api/chats/${chat.id}`); if (!response.ok) { setError("Não foi possível abrir a conversa."); return; } const data = await response.json(); if (reading || busyRef.current) return; resetFile(); setMessages(data.chat.messages); setActiveId(chat.id); setModel(chat.model); }
  function newChat() { if (reading || busyRef.current) return; resetFile(); setActiveId(null); setMessages([]); setInput(""); setError(""); setSidebarOpen(false); setModel(current => models.includes(current) ? current : models.includes("nexus-original-v1") ? "nexus-original-v1" : models[0] || ""); }
  async function removeChat(chat: Chat) { if (busyRef.current) return; const response = await fetch(`/api/chats/${chat.id}`, { method: "DELETE" }); if (!response.ok) { setError("Não foi possível excluir a conversa."); return; } if (activeId === chat.id) newChat(); await loadChats(); }
  async function send() {
    const content = input.trim(); if (!content || offline || reading || busyRef.current) return;
    if (draw && release?.studio && seed && (!/^\d+$/.test(seed) || Number(seed)>2147483647)) {
      setError("A semente deve ser um número inteiro entre 0 e 2147483647."); return;
    }
    const automatic = release?.autoImage && !photo && !attachment ? imageRequest(content, release.fastImages) : null;
    if ((draw || automatic) && content.length > 400) { setError("Use até 400 caracteres para descrever a imagem."); return; }
    if (web && !automatic && content.length > 240) { setError("Use até 240 caracteres na pesquisa."); return; }
    const excerpt = release?.documents ? attachment : "";
    if ((photo || excerpt) && content.length > 1200) { setError("Use até 1.200 caracteres na pergunta com anexo."); return; }
    const displayed = photo ? content + "\n\n🖼️ Imagem analisada localmente · não armazenada" : excerpt ? content + "\n\n📎 " + excerpt : content;
    if (!modelAvailable) { setError("Este modelo está desativado. Inicie uma conversa com os pesos Norix."); return; }
    busyRef.current = true; setSendingWeb(web && !automatic && !draw); setBusy(true); setError(""); setInput(""); setSaved("");
    const userMessage = { id: crypto.randomUUID(), role: "user", content: displayed };
    const assistantId = crypto.randomUUID();
    setMessages(previous => [...previous, userMessage, { id: assistantId, role: "assistant", content: "", pending:true }]);
    let received = false; let generated = ""; let ended = false;
    let chatId = activeId;
    const lost = pending.current;
    const requestId = lost && lost.content===content && lost.chatId===activeId ? lost.requestId : crypto.randomUUID();
    try {
      if (!chatId) { const response = await fetch("/api/chats", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ model }) }); const data = await response.json(); if (!response.ok) throw new Error(data.error); chatId = data.chat.id; setActiveId(chatId); void loadChats().catch(()=>undefined); }
      if (draw || automatic) {
        setCreating(true);
        setWebChoice(null); // A pesquisa vale só para este envio. Imagens ficam locais.
        const response = await fetch("/api/images", { method:"POST", headers:{"Content-Type":"application/json"},
          body: JSON.stringify({chatId, requestId, prompt:content,
            ...(automatic ?? (release?.studio ? {format, style, steps, seed: seed ? Number(seed) : undefined} : {}))}) });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error);
        received = true;
        setMessages(previous => previous.map(m => m.id === assistantId ? data.message : m));
        setDraw(false);
        pending.current = null;
        void loadChats().catch(()=>undefined);
        return;
      }
      const response = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ chatId, model, content, web, review: reviewing, image: photo || undefined, attachment: excerpt || undefined, requestId }) });
      if (!response.ok) throw new Error((await response.json()).error || "Falha ao gerar resposta.");
      if (!response.body) throw new Error("O navegador não recebeu o streaming.");
      const reader = response.body.getReader(); const decoder = new TextDecoder(); let buffer = "";
      const processLine = (line: string) => { if (!line.trim()) return; const event = JSON.parse(line) as StreamEvent;
        if (event.type === "done") {
          ended = true;
          const savedId = event.messageId;
          if(savedId) setMessages(previous=>previous.map(m=>m.id===assistantId?{...m,id:savedId,pending:false}:m));
        }
        if (event.savedMemory) setSaved(event.savedMemory);
        if (event.type === "delta") { if (!received && (photo || excerpt || web)) resetFile(); if (!received) setWebChoice(null); received = true; generated += event.text || ""; setMessages(previous => previous.map(message => message.id === assistantId ? { ...message, content: generated } : message)); }
        if (event.type === "error") throw new Error(event.message || "A geração falhou.");
      };
      for (;;) { const { done, value } = await reader.read(); if (done) break; buffer += decoder.decode(value, { stream: true }); let index: number; while ((index = buffer.indexOf("\n")) !== -1) { processLine(buffer.slice(0, index)); buffer = buffer.slice(index + 1); } }
      buffer += decoder.decode();
      if (buffer.trim()) processLine(buffer);
      if (!ended) throw new TypeError("Stream interrupted");
      pending.current = null;
      if (!received) setMessages(previous => previous.filter(message => message.id !== assistantId && message.id !== userMessage.id));
      void loadChats().catch(()=>undefined);
    } catch (cause) {
      if (networkFailure(cause)) {
        pending.current = chatId ? {chatId,requestId,content} : null;
        setOffline(true);
        setAttempt(n=>n+1);
        setError(received ? "Resposta interrompida. Vou conferir o histórico." : "Envio não confirmado. Seu texto foi preservado.");
      } else {
        setError(cause instanceof Error ? cause.message : "Falha ao gerar resposta.");
      }
      if (!received) {
        setInput(content);
        setMessages(previous => previous.filter(message => message.id !== assistantId && message.id !== userMessage.id));
      }
    }
    finally { setCreating(false); busyRef.current = false; setBusy(false); }
  }
  function keyDown(event: KeyboardEvent<HTMLTextAreaElement>) { if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) { event.preventDefault(); send(); } }
  return <div className={hud ? "nxhud flex h-dvh overflow-hidden" : "flex h-dvh overflow-hidden bg-[#0c0d10]"}>
    {saved && release?.memory && <button role="status" onClick={showMemories} className="fixed top-16 left-1/2 z-10 max-w-[75vw] -translate-x-1/2 truncate rounded-xl bg-indigo-950 px-4 py-2 text-sm text-indigo-100">Memória salva · {saved}</button>}
    {sidebarOpen && <button aria-label="Fechar menu" className="fixed inset-0 z-20 bg-black/60 md:hidden" onClick={() => setSidebarOpen(false)}/>}
    <aside data-open={sidebarOpen} inert={hud && !sidebarOpen} className={`fixed inset-y-0 left-0 z-30 flex w-72 flex-col border-r border-white/5 bg-[#16171c] p-4 transition-transform md:static md:translate-x-0 ${sidebarOpen ? "translate-x-0" : "-translate-x-full"}`}>
      <div className="mb-5 flex items-center justify-between px-2"><div className="flex items-center gap-2 text-lg font-bold"><Sparkles className="text-indigo-300" size={20}/> Norix</div><button aria-label="Fechar menu" className="md:hidden" onClick={() => setSidebarOpen(false)}><X size={20}/></button></div>
      <button onClick={newChat} disabled={busy} className="flex items-center gap-2 rounded-xl border border-white/15 px-4 py-3 text-left text-sm font-medium hover:bg-white/5"><Plus size={18}/> Novo chat</button>
      <Link href="/avaliacoes" className="mt-2 rounded-xl px-4 py-2 text-sm text-emerald-200 hover:bg-white/5">Avaliações</Link>
      {user.isAdmin && <Link href="/tasks" className="mt-3 rounded-xl border border-indigo-400/20 bg-indigo-400/10 px-4 py-3 text-sm text-indigo-200 hover:bg-indigo-400/15">Equipe de agentes →</Link>}
      <div className="mt-6 mb-2 px-2 text-xs font-semibold uppercase tracking-wider text-zinc-500">Conversas</div>
      <div className="min-h-0 flex-1 space-y-1 overflow-y-auto">{chats.map(chat => <div key={chat.id} className={`group flex items-center rounded-lg ${activeId === chat.id ? "bg-white/10" : "hover:bg-white/5"}`}><button onClick={() => openChat(chat)} className="min-w-0 flex-1 truncate px-3 py-2 text-left text-sm text-zinc-300">{chat.title}{releaseFor(chat.model) && <span className="block text-xs text-zinc-500">{labelFor(chat.model)}</span>}</button><button aria-label={`Excluir ${chat.title}`} title="Excluir conversa" onClick={() => removeChat(chat)} className="mr-2 p-1 text-zinc-500 opacity-0 hover:text-red-300 group-hover:opacity-100 focus:opacity-100"><Trash2 size={15}/></button></div>)}{nextCursor && <button onClick={loadMore} className="w-full rounded-lg px-3 py-2 text-left text-xs text-indigo-300 hover:bg-white/5">Carregar mais conversas</button>}</div>
      <div className="mt-4 border-t border-white/10 pt-4"><label className="mb-2 block text-xs text-zinc-500">Recurso Norix</label><select aria-label="Recurso Norix" value={model} onChange={event => choose(event.target.value)} disabled={busy || !models.length} className="w-full rounded-lg border border-white/10 bg-[#25262e] px-3 py-2 text-sm"><option value="">{models.length ? "Selecione um recurso" : "Motor indisponível"}</option>{model && !modelAvailable && <option value={model} disabled>{labelFor(model)} · indisponível</option>}{models.map(name => <option key={name} value={name}>{labelFor(name)}</option>)}</select>
        <button className="mt-2 text-sm text-indigo-300 hover:underline" onClick={() => versions.current?.showModal()}>Comparar versões</button>
        <button className="ml-4 text-sm text-indigo-300 hover:underline" disabled={busy} onClick={showMemories}>Memórias</button>
        <dialog ref={memoryPanel} aria-labelledby="memory-title" className="m-auto max-h-[80dvh] w-[min(92vw,32rem)] overflow-auto rounded-2xl border border-white/10 bg-[#191a20] p-5 text-zinc-100 backdrop:bg-black/70">
          <div className="flex justify-between"><h2 id="memory-title" className="text-xl font-semibold">Memórias</h2>
            <button aria-label="Fechar memórias" onClick={() => memoryPanel.current?.close()}><X size={20}/></button></div>
          <p className="my-4 text-sm text-zinc-300">A partir da 0.4, escreva “Lembre que meu projeto se chama Aurora”. Declarações simples de nome e preferência também são salvas. Evite dados sensíveis.</p>
          <p className="mb-4 text-xs text-zinc-400">Esquecer remove o registro para novos chats. O histórico continua separado. Excluir uma conversa mantém as memórias.</p>
          <p role="status">{memoryStatus || (!memories.length && "Nenhuma memória salva.")}</p>
          {memories.map(row => <div key={row.id} className="flex items-center justify-between gap-3 border-t border-white/10 py-3 text-sm">
            <span className="min-w-0 break-words">{row.content}</span>
            <button className="text-rose-300 hover:underline" onClick={() => forget(row.id)}>Esquecer</button>
          </div>)}
        </dialog>
        <dialog ref={versions} aria-labelledby="versions-heading" className="m-auto max-h-[85dvh] w-[min(92vw,42rem)] overflow-auto rounded-2xl border border-white/10 bg-[#191a20] p-5 text-zinc-100 backdrop:bg-black/70">
          <div className="flex items-center justify-between">
            <h2 id="versions-heading" className="text-xl font-semibold">Versões da Norix</h2>
            <button aria-label="Fechar" onClick={() => versions.current?.close()}><X size={20}/></button>
          </div>
          <p className="my-4 text-sm text-zinc-400">Escolha uma versão para abrir um novo chat. O texto que você está digitando será mantido.</p>
          <div className="grid gap-3 sm:grid-cols-2">
            {releases.map(row => <article key={row.id} className="flex flex-col rounded-xl border border-white/10 bg-black/20 p-4">
              <h3 className="font-semibold">{labelFor(row.id)}{row.id === model && <span className="ml-2 text-xs text-indigo-300">Em uso</span>}</h3>
              <p className="mt-1 text-xs text-zinc-400">Base {row.base} · local</p>
              <p className="my-4 flex-1 text-sm">{row.notes}</p>
              <button disabled={busy || !models.includes(row.id)} className="rounded-lg bg-indigo-500 p-2 text-sm disabled:opacity-50" onClick={() => choose(row.id)}>{models.includes(row.id) ? "Usar esta versão" : "Indisponível"}</button>
            </article>)}
          </div>
        </dialog>
        <div className="mt-4 flex items-center justify-between text-sm"><span className="truncate text-zinc-400">{user.name}</span><div className="flex gap-3">{user.isAdmin && <Link className="text-indigo-300 hover:underline" href="/admin">Admin</Link>}<button aria-label="Sair" title="Sair" onClick={() => signOut({ callbackUrl: "/login" })}><LogOut size={17}/></button></div></div>
      </div>
    </aside>
    <main className="flex min-w-0 flex-1 flex-col"><header className="flex h-16 shrink-0 items-center gap-3 border-b border-white/5 px-5"><button aria-label="Abrir menu" className="md:hidden" onClick={() => setSidebarOpen(true)}><Menu size={21}/></button><span className="truncate text-sm font-medium text-zinc-300">{hud && !activeId ? "Norix" : activeId ? chats.find(chat => chat.id === activeId)?.title || "Conversa" : "Nova conversa"}</span><span className="ml-auto hidden rounded-full border border-white/10 px-3 py-1 text-xs text-zinc-500 sm:block">{school ? "Escola · pesos próprios e regras" : release ? labelFor(model) + " · local" : model === "nexus-code-static-v1" ? "Análise estática local" : "Pesos próprios · experimental"}</span><Link className="shrink-0 rounded-lg border border-emerald-400/30 px-3 py-1 text-xs text-emerald-300" href={hud?"/":"/app"}>{hud?"Chat clássico":"Norix HUD"}</Link></header>
      {hud && <Hud quick={!release?.portuguese160 && !!release?.plan && !input && !busy && !reading && !photo && !attachment && !reviewing && !web && modelAvailable && !offline} onExample={sample=>{
        setInput(sample);
        requestAnimationFrame(()=>{
          const field=composer.current;
          const index=sample.includes("~~~python") ? sample.indexOf("\n\n")+1 : sample.length;
          field?.focus();field?.setSelectionRange(index,index);
        });
      }} busy={busy} creating={creating} online={!offline && modelAvailable} count={messages.length} answer={messages.at(-1)?.role==="assistant" ? messages.at(-1)?.content || "" : ""} onDictate={s=>setInput(old=>old ? old+" "+s : s)}/>}
      <div className={hud && !messages.length ? "shrink-0 px-4" : "min-h-0 flex-1 overflow-y-auto px-4"}><div className={hud && !messages.length ? "pb-4" : "mx-auto max-w-3xl space-y-8 py-8"}>{messages.length ? messages.map(message => <MessageView key={message.id} message={message} model={model}/>) : hud ? <div className="text-center"><h1 className="text-lg font-semibold tracking-[0.36em] text-emerald-100">Norix</h1><p className="mt-2 text-sm text-emerald-100/65">{release?.portuguese160 ? release.notes : "Como posso ajudar?"}</p></div> : <div className="flex min-h-[50vh] flex-col items-center justify-center text-center"><div className="mb-5 rounded-2xl bg-indigo-500/15 p-4 text-indigo-300"><Sparkles size={32}/></div><h1 className="text-3xl font-semibold">{school ? "Norix Escola 0.9.3" : model === "nexus-code-static-v1" ? "Analisar código Python" : release ? "Converse com a " + labelFor(model) : "Norix Original"}</h1><p className="mt-3 max-w-md text-sm leading-6 text-zinc-500">{release?.portuguese160 ? release.notes : release?.language ? "Experimente “Meu projeto se chama Lua”, depois “Agora ele se chama Sol” e “Qual o nome do meu projeto mesmo?”." : release?.internet ? "Digite “Pesquise sobre Santos Dumont” ou “Últimas notícias sobre tecnologia”. Confira a consulta antes de enviar." : release?.clock ? "Experimente “Saí às 23:40 e levei 35 minutos”. Depois diga “Na verdade, levei 50 minutos” e “Como você chegou nisso?”." : release?.percent ? "Experimente “Aplique 15% de desconto em 280”. Depois peça “E se for 20%?” ou “Agora em Python”." : release?.plan ? "Experimente “Use [1, 2, 2, 4, 7], separe os pares, tire os repetidos, dobre e some”. Para revisar Python, cole os blocos com a identificação python." : release?.logic ? "Experimente “Na lista [12, 15, 18, 19], filtre múltiplos de 3 e ao menos 15”. Depois peça “Agora em Python”." : release?.reason ? "Experimente “Tenho 300 reais, 3 livros de 42,90 e 2 cadernos de 15, desconto de 10%, frete de 12, em 3 parcelas. Quanto sobra?” Depois peça “Agora em Python”." : school ? "Pesos próprios identificam o exercício e regras locais resolvem. Uma pergunta por vez, sem memória ou execução de código." : model === "nexus-code-static-v1" ? "Cole um código Python para verificar sintaxe e alguns padrões de erro sem executá-lo. Esta ferramenta tem escopo limitado e não substitui testes." : release?.compose ? "Experimente “Na lista [4, 2, 2, 7], pegue os pares, remova duplicados e some”. Depois diga “Agora em Python”." : release?.contextual ? "Experimente “Meu orçamento é de 300 reais” e depois “Gastei 80 com peças”. Para programar, peça “Crie um programa em Python para notas” e depois “Inclua testes”." : release?.nativeDialogue ? "Converse normalmente. Experimente “Me chamo Ana”, “Explique 36 dividido por 4” ou “Crie uma função de dobro em Python”. Cada resposta indica o motor usado." : release?.fastImages ? "Experimente “Desenhe um gato astronauta”. Para usar quatro passos em vez de dois, inclua “alta qualidade”." : release?.autoImage ? "Peça uma imagem direto aqui. Experimente “Desenhe um gato astronauta na Lua”." : release?.generate ? "Selecione Criar imagem para ilustrar uma ideia ou use Anexar imagem para analisar uma foto." : release?.vision ? "Cole uma captura com Ctrl+V ou escolha uma foto. Peça para ler um erro ou descrever o que aparece." : release?.web ? "Pesquise na internet com fontes, anexe um arquivo ou converse localmente." : release?.documents ? "Anexe um PDF com texto, DOCX, XLSX, CSV ou código de até 2 MB. Escolha um trecho e pergunte sobre ele." : release?.memory ? "Experimente dizer “Lembre que meu projeto se chama Aurora” e perguntar o nome em outro chat. Veja e apague registros em Memórias." : release?.python_check ? "Para revisar Python, cole seu código entre uma linha com ```python e outra com ```. Vou analisar o primeiro bloco sem executá-lo." : release ? "Pergunte ou peça ajuda com código. O modelo roda no seu computador." : "Gerador experimental de texto com pesos treinados por nós. Digite um começo de frase para continuar. Ele ainda não é um chatbot confiável e não usa o histórico para responder."}</p>
        {school && <div className="mt-5 grid max-w-xl gap-2 sm:grid-cols-2">
          {["Qual o plural de livro?", "Ana estudou na escola às 9h. Onde foi?", "18 + 7", "len('casa')"].map(example =>
            <button key={example} onClick={()=>setInput(example)} className="rounded-xl border border-white/10 px-4 py-3 text-left text-sm text-zinc-200 hover:bg-white/10">{example}</button>)}
        </div>}
        {model === "nexus-0.9.3" && models.includes(SCHOOL) && <button onClick={()=>choose(SCHOOL)} className="mt-4 rounded-full border border-indigo-400/40 px-4 py-2 text-sm text-indigo-200">Experimentar Norix Escola · pesos próprios</button>}
        </div>}<div ref={endRef}/></div></div>
      <div className="shrink-0 bg-gradient-to-t from-[#0c0d10] via-[#0c0d10] to-transparent px-4 pb-5 pt-3"><div className="mx-auto max-w-3xl">{offline && <div role="status" className="mb-3 rounded-xl bg-amber-500/10 p-3 text-sm text-amber-200">
          Reconectando ao servidor local… <button type="button" className="underline" onClick={()=>setAttempt(n=>n+1)}>Tentar agora</button>
        </div>}{error && <div role="alert" className="mb-3 rounded-xl border border-red-500/20 bg-red-500/10 p-3 text-sm text-red-300">{error}</div>}{model && !modelAvailable && <div role="status" className="mb-3 rounded-xl border border-amber-500/20 bg-amber-500/10 p-3 text-sm text-amber-200">Esta conversa usa um modelo externo desativado. O histórico continua disponível; crie um novo chat para usar os pesos Norix.</div>}<div className="flex flex-wrap items-start gap-x-2">
        {release?.review && modelAvailable && !web && !attachment && !photo && !draw && <>
          <button type="button" aria-pressed={review} disabled={busy || reading} onClick={() => {setReview(!review); setError("");}}
            className="mb-2 rounded-full border border-white/15 px-3 py-1.5 text-sm text-zinc-300 hover:bg-white/10 aria-pressed:border-indigo-400 aria-pressed:bg-indigo-500/20 aria-pressed:text-indigo-200">
            Planejar e revisar
          </button>
          {review && !creating && <span className="mb-2 w-full text-xs text-indigo-200" role="status">
            {busy ? "Gerando e revisando o plano localmente…" : "Duas etapas · só texto · até 1.500 caracteres. A revisão pode errar."}
          </span>}
        </>}
        {!reviewing && !release?.autoImage && release?.generate && modelAvailable && !web && !attachment && !photo && <button type="button" disabled={busy || reading}
          aria-pressed={draw} onClick={() => {setDraw(!draw); setError("");}}
          className="mb-2 inline-flex items-center gap-2 rounded-full border border-white/15 px-3 py-1.5 text-sm text-zinc-300 hover:bg-white/10 aria-pressed:border-violet-400 aria-pressed:bg-violet-500/20 aria-pressed:text-violet-200">
          <Palette size={15}/> Criar imagem
        </button>}
        {draw && release?.studio && !busy &&
          <fieldset className="mb-3 grid w-full grid-cols-2 gap-2 rounded-2xl border border-violet-300/15 bg-violet-300/5 p-3 text-xs text-zinc-300 sm:grid-cols-4 [&_select]:w-full [&_select]:rounded-lg [&_select]:bg-zinc-800 [&_select]:p-2 [&_select]:text-white">
            <legend className="sr-only">Ajustes da imagem</legend>
            <label className="grid gap-1">Formato
              <select value={format} onChange={e=>setFormat(e.target.value)}>
                {Object.entries(formats).map(([key,v])=><option value={key} key={key}>{v.label} · {v.width}×{v.height}</option>)}
              </select>
            </label>
            <label className="grid gap-1">Estilo
              <select value={style} onChange={e=>setStyle(e.target.value)}>
                {Object.entries(styles).map(([key,v])=><option value={key} key={key}>{v.label}</option>)}
              </select>
            </label>
            <label className="grid gap-1">Renderização
              <select value={steps} onChange={e=>setSteps(Number(e.target.value))}>
                <option value={2}>Rápida · 2 passos</option><option value={4}>Detalhada · 4 passos</option>
              </select>
            </label>
            <label className="grid gap-1">Semente
              <input value={seed} onChange={e=>setSeed(e.target.value)} placeholder="Aleatória" inputMode="numeric" maxLength={10} className="w-full rounded-lg bg-zinc-800 p-2 text-white"/>
            </label>
          </fieldset>}
        {draw && <p role="status" className="mb-2 flex items-center gap-2 text-xs text-violet-200">{busy ?
          <><span className="size-2 animate-pulse rounded-full bg-violet-400"/>Gerando no computador… Pode levar alguns minutos.</> :
          release?.studio ? "Repita a semente para comparar ajustes. Prefira descrições curtas em inglês." : "SD-Turbo local · 512 × 512. Descrições curtas em inglês costumam funcionar melhor."}</p>}
        {!reviewing && !draw && release?.vision && modelAvailable && !web && !attachment && (photo ?
          <div className="mb-3 flex w-full items-center gap-3 rounded-xl border border-indigo-400/30 bg-indigo-500/5 p-2">
            <Image src={photo} alt="Prévia da imagem" unoptimized width={108} height={80} className="h-20 w-28 rounded-lg object-contain"/>
            <p className="flex-1 text-xs text-zinc-300">Análise local · imagem descartada após envio. A resposta fica no histórico.</p>
            <button aria-label="Remover imagem" disabled={busy || reading} onClick={() => setPhoto("")}><X size={18}/></button>
          </div> :
          <label className="mb-2 inline-flex cursor-pointer items-center gap-2 rounded-full border border-white/15 px-3 py-1.5 text-sm text-zinc-300 hover:bg-white/10 focus-within:ring">
            <ImagePlus size={15}/> Anexar imagem
            <input type="file" aria-label="Anexar imagem" accept="image/jpeg,image/png,image/webp" className="sr-only" disabled={busy || reading}
              onChange={e => { const file = e.target.files?.[0]; e.target.value = ""; if (file) addPhoto(file); }}/>
          </label>)}
        {!reviewing && !draw && release?.web && modelAvailable && !attachment && !photo && <button type="button" aria-pressed={web}
          disabled={busy || reading} onClick={() => {setWebChoice(!web); setError("");}}
          className="mb-2 inline-flex items-center gap-2 rounded-full border border-white/15 px-3 py-1.5 text-sm text-zinc-300 hover:bg-white/10 aria-pressed:border-indigo-400 aria-pressed:bg-indigo-500/20 aria-pressed:text-indigo-200">
          <Globe size={15}/> Pesquisar na web
        </button>}
        {creating && !draw && <p role="status" className="mb-2 text-sm text-violet-200">Criando sua imagem no computador… Pode levar alguns minutos.</p>}
        {busy && !creating && !draw && !web && messages.at(-1)?.content === "" && <p role="status" className="mb-2 text-xs text-indigo-200">Preparando resposta local… Após uma pausa, o carregamento pode demorar.</p>}
        {web && !creating && <p role="status" className="mb-2 break-words text-xs text-indigo-200">{busy ? "Consultando páginas e preparando a resposta…" : release?.internet ? "Só neste envio para " + (search.headlines ? "Google Notícias" : "Wikipédia, Wikinotícias e MDN") + " · " + (search.query || (search.headlines ? "Manchetes gerais" : "Digite uma consulta")) + ". Evite dados pessoais. Clique no botão acima para cancelar." : "Só neste envio. Termos da pergunta vão para Wikipédia, Wikinotícias e MDN. Não inclua dados pessoais."}</p>}
        {!reviewing && !draw && !photo && !web && release?.documents && modelAvailable && <Attachment python={!!release.plan} key={revision} busy={busy || reading} loading={setReading} onChange={setAttachment}/>}</div><div className="flex items-end gap-3 rounded-2xl border border-white/15 bg-[#202128] p-3 shadow-xl"><textarea ref={composer} onPaste={event => {
        const file = event.clipboardData.files[0];
        if (reviewing || !file || !release?.vision) return;
        event.preventDefault();
        if (draw || web || attachment || photo) {setError("Remova o anexo ou desative a pesquisa antes de colar."); return;}
        addPhoto(file);
      }} aria-label={school ? "Exercício" : model === "nexus-code-static-v1" ? "Código Python" : release ? "Pergunta" : "Começo do texto"} maxLength={school ? 240 : reviewing ? 1500 : draw ? 400 : photo ? 1200 : web ? (release?.autoImage ? 400 : 240) : model === "nexus-original-v1" ? 2000 : 12000} placeholder={hud && release?.plan && !photo && !web && !attachment ? "Digite uma mensagem…" : school ? "Digite um exercício curto…" : draw ? "Descreva a cena, o estilo e as cores…" : photo ? "O que você quer saber sobre a imagem?" : !modelAvailable ? "Modelo desativado" : model === "nexus-code-static-v1" ? "Cole o código Python aqui..." : release?.autoImage && !attachment ? "Pergunte ou descreva a imagem que quer criar…" : release ? "Pergunte ou peça um código..." : "Digite o começo do texto..."} value={input} onChange={event => setInput(event.target.value)} onKeyDown={keyDown} disabled={busy || !modelAvailable} rows={1} className="max-h-40 min-h-10 flex-1 resize-none bg-transparent px-2 py-2 text-sm text-white placeholder:text-zinc-500"/><button aria-label={school ? "Resolver exercício" : draw ? "Gerar imagem" : model === "nexus-code-static-v1" ? "Analisar código" : release ? "Enviar pergunta" : "Gerar continuação"} onClick={send} disabled={offline || busy || reading || !input.trim() || !modelAvailable} className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-500 hover:bg-indigo-400"><Send size={18}/></button></div><p className="mt-2 text-center text-xs text-zinc-600">Enter envia · Shift+Enter quebra a linha · {draw ? "PNG salvo na conversa" : "Processamento local"}</p></div></div>
    </main>
  </div>;
}
