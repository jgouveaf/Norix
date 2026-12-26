import { prisma } from "./db";

const normalize = (s: string) => s.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").replace(/\s+/g, " ").trim();
const terms = (s: string) => new Set(normalize(s).match(/[a-z0-9]{3,}/g)?.filter(t =>
  !["meu","minha","qual","que","como","dos","uma","para","com","por","voce","lembra","mais","sobre"].includes(t)));

export function extractMemory(input: string) {
  if (input.length > 320 || /[\r\n?`]/.test(input)) return null;
  const content = input.replace(/^(?:lembre(?:-se)?|guarde|memorize|salve na memória)(?: de)?(?: que)?(?:\s*:\s*|\s+)/i, "").trim();
  const text = normalize(content).replace(/[.!]+$/, "");
  if (!text || content.length > 280 || /senha|password|token|segredo|chave|api.key|cpf|cartao|pin\b|\d{8}|@|https?:|sk-/.test(text)) return null;
  const name = /^(?:meu nome e |me chamo |me chame de )/.test(text);
  const style = /^(?:eu )?prefiro respostas? /.test(text);
  if (content === input && !name && !style && !/^(?:eu )?prefiro /.test(text)) return null;
  const subject = text.match(/^((?:o |a )?(?:meu|minha) .{1,65}?) (?:e|se chama|chama-se) /)?.[1];
  const key = name ? "nome" : style ? "estilo" : subject?.replace(/^[oa] /, "") || text;
  return { key, content };
}

export async function recall(userId: string, input: string, skip?: string) {
  const rows = await prisma.memory.findMany({ where: { userId }, orderBy: { updatedAt: "desc" },
    select: { key: true, content: true } });
  const query = terms(input);
  const broad = /lembra de mim|sabe sobre mim|minhas memorias/.test(normalize(input));
  return rows.filter(row => row.key !== skip).map(row => {
    const overlap = [...terms(row.content)].filter(t => query.has(t)).length;
    return { content: row.content, score: overlap * 2 + Number(broad || ["nome","estilo"].includes(row.key)) };
  }).filter(row => row.score > 0).sort((a,b) => b.score - a.score).slice(0, 4).map(row => row.content);
}
