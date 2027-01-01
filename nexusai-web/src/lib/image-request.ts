// Só comandos diretos. Perguntas sobre geração continuam no chat.
export function imageRequest(message: string, fastImages = false) {
  const text = message.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().trim()
    .replace(/^(?:(?:oi|ola|hey|chat|norix|noryzi|nivulora|nexus(?: ai)?|por favor|pfvr|pfv)[,!:\s]+)+/, "")
    .replace(/^(?:voce |vc |tu |ce )?(?:pode|poderia|consegue|quero que (?:voce|vc)|preciso que (?:voce|vc))\s+/, "")
    .replace(/^(?:por favor[ ,]+)?(?:me )?/, "");
  if (/^(?:manda|mande|envie)\b.*\b(?:para|pro|pelo|no|por)\s+(?:o |a )?(?:whatsapp|email|instagram|telegram|gmail)\b/.test(text)) return null;
  const visual = /^(?:mandar?|mande|desenvolva|criar?|crie|gerar?|gere|faz(?:er)?|faca|produz(?:ir)?|produza|montar?|monte|quero|queria|gostaria de|preciso de)\s+(?:(?:pra mim|para mim|ai|me|uma?|o|a|minha?|realista|bonit[ao]|nov[ao]|bela?|linda?|outr[ao]|em)\s+)*(?:imagem|imagens|foto|fotografia|ilustracao|desenho|pintura|retrato|poster|cartaz|wallpaper|papel de parede|logo|logotipo|logomarca|arte|capa de (?:livro|album)|banner|avatar|pixel art|thumbnail)\b/;
  if (!visual.test(text) && !/^(?:desenhar?|desenhe|ilustre|ilustrar?|pinte|pintar?|\/imagem)\s+(?!um (?:plano|sistema|algoritmo|fluxo|projeto|banco de dados)\b)\S/.test(text)) return null;
  if (/\b(?:imagem|foto|desenho|arte)\s+(?:docker|iso|mental|em (?:python|html|css|svg|ascii)|com (?:python|html|css))\b/.test(text)) return null;
  const format = /\b(?:vertical|formato retrato|stories|9:16)\b/.test(text) ? "portrait"
    : /\b(?:horizontal|panoramic[ao]|formato paisagem|wallpaper|papel de parede|16:9)\b/.test(text) ? "landscape" : "square";
  const style = /\bpixel[ -]?art\b/.test(text) ? "pixel" : /\bguache\b/.test(text) ? "gouache"
    : /\bcinema(?:tografic[ao])?\b/.test(text) ? "cinema" : /\b(?:foto|fotografia|fotorrealista|realista)\b/.test(text) ? "photo" : "natural";
  const detailed = /\b(?:alta qualidade|qualidade maxima|mais detalhes|bem detalhad[ao]|ultra detalhad[ao]|4 passos|quatro passos)\b/.test(text);
  return {format, style, steps: fastImages && !detailed ? 2 : 4};
}
