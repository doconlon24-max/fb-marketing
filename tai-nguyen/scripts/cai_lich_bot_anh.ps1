# Đặt lịch Windows chạy tele_anh_bot.py mỗi 1 phút (ẩn cửa sổ).
$py = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = Join-Path (Split-Path (Get-Command python.exe).Source) "pythonw.exe" }
$script = Join-Path $PSScriptRoot "tele_anh_bot.py"
$kho = Split-Path (Split-Path $PSScriptRoot)
$act = New-ScheduledTaskAction -Execute $py -Argument "`"$script`" " -WorkingDirectory $kho
$trg = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 1)
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 15)
Register-ScheduledTask -TaskName "MERAH bot anh page" -Action $act -Trigger $trg -Settings $set -Description "Bot Telegram nhận ảnh đăng page 1 phút/lần (không tốn hạn mức Claude)" -Force | Out-Null
Get-ScheduledTask -TaskName "MERAH bot anh page" | Select-Object TaskName, State
