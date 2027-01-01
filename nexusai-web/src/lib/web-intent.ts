// Compartilhado entre o aviso antes do envio e a consulta no servidor.
export function webIntent(input: string) {
  const text = input.trim().replace(/^(?:norix[,! ]+|noryzi[,! ]+|por favor[, ]+|pfvr[, ]+|(?:voc[eê] |vc )?(?:pode|consegue) |me )+/i, "");
  const command = /^(?:\/web|pesquis(?:e|a|ar)|busque|busca|procure|procura)(?:\s+(?:na internet|na web|no google|online|pra mim|para mim|sobre|a[ií]))*[: ,]+/i;
  const subject = text.replace(command, "").replace(/[?!]+$/, "").trim();
  const news = /^(?:(?:quais s[aã]o|mostre|mostra|traga|quero ver|manda)\s+)?(?:as )?(?:(?:[uú]ltimas|principais) )?(?:not[ií]cias|manchetes)(?: de hoje| recentes| atuais)?(?: (?:sobre|do|da|dos|das|de|em))?(?:[: ,]+|$)/i;
  const headlines = news.test(subject);
  const query = subject.replace(news, "").replace(/\s+(?:por favor|pfvr)$/i,"").trim();
  const local = /(?:https?:\/\/|@|\b(?:senha|token|cpf|chave|anexo|documentos?|arquivos?|hist[oó]rico|meus? emails?|minhas? mensagens?|mem[oó]rias?|pastas?|conversas?|meu pc|meu computador)\b)/i.test(text) || /\b(?:sem (?:usar )?(?:internet|a web|a internet|pesquisar)|offline|no (?:meu )?(?:arquivo|documento|hist[oó]rico|computador|pc)|na (?:minha )?(?:pasta|mem[oó]ria|conversa)|nos meus arquivos)\b/i.test(text);
  const today = /\bhoje\b/i.test(subject);
  return {auto: !local && (command.test(text) || headlines), headlines, today,
    query: headlines ? query.replace(/\s+hoje$/i,"") : subject};
}
