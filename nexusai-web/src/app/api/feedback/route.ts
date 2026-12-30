import { z } from "zod";
import { currentUser } from "@/lib/auth";
import { prisma } from "@/lib/db";
import { documentSource } from "@/lib/evaluation";

const schema = z.object({
  messageId:z.string().min(1).max(100),
  status:z.enum(["pass","adjust","fail"]),
  criterion:z.string().trim().max(600).optional()
}).strict();

export async function POST(request: Request) {
  const user = await currentUser();
  if (!user) return Response.json({error:"Entre na sua conta."},{status:401});
  if (!request.headers.get("content-type")?.startsWith("application/json"))
    return Response.json({error:"Formato inválido."},{status:415});
  const data = schema.safeParse(await request.json().catch(()=>null));
  if (!data.success) return Response.json({error:"Avaliação inválida."},{status:400});
  const {messageId,criterion} = data.data;
  const result = await prisma.$transaction(async tx=>{
    const message = await tx.message.findFirst({
      where:{id:messageId,role:"assistant",chat:{userId:user.id}},
      select:{chatId:true,content:true,replyToRequestId:true}
    });
    if (!message) return null;
    const input = message.replyToRequestId ? await tx.message.findFirst({
      where:{chatId:message.chatId,role:"user",requestId:message.replyToRequestId},select:{content:true}
    }) : null;
    const attachment = input?.content.split("\n\n📎 ")[1];
    const source = attachment && documentSource(attachment);
    const missing = attachment!==undefined && (!source || !message.content.endsWith("**Fonte do anexo** · \x60"+source+"\x60"));
    const status = data.data.status==="pass" && (missing || message.content.endsWith("[Resposta interrompida]")) ? "adjust" : data.data.status;
    return tx.feedback.upsert({where:{messageId},create:{messageId,status,criterion},update:{status,criterion}});
  });
  return result ? Response.json(result) : Response.json({error:"Resposta não encontrada."},{status:404});
}
