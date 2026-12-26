import { PrismaClient } from "@prisma/client";

const email = process.argv[2]?.trim().toLowerCase();
if (!email) { console.error("Uso: npm run admin:promote -- seu@email.com"); process.exit(1); }
const prisma = new PrismaClient();
try {
  const user = await prisma.user.update({ where: { email }, data: { isAdmin: true }, select: { email: true } });
  console.log(`Administrador: ${user.email}`);
} catch { console.error("Usuário não encontrado. Cadastre a conta primeiro."); process.exitCode = 1; }
finally { await prisma.$disconnect(); }
