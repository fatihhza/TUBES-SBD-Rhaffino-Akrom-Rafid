$MysqlBin = "C:\laragon\bin\mysql\mysql-8.0.30-winx64\bin"
$DefaultsFile = "C:\hotel\backup\mysql-backup.cnf"
$BackupDir = "D:\backup\mysql"; $OffsiteDir = "E:\offsite\mysql"; $KeepDays = 28
New-Item -ItemType Directory -Force "$BackupDir\full", "$OffsiteDir\full" | Out-Null
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"; $file = "$BackupDir\full\hotel_full_$stamp.sql"
$sw = [Diagnostics.Stopwatch]::StartNew()
& "$MysqlBin\mysqldump.exe" --defaults-extra-file=$DefaultsFile --single-transaction --routines --triggers --events --source-data=2 --databases hotel --result-file=$file
$sw.Stop()
Add-Content "$BackupDir\backup.log" ("{0} FULL {1} {2:N1} MB {3:N0}s" -f (Get-Date), $file, ((Get-Item $file).Length/1MB), $sw.Elapsed.TotalSeconds)
Copy-Item $file "$OffsiteDir\full\"
Get-ChildItem "$BackupDir\full", "$OffsiteDir\full" | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-$KeepDays) } | Remove-Item -Force
