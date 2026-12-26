import { z } from "zod";
import { currentUser } from "@/lib/auth";
import { prisma } from "@/lib/db";

export async function GET() {
  const admin = await currentUser();
  if (!admin?.isAdmin) return Response.json({ error: "Acesso negado." }, { status: 403 });
  const users = await prisma.user.findMany({ orderBy: { createdAt: "desc" }, select: { id: true, name: true, email: true, credits: true, isAdmin: true, createdAt: true } });
  return Response.json({ users }, { headers: { "Cache-Control": "no-store" } });
}

export async function POST(request: Request) {
  const admin = await currentUser();
  if (!admin?.isAdmin) return Response.json({ error: "Acesso negado." }, { status: 403 });
  const parsed = z.object({ userId: z.string().min(1), amount: z.number().int().min(1).max(10000) }).safeParse(await request.json().catch(() => null));
  if (!parsed.success) return Response.json({ error: "Informe usuário e quantidade entre 1 e 10000." }, { status: 400 });
  try {
    const user = await prisma.user.update({ where: { id: parsed.data.userId }, data: { credits: { increment: parsed.data.amount } }, select: { id: true, credits: true } });
    return Response.json({ user });
  } catch { return Response.json({ error: "Usuário não encontrado." }, { status: 404 }); }
}
