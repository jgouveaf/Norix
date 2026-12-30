import { useState } from "react";
import { Paperclip, X } from "lucide-react";

export function Attachment({busy, onChange, loading, python=false}: {
  python?: boolean;
  busy: boolean; onChange: (text: string) => void; loading: (value: boolean) => void;
}) {
  const [doc, setDoc] = useState<{name: string; parts: string[]; partial: boolean}>();
  const [page, setPage] = useState(0);
  const [status, setStatus] = useState("");
  function select(index: number, file = doc) {
    setPage(index);
    onChange(file ? file.name + " · parte " + (index + 1) + "/" + file.parts.length + "\n" + file.parts[index] : "");
  }
  async function read(file: File) {
    if (!file.size || file.size > 2000000) return setStatus("Escolha um arquivo de até 2 MB com conteúdo.");
    loading(true);
    setStatus("Lendo no computador…");
    try {
      const ext = file.name.split(".").pop()?.toLowerCase() || "";
      const response = await fetch("/api/documents?ext=" + encodeURIComponent(ext), {method: "POST", body: file});
      const data = await response.json();
      if (!response.ok) throw new Error(data.error);
      const whole = python && ext==="py" && !data.partial && data.text.length<=12000;
      const parts = whole ? [data.text] : data.text.match(/[\s\S]{1,3600}/gu) as string[];
      const next = {name: file.name.slice(-150), parts, partial: data.partial};
      setDoc(next); select(0, next); setStatus("");
    } catch (e) { setStatus(e instanceof Error ? e.message : "Falha de leitura."); }
    finally { loading(false); }
  }
  return <div className="mb-2 text-sm text-zinc-300">
    {!doc && <label className="inline-flex cursor-pointer items-center gap-2 rounded-full border border-white/15 px-3 py-1.5 hover:bg-white/10">
      <Paperclip size={15}/> Anexar arquivo
      <input className="sr-only" type="file" disabled={busy}
        accept=".pdf,.docx,.xlsx,.csv,.tsv,.txt,.md,.json,.py,.js,.ts,.tsx,.jsx,.cpp,.c,.h,.cs,.java,.html,.css,.sql,.rs,.go,.ino"
        onChange={e => { const file = e.target.files?.[0]; e.target.value = ""; if (file) void read(file); }}/>
    </label>}
    {status && <span role="status" className="ml-2">{status}</span>}
    {doc && <div className="rounded-xl border border-indigo-400/30 bg-indigo-500/5 p-3">
      <div className="flex items-center gap-3"><strong className="min-w-0 flex-1 truncate">{doc.name}</strong>
        <select aria-label="Trecho enviado" className="bg-zinc-900" disabled={busy} value={page} onChange={e => select(Number(e.target.value))}>
          {doc.parts.map((_, i) => <option key={i} value={i}>Parte {i+1} de {doc.parts.length}</option>)}
        </select>
        <button aria-label="Remover anexo" disabled={busy} onClick={() => {setDoc(undefined); onChange("");}}><X size={18}/></button>
      </div>
      <pre className="my-2 max-h-28 overflow-auto whitespace-pre-wrap break-all text-xs">{doc.parts[page]}</pre>
      <p className="text-xs text-indigo-200">{doc.partial && "Prévia limitada aos primeiros 100 mil caracteres. "}{python && doc.name.toLowerCase().endsWith(".py") ? doc.parts.length===1 ? "Digite “Revise o código” para analisar o arquivo inteiro localmente." : "O arquivo supera 12 mil caracteres. A revisão completa exige um módulo menor." : "Só esta parte será salva com a pergunta."}</p>
    </div>}
  </div>;
}
