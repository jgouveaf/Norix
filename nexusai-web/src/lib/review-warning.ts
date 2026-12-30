export function reviewWarning(answer: string) {
  if (!/\bCopy-Item\b/i.test(answer) || !/(?:^|[^\w-])-Force\b/i.test(answer)) return "";
  return "\n\n**Verificação da Noryzi** — \x60-Force\x60 não impede sobrescrita. Para preservar o destino, confira o caminho completo e use uma operação que falhe se o arquivo já existir, como \x60[System.IO.File]::Copy($origem, $destino, $false)\x60 com caminhos absolutos.";
}
