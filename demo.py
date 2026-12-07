from pathlib import Path
from tempfile import mkdtemp

from openpyxl import Workbook
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject


def create_demo(parent):
    root = Path(mkdtemp(prefix="PDFProtect-demo-", dir=parent))
    inputs = root / "Input"
    inputs.mkdir()
    wb = Workbook()
    sheet = wb.active
    sheet.title = "Register"
    sheet.append(["namadocument.pdf", "ic", "status"])
    for number in range(1, 4):
        name = f"Sample{number:03}.pdf"
        sheet.append([name, f"00990000{number:04}", "Pending"])
        sheet.cell(number + 1, 2).number_format = "@"
        writer = PdfWriter()
        page = writer.add_blank_page(width=595, height=842)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                 NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        content = DecodedStreamObject()
        content.set_data(f"BT /F1 18 Tf 50 740 Td (PDF Protect - Demo {number}) Tj ET".encode())
        page.replace_contents(content)
        writer.write(inputs / name)
        writer.close()
    for col, width in zip("ABC", (26, 22, 22)):
        sheet.column_dimensions[col].width = width
    wb.save(root / "Register.xlsx")
    wb.close()
    return root
