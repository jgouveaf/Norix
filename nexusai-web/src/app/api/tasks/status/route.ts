import { currentUser } from "@/lib/auth";
import { nexus2Request } from "@/lib/nexus2-runtime";

export async function GET() {
  const user = await currentUser();
  if (!user?.isAdmin) return Response.json({ error: "Acesso restrito ao administrador." }, { status: 403 });
  try {
    const response = await nexus2Request("/capabilities");
    return Response.json(await response.json(), { status: response.status });
  } catch {
    return Response.json({ sandbox_ready: false, detail: "Runtime Nexus 2.0 indisponível." }, { status: 503 });
  }
}
