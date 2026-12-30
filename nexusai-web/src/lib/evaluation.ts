export const statuses = {pass:"Concluído / Aprovado", adjust:"Em ajuste", fail:"Pendente / Falha"};
export type Rating = keyof typeof statuses;
export type FeedbackData = { status: Rating; criterion: string };

export function documentSource(attachment:string) {
  const match = /^([^\r\n]{1,255}) · parte ([1-9]\d{0,4})\/([1-9]\d{0,4})\r?\n/.exec(attachment);
  if (!match || Number(match[2])>Number(match[3])) return "";
  return match[1].replace(/[\x00-\x1f\x60]/g," ")+" · parte "+match[2]+"/"+match[3];
}
