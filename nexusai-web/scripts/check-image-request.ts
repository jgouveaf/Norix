import assert from "node:assert/strict";
import { imageRequest } from "../src/lib/image-request";

const cases = [
  ["Crie a imagem do Sonic","square","natural"],
  ["Manda uma imagem de um gato","square","natural"],
  ["Cê consegue fazer uma foto de uma moto?","square","photo"],
  ["Me faz uma imagem realista de um barco","square","photo"],
  ["Crie uma imagem de um gato", "square", "natural"],
  ["Nivulora, desenha um dragão", "square", "natural"],
  ["Noryzi, desenha um dragão", "square", "natural"],
  ["Nexus, desenha um dragão", "square", "natural"],
  ["Você pode gerar uma foto vertical de um cachorro?", "portrait", "photo"],
  ["Por favor, faz pra mim uma arte horizontal em guache", "landscape", "gouache"],
  ["Quero um wallpaper em pixel art", "landscape", "pixel"],
  ["Gere uma ilustração de um castelo", "square", "natural"],
  ["Me faça uma imagem em formato retrato", "portrait", "natural"],
  ["Cria uma imagem de uma paisagem", "square", "natural"],
  ["Pode desenhar um foguete?", "square", "natural"],
  ["Crie um pôster cinematográfico", "square", "cinema"],
];
for (const [text, format, style] of cases)
  assert.deepEqual(imageRequest(text), {format, style, steps:4}, text);

const chat = [
  "Manda uma foto pelo WhatsApp",
  "Como criar uma imagem?", "Não desenhe nada", "Me explique como gerar imagens",
  "Crie um código para gerar uma imagem", "Gere uma imagem Docker",
  "Faça uma imagem em Python", "O que é uma fotografia?", "Desenhe um sistema de dados",
  "Explique a frase: crie uma imagem de uma casa", "Crie uma função de soma",
];
for (const text of chat) assert.equal(imageRequest(text), null, text);
console.log("OK", cases.length, "pedidos de imagem e", chat.length, "pedidos de texto.");

for (const [text] of cases) assert.equal(imageRequest(text, true)?.steps, 2);
for (const text of chat) assert.equal(imageRequest(text, true), null);
for (const request of ["alta qualidade", "quatro passos", "qualidade máxima"])
  assert.equal(imageRequest("Desenhe um pássaro em " + request, true)?.steps, 4);
console.log("OK 0.9.1 com dois passos e opção de quatro.");
