import { currentUser } from "@/lib/auth";

export async function GET() {
  const user = await currentUser();
  if (!user) return Response.json({ error: "Entre na sua conta." }, { status: 401 });
  return Response.json(user, { headers: { "Cache-Control": "no-store" } });
}
