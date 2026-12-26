import { z } from "zod";
import { currentUser } from "@/lib/auth";
import { nexus2Request } from "@/lib/nexus2-runtime";

export async function POST(request: Request) {
  const user = await currentUser();
  if (!user?.isAdmin) return Response.json({ error: "Acesso restrito ao administrador." }, { status: 403 });
  const parsed = z.object({ goal: z.string().trim().min(3).max(12000), research: z.boolean().default(false), static: z.boolean().default(false) })
    .safeParse(await request.json().catch(() => null));
  if (!parsed.success) return Response.json({ error: "Descreva uma tarefa de 3 a 12000 caracteres." }, { status: 400 });
  try {
    const response = await nexus2Request("/tasks", { method: "POST", body: JSON.stringify(parsed.data) });
    const data = await response.json();
    return Response.json(response.ok ? data : { error: data.detail || "Falha ao iniciar a tarefa." },
      { status: response.status });
  } catch {
    return Response.json({ error: "Runtime Nexus 2.0 indisponível. Verifique o serviço local." }, { status: 503 });
  }
}
