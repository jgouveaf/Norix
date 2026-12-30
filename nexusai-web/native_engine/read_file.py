"""Leitor local. Recebe bytes no stdin, nunca abre caminhos do usuário."""
from io import BytesIO
from zipfile import ZipFile
import json
import re
import sys
from defusedxml.ElementTree import fromstring


def office(data, ext):
    with ZipFile(BytesIO(data)) as z:
        if len(z.filelist) > 800 or sum(i.file_size for i in z.filelist) > 12_000_000:
            raise ValueError()
        def xml(name):
            return fromstring(z.read(name), forbid_dtd=True)
        def text(node):
            return "".join(t.text or "" for t in node.iterfind(".//{*}t"))
        if ext == "docx":
            for p in xml("word/document.xml").iterfind(".//{*}p"):
                yield text(p)
            return
        shared = [text(si) for si in xml("xl/sharedStrings.xml")] if "xl/sharedStrings.xml" in z.namelist() else []
        targets = {rel.get("Id"): rel.get("Target") for rel in xml("xl/_rels/workbook.xml.rels")}
        for sheet in xml("xl/workbook.xml").iterfind(".//{*}sheet"):
            if sheet.get("state", "visible") != "visible":
                continue
            target = targets[next(v for k, v in sheet.attrib.items() if k.endswith("}id"))]
            name = target[1:] if target.startswith("/") else "xl/" + target
            if not re.fullmatch(r"xl/worksheets/[^/]+\.xml", name):
                continue
            yield "Aba " + sheet.get("name", "")
            for row in xml(name).iterfind(".//{*}row"):
                if row.get("hidden") in ("1", "true"):
                    continue
                cells = []
                for c in row.findall("{*}c"):
                    value = c.findtext("{*}v") or ""
                    if c.get("t") == "s":
                        value = shared[int(value)]
                    elif c.get("t") == "inlineStr":
                        value = text(c)
                    if value:
                        cells.append(c.get("r", "") + "=" + value)
                yield " | ".join(cells)


def extract(data, ext):
    if not 0 < len(data) <= 2_000_000:
        raise ValueError()
    if ext == "pdf":
        from pypdf import PdfReader
        pdf = PdfReader(BytesIO(data))
        if pdf.is_encrypted or len(pdf.pages) > 60:
            raise ValueError()
        for i, page in enumerate(pdf.pages, 1):
            text = page.extract_text().strip()
            if text:
                yield f"Página {i}\n{text}"
    elif ext in ("docx", "xlsx"):
        yield from office(data, ext)
    elif ext in "txt md csv tsv json py js ts tsx jsx cpp c h cs java html css sql rs go ino".split():
        text = data.decode("utf-8-sig")
        if "\0" in text:
            raise ValueError()
        yield text
    else:
        raise ValueError()


if __name__ == "__main__":
    try:
        parts = []
        size = 0
        for part in extract(sys.stdin.buffer.read(2_000_001), sys.argv[1]):
            if not part.strip():
                continue
            parts.append(part)
            size += len(part) + 1
            if size > 100_000:
                break
        result = "\n".join(parts)
        if sys.argv[1]!="py":
            result = result.strip()
        if not result:
            raise ValueError()
        print(json.dumps(dict(text=result[:100_000], partial=len(result) > 100_000 or size > 100_000)))
    except Exception:
        sys.exit(1)
