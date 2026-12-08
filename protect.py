from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile



@contextmanager
def temporary_output(destination):
    with NamedTemporaryFile(dir=destination.parent, delete=False) as temp:
        path = Path(temp.name)
    try:
        yield path
        path.replace(destination)
    finally:
        path.unlink(missing_ok=True)


def kunci_pdf(source, output, ic):
    from pypdf import PdfWriter

    with temporary_output(output) as temp:
        writer = PdfWriter(clone_from=source)
        try:
            writer.encrypt(user_password=ic, algorithm="AES-256")
            writer.write(temp)
        finally:
            writer.close()


def batch(folder, write=False, progress=None):
    book = folder / "Register.xlsx"
    inputs = folder / "Input"
    output = folder / "Protected"
    if not book.is_file() or not inputs.is_dir():
        raise ValueError("Choose the folder containing Register.xlsx and Input.")
    if (folder / "~$Register.xlsx").exists():
        raise ValueError("Close Register.xlsx in Excel and try again.")
    if progress:
        progress("Loading Excel reader…")
    from openpyxl import load_workbook
    if write:
        from pypdf.errors import DependencyError
    if progress:
        progress("Reading Register.xlsx…")
    wb = load_workbook(book, read_only=not write)
    try:
        if "Register" not in wb.sheetnames:
            raise ValueError("Rename the worksheet to Register.")
        sheet = wb["Register"]
        if [str(sheet.cell(1, i).value).strip().lower() for i in (1, 2, 3)] != ["namadocument.pdf", "ic", "status"]:
            raise ValueError("Expected row 1: namadocument.pdf, ic, status.")
        if progress:
            progress("Matching register rows with Input…")
        rows = [ r for r in sheet.iter_rows(min_row=2, max_col=3)
                if r[0].value is not None or r[1].value is not None]
        names = Counter(str(r[0].value or "").strip().casefold() for r in rows)
        files = {p.name.casefold(): p for p in inputs.iterdir()
                 if p.is_file() and p.suffix.lower() == ".pdf"}
        details = []
        ready = 0
        if write:
            output.mkdir(exist_ok=True)
        for name_cell, ic_cell, status_cell in rows:
            name = str(name_cell.value or "").strip()
            key = name.casefold()
            value = ic_cell.value
            ic = str(value) if ic_cell.data_type in ("s", "n") and value is not None else ""
            if not name or key not in files:
                status = "PDF missing from Input"
            elif names[key] > 1:
                status = "Duplicate filename in register"
            elif not ic.strip():
                status = "Enter an IC as text or a number"
            else:
                status = "Ready"
                if write:
                    try:
                        kunci_pdf(files[key], output / files[key].name, ic)
                        status = "Protected"
                    except DependencyError as error:
                        raise RuntimeError(f"PDF dependency unavailable: {error}") from error
                    except Exception as error:
                        status = f"Could not protect PDF ({type(error).__name__})"
                if status in ("Ready", "Protected"):
                    ready += 1
            if status not in ("Ready", "Protected"):
                details.append(f"Row {next(cell.row for cell in (name_cell, ic_cell) if cell.value is not None)} | {name or '(blank)'} | {status}")
            if write:
                status_cell.value = status
        for key in sorted(files.keys() - names.keys()):
            details.append(f"{files[key].name} | Missing register row")
        if write:
            with temporary_output(book) as temp:
                wb.save(temp)
        return len(rows), ready, details
    finally:
        wb.close()


if __name__ == "__main__":
    total, done, issues = batch(Path(__file__).resolve().parent, write=True)
    print(f"Protected: {done}/{total}")
    for issue in issues:
        print(issue)
