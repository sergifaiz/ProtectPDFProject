from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

from openpyxl import load_workbook
from pypdf import PdfWriter


folder_projek = Path(__file__).resolve().parent
folder_input = folder_projek / "Input"
folder_output = folder_projek / "Protected"
fail_excel = folder_projek / "Register.xlsx"


def kunci_pdf(fail_asal, fail_output, ic):
    # Tulis ke fail sementara supaya output lama kekal jika proses gagal.
    with NamedTemporaryFile(dir=folder_output, suffix=".tmp", delete=False) as temp:
        fail_sementara = Path(temp.name)

    try:
        writer = PdfWriter(clone_from=fail_asal)
        try:
            writer.encrypt(user_password=ic, algorithm="AES-256")
            writer.write(fail_sementara)
        finally:
            writer.close()

        fail_sementara.replace(fail_output)
    finally:
        fail_sementara.unlink(missing_ok=True)


def main():
    if not fail_excel.is_file():
        raise SystemExit("Register.xlsx tak dijumpai dalam folder projek.")

    if not folder_input.is_dir():
        raise SystemExit("Folder Input tak dijumpai.")

    if (folder_projek / "~$Register.xlsx").exists():
        raise SystemExit("Tutup Register.xlsx dalam Excel, kemudian run semula.")

    folder_output.mkdir(exist_ok=True)
    excel = load_workbook(fail_excel)

    try:
        sheet = excel["Register"]
        # A = nama PDF, B = IC, C = status
        baris_excel = [
            row for row in sheet.iter_rows(min_row=2, max_col=3)
            if row[0].value is not None or row[1].value is not None
        ]

        # Nama berganda boleh menyebabkan dua IC menulis ke PDF yang sama.
        bilangan_nama = Counter(
            str(row[0].value or "").strip().casefold() for row in baris_excel
        )

        berjaya = 0

        for sel_nama, sel_ic, sel_status in baris_excel:
            nama_pdf = str(sel_nama.value or "").strip()
            ic = sel_ic.value

            if not nama_pdf:
                status = "Nama PDF kosong"
            elif Path(nama_pdf).name != nama_pdf or not nama_pdf.lower().endswith(".pdf"):
                status = "Nama PDF tidak sah"
            elif bilangan_nama[nama_pdf.casefold()] > 1:
                status = "Nama PDF berganda"
            elif not isinstance(ic, str) or not (
                len(ic) == 12 and ic.isascii() and ic.isdigit()
            ):
                status = "Semak IC: perlu 12 digit dalam format Text"
            elif not (folder_input / nama_pdf).is_file():
                status = "PDF tidak dijumpai"
            else:
                try:
                    kunci_pdf(folder_input / nama_pdf, folder_output / nama_pdf, ic)
                    status = "Protected"
                    berjaya += 1
                except Exception as error:
                    status = f"Gagal: {type(error).__name__}"
                    print(f"  Sebab: {error}")

            sel_status.value = status
            print(f"Baris {sel_nama.row} | {nama_pdf} | {status}")

        excel.save(fail_excel)
        print(f"\nSiap. {berjaya}/{len(baris_excel)} PDF Protected successfully.")

    finally:
        excel.close()


if __name__ == "__main__":
    main()