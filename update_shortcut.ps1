$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut("$env:USERPROFILE\Desktop\PeonPing Selector.lnk")
$sc.TargetPath = "F:\00_DEV\00_PROJECT\15_peonping_selector\dist\PeonPing_Selector.exe"
$sc.WorkingDirectory = "F:\00_DEV\00_PROJECT\15_peonping_selector\dist"
$sc.Description = "PeonPing Voice Pack Selector"
$sc.WindowStyle = 1
$sc.Save()
Write-Host "바탕화면 단축아이콘 업데이트 완료"
