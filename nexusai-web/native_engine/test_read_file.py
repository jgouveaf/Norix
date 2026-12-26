import io
import unittest
from zipfile import ZipFile
from native_engine.read_file import extract


def archive(parts):
    data = io.BytesIO()
    with ZipFile(data, "w") as z:
        for name, text in parts.items():
            z.writestr(name, text)
    return data.getvalue()


class Files(unittest.TestCase):
    def test_docx(self):
        doc = archive({"word/document.xml": "<doc><p><r><t>Olá</t></r></p></doc>"})
        self.assertEqual(list(extract(doc, "docx")), ["Olá"])

    def test_xlsx(self):
        sheet = archive({
            "xl/_rels/workbook.xml.rels": '<rels><rel Id="r1" Target="worksheets/sheet1.xml"/></rels>',
            "xl/workbook.xml": '<book xmlns:r="test"><sheet name="Loja" r:id="r1"/></book>',
            "xl/sharedStrings.xml": "<sst><si><t>Caneta</t></si></sst>",
            "xl/worksheets/sheet1.xml": '<sheet><row><c r="A1" t="s"><v>0</v></c><c r="B1"><v>32</v></c></row></sheet>'
        })
        self.assertEqual(list(extract(sheet, "xlsx")), ["Aba Loja", "A1=Caneta | B1=32"])

    def test_plain(self):
        for ext in ("py", "csv", "txt", "js"):
            self.assertEqual(list(extract(b"raise Exception()", ext)), ["raise Exception()"])

    def test_invalid(self):
        for data, ext in [(b"x", "exe"), (b"x"*2000001, "md"), (b"\0", "py")]:
            with self.assertRaises(ValueError):
                list(extract(data, ext))
