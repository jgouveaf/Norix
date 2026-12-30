import { currentUser } from "@/lib/auth";
import { prisma } from "@/lib/db";

type Context = { params: Promise<{ id: string }> };
export async function GET(_request: Request, context: Context) {
  const user = await currentUser();
  if (!user) return Response.json({ error: "Entre na sua conta." }, { status: 401 });
  const { id } = await context.params;
  const chat = await prisma.chat.findFirst({ where: { id, userId: user.id }, include: { messages: { orderBy: { createdAt: "asc" }, select: { id: true, feedback: {select:{status:true,criterion:true}}, requestId: true, role: true, content: true, createdAt: true, generated: { select: { messageId: true } } } } } });
  if (!chat) return Response.json({ error: "Conversa não encontrada." }, { status: 404 });
  return Response.json({ chat }, { headers: { "Cache-Control": "no-store" } });
}

export async function DELETE(_request: Request, context: Context) {
  const user = await currentUser();
  if (!user) return Response.json({ error: "Entre na sua conta." }, { status: 401 });
  const { id } = await context.params;
  const result = await prisma.chat.deleteMany({ where: { id, userId: user.id } });
  return result.count ? Response.json({ ok: true }) : Response.json({ error: "Conversa não encontrada." }, { status: 404 });
}
