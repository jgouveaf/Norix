import { currentUser } from "@/lib/auth";
import { nexus2Request } from "@/lib/nexus2-runtime";

export async function GET(_request: Request, { params }: { params: Promise<{ id: string }> }) {
  const user = await currentUser();
  if (!user?.isAdmin) return Response.json({ error: "Acesso restrito ao administrador." }, { status: 403 });
  const { id } = await params;
  if (!/^[a-f0-9]{32}$/.test(id)) return Response.json({ error: "ID inválido." }, { status: 400 });
  try {
    const download = new URL(_request.url).searchParams.get("download") === "1";
    const response = await nexus2Request(`/tasks/${id}` + (download ? "?download=true" : ""));
    if (download && response.ok) return new Response(response.body, { headers: {
      "Content-Type": "application/octet-stream", "Content-Disposition": "attachment; filename=index.html",
      "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
    } });
    const data = await response.json();
    return Response.json(response.ok ? data : { error: data.detail || "Falha ao consultar a tarefa." },
      { status: response.status });
  } catch {
    return Response.json({ error: "Runtime Nexus 2.0 indisponível." }, { status: 503 });
  }
}
