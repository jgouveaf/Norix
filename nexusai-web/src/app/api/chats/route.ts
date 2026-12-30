import { z } from "zod";
import { currentUser } from "@/lib/auth";
import { prisma } from "@/lib/db";
import { installedModels } from "@/lib/native-engine";

export async function GET(request: Request) {
  const user = await currentUser();
  if (!user) return Response.json({ error: "Entre na sua conta." }, { status: 401 });
  const cursor = new URL(request.url).searchParams.get("cursor");
  if (cursor && !(await prisma.chat.findFirst({ where: { id: cursor, userId: user.id }, select: { id: true } }))) return Response.json({ error: "Cursor inválido." }, { status: 400 });
  const page = await prisma.chat.findMany({ where: { userId: user.id }, orderBy: [{ createdAt: "desc" }, { id: "desc" }], take: 51, ...(cursor ? { cursor: { id: cursor }, skip: 1 } : {}), select: { id: true, title: true, model: true, createdAt: true } });
  const chats = page.slice(0, 50);
  return Response.json({ chats, nextCursor: page.length > 50 ? chats.at(-1)?.id : null }, { headers: { "Cache-Control": "no-store" } });
}

export async function POST(request: Request) {
  const user = await currentUser();
  if (!user) return Response.json({ error: "Entre na sua conta." }, { status: 401 });
  const parsed = z.object({ model: z.string().min(1).max(200) }).safeParse(await request.json().catch(() => null));
  if (!parsed.success) return Response.json({ error: "Modelo inválido." }, { status: 400 });
  let models: string[];
  try { models = await installedModels(); } catch { return Response.json({ error: "Motor Nivulora indisponível." }, { status: 503 }); }
  if (!models.includes(parsed.data.model)) return Response.json({ error: "Modelo Nivulora não disponível." }, { status: 400 });
  const chat = await prisma.chat.create({ data: { title: "Nova conversa", userId: user.id, model: parsed.data.model } });
  return Response.json({ chat }, { status: 201 });
}
