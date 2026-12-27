import sharp from "sharp";

// Apenas bytes locais. A recodificação remove EXIF e limita o custo visual.
export async function prepareImage(input: string) {
  const match = /^data:image\/(jpeg|png|webp);base64,([A-Za-z0-9+/]+={0,2})$/.exec(input);
  if (!match) throw new Error("Formato inválido");
  const bytes = Buffer.from(match[2], "base64");
  if (!bytes.length || bytes.length > 5000000) throw new Error("Tamanho inválido");
  const image = sharp(bytes, { limitInputPixels: 24000000, failOn: "error" });
  const info = await image.metadata();
  if (info.format !== match[1] || (info.pages ?? 1) !== 1) throw new Error("Imagem incompatível");
  const jpeg = await image.autoOrient().resize(1280, 1280, { fit: "inside", withoutEnlargement: true })
    .flatten({ background: "#ffffff" }).jpeg({ quality: 88 }).toBuffer();
  if (jpeg.length > 1500000) throw new Error("Recorte a imagem");
  return jpeg.toString("base64");
}
