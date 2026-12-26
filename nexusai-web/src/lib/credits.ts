import { prisma } from "@/lib/db";

export async function chargeFirstToken(userId: string, chatId: string, content: string, model: string, requestId: string,
  memory?: { key: string; content: string } | null) {
  return prisma.$transaction(async tx => {
    const charged = await tx.user.updateMany({ where: { id: userId, credits: { gt: 0 } }, data: { credits: { decrement: 1 } } });
    if (charged.count !== 1) throw new Error("Créditos insuficientes.");
    await tx.message.create({ data: { chatId, role: "user", content, requestId } });
    const chat = await tx.chat.findUniqueOrThrow({ where: { id: chatId }, select: { title: true, userId: true } });
    if (chat.userId !== userId) throw new Error("Conversa inválida.");
    if (memory) await tx.memory.upsert({
      where: { userId_key: { userId, key: memory.key } },
      create: { userId, ...memory }, update: { content: memory.content },
    });
    await tx.chat.update({ where: { id: chatId }, data: { model, ...(chat.title === "Nova conversa" ? { title: content.slice(0, 60) } : {}) } });
    const user = await tx.user.findUniqueOrThrow({ where: { id: userId }, select: { credits: true } });
    return user.credits;
  });
}
