import { currentUser } from "@/lib/auth";
import { prisma } from "@/lib/db";

export async function GET() {
  const admin = await currentUser();
  if (!admin?.isAdmin) return Response.json({ error: "Acesso negado." }, { status: 403 });
  const users = await prisma.user.findMany({ orderBy: { createdAt: "desc" }, select: { id: true, name: true, email: true, credits: true, isAdmin: true, createdAt: true } });
  return Response.json({ users }, { headers: { "Cache-Control": "no-store" } });
}
