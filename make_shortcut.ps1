$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut("$env:USERPROFILE\Desktop\PeonPing Selector.lnk")
$sc.TargetPath = "F:\00_DEV\00_PROJECT\15_peonping_selector\run.bat"
$sc.WorkingDirectory = "F:\00_DEV\00_PROJECT\15_peonping_selector"
$sc.Description = "PeonPing Voice Pack Selector"
$sc.WindowStyle = 7
$sc.Save()
Write-Host "단축아이콘이 바탕화면에 생성되었습니다."
