import { hash } from "bcryptjs";
import { Prisma } from "@prisma/client";
import { z } from "zod";
import { prisma } from "@/lib/db";

const input = z.object({ name: z.string().trim().min(2).max(80), email: z.email().max(254), password: z.string().min(8).refine(value => Buffer.byteLength(value, "utf8") <= 72) });

export async function POST(request: Request) {
  try {
    const data = input.parse(await request.json());
    const email = data.email.trim().toLowerCase();
    const password = await hash(data.password, 12);
    await prisma.user.create({ data: { name: data.name, email, password } });
    return Response.json({ ok: true }, { status: 201 });
  } catch (error) {
    if (error instanceof Prisma.PrismaClientKnownRequestError && error.code === "P2002") return Response.json({ error: "Este e-mail já está cadastrado." }, { status: 409 });
    if (error instanceof z.ZodError || error instanceof SyntaxError) return Response.json({ error: "Confira nome, e-mail e senha (mínimo de 8 caracteres)." }, { status: 400 });
    return Response.json({ error: "Não foi possível criar a conta." }, { status: 500 });
  }
}
