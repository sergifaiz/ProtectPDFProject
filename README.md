# PDF Protect for Windows

Download the PDFProtect-Windows artifact from a successful **Build Windows app** run under **Actions**. Extract the whole ZIP into a new folder. Keep _internal alongside PDFProtect.exe. Launch PDFProtect.exe and click Choose folder. Select your folder containing Register.xlsx and Input, then click Protect PDFs and Open Protected folder.

## From VS Code

After pulling, open the project in your existing workspace. In the PowerShell terminal run:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\app.py
```

For local Windows packaging double-click Build-Windows.cmd. Zip and distribute the entire dist/PDFProtect folder, including _internal. Building requires Python. Recipients running the packaged app do not need Python.

## Your batch

Select a folder containing Input/ and Register.xlsx. Close the workbook before running. Use sheet Register and columns namadocument.pdf, ic, status. Enter the password in the IC column. Text and numbers are accepted. Use Excel Text format before entering values with leading zeros. The app checks filenames and passwords before enabling processing. Issues appear in the window. Successful copies go in Protected/ and statuses go into Excel. Each run replaces the matching output for successful rows. A failed row may still have an older copy from a previous run. Use the current register status to identify successful copies. Keep the register with the batch owner.
