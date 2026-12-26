import { currentUser } from "@/lib/auth";
import { prisma } from "@/lib/db";

export async function GET() {
  const user = await currentUser();
  if (!user) return new Response(null, { status: 401 });
  const rows = await prisma.memory.findMany({ where: { userId: user.id },
    select: { id: true, content: true }, orderBy: { updatedAt: "desc" } });
  return Response.json(rows, { headers: { "Cache-Control": "no-store" } });
}

export async function DELETE(request: Request) {
  const user = await currentUser();
  if (!user) return new Response(null, { status: 401 });
  const id = new URL(request.url).searchParams.get("id");
  if (!id) return new Response(null, { status: 400 });
  const { count } = await prisma.memory.deleteMany({ where: { id, userId: user.id } });
  return new Response(null, { status: count ? 204 : 404 });
}
