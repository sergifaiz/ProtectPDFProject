# PDF Protect for Windows

Download the PDFProtect-Windows artifact from a successful **Build Windows app** run under **Actions**. Extract the whole ZIP into a new folder. Keep _internal alongside PDFProtect.exe. Launch PDFProtect.exe and click Create test batch. Choose where to save the three generated sample PDFs and register. Click Protect PDFs and then Open Protected folder. Sample001.pdf opens with the fictional password 009900000001. Sample002 and Sample003 use the same pattern ending in 2 and 3.

## From VS Code

After pulling, open the project in your existing workspace. In the PowerShell terminal run:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\app.py
```

For local Windows packaging double-click Build-Windows.cmd. Zip and distribute the entire dist/PDFProtect folder, including _internal. Building requires Python. Recipients running the packaged app do not need Python.

## Your batch

Select a folder containing Input/ and Register.xlsx. Close the workbook before running. Use sheet Register and columns namadocument.pdf, ic, status. Format the IC column as Text before entering 12 digits. The app checks filenames and passwords before enabling processing. Issues appear in the window. Successful copies go in Protected/ and statuses go into Excel. Each run replaces the matching output for successful rows. A failed row may still have an older copy from a previous run. Use the current register status to identify successful copies. Keep the register with the batch owner.
