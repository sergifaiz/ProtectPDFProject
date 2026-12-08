"""Build-time functional check executed inside the packaged application."""
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import Workbook, load_workbook
from pypdf import PdfReader, PdfWriter

from protect import batch


def verify_batch():
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        inputs = folder / "Input"
        inputs.mkdir()
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Register"
        sheet.append(["namadocument.pdf", "ic", "status"])
        for number in range(50):
            name = f"Sample{number}.pdf"
            sheet.append([name, f"demo-{number}", None])
            with PdfWriter() as writer:
                writer.add_blank_page(width=100 + number, height=200)
                writer.write(inputs / name)
        workbook.save(folder / "Register.xlsx")
        workbook.close()
        if batch(folder, write=True) != (50, 50, []):
            raise RuntimeError("Incomplete PDF batch")
        workbook = load_workbook(folder / "Register.xlsx")
        try:
            for number, (name, password, status) in enumerate(
                workbook.active.iter_rows(min_row=2, values_only=True)
            ):
                with (folder / "Protected" / name).open("rb") as stream:
                    pdf = PdfReader(stream)
                    if status != "Protected" or not pdf.is_encrypted or pdf.decrypt("wrong") or not pdf.decrypt(password):
                        raise RuntimeError(f"Password verification failed for {name}")
                    if pdf.pages[0].mediabox.width != 100 + number:
                        raise RuntimeError(f"Wrong document for {name}")
        finally:
            workbook.close()
