import { currentUser } from "@/lib/auth";
import { installedModels } from "@/lib/native-engine";

export async function GET() {
  if (!(await currentUser())) return Response.json({ error: "Entre na sua conta." }, { status: 401 });
  try { return Response.json({ models: await installedModels() }, { headers: { "Cache-Control": "no-store" } }); }
  catch { return Response.json({ error: "Motor Nivulora indisponível. Inicie o serviço Python local." }, { status: 503 }); }
}
