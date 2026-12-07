& {
    $ErrorActionPreference = 'Stop'
    try {
        $exe = Get-Item -LiteralPath '.\PDFProtect.exe'
        if (!(Test-Path '.\_internal' -PathType Container)) {
            Write-Output 'RESULT: _internal missing. Check the extracted folder or build version.'
            return
        }
        $app = Start-Process -FilePath $exe.FullName -WorkingDirectory $exe.DirectoryName -PassThru
        $until = (Get-Date).AddSeconds(30)
        do {
            Start-Sleep -Milliseconds 500
            $app.Refresh()
            if ($app.HasExited) {
                Write-Output "RESULT: exited with code $($app.ExitCode)"
                return
            }
            if ($app.MainWindowHandle -ne 0) {
                Write-Output "RESULT: window '$($app.MainWindowTitle)' | responding: $($app.Responding)"
                return
            }
        } while ((Get-Date) -lt $until)
        Write-Output "RESULT: process $($app.Id) still running without a main window after 30 seconds"
    } catch {
        Write-Output "RESULT: $($_.Exception.Message)"
    }
}
