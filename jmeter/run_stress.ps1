param(
    [string]$Stages = "load_30:30:180,stress_10:10:120,stress_25:25:120,stress_50:50:120,stress_100:100:120,stress_200:200:120",
    [string]$Out = "hasil",
    [string]$AppHost = "127.0.0.1",
    [int]$AppPort = 3000,
    [string]$DbUser = "root",
    [int]$Ramp = 10,
    [string]$SlowLog = ""
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$jmeter = if ($env:JMETER_EXE) { $env:JMETER_EXE } else { "jmeter" }
$mysql = if ($env:MYSQL_EXE) { $env:MYSQL_EXE } else { "mysql" }
$db = Join-Path $PSScriptRoot "..\db"

function Share([int]$n, [double]$p) {
    [int][Math]::Max(1, [Math]::Round($n * $p, [MidpointRounding]::AwayFromZero))
}

function RunSql([string]$file, [string[]]$extra, [string]$target) {
    $sql = Get-Content -Raw -Encoding UTF8 (Join-Path $db $file)
    $res = $sql | & $mysql -u $DbUser @extra 2>&1
    if ($target) { $res | Out-File -Encoding utf8 $target }
}

New-Item -ItemType Directory -Force -Path $Out | Out-Null

foreach ($s in $Stages.Split(",")) {
    $label, $n, $dur = $s.Split(":")
    $n = [int]$n
    $dir = Join-Path $Out $label
    if (Test-Path $dir) { Remove-Item -Recurse -Force $dir }
    New-Item -ItemType Directory -Force -Path $dir | Out-Null

    RunSql "reset_demo.sql" @() $null
    if ($SlowLog) {
        & $mysql -u $DbUser -e "SET GLOBAL slow_query_log=0"
        if (Test-Path $SlowLog) { Remove-Item -Force $SlowLog }
        & $mysql -u $DbUser -e "SET GLOBAL slow_query_log=1"
    }
    Write-Host "== $label : $n thread, $dur detik =="
    $pantau = Start-Process python -ArgumentList @("pantau.py", "--durasi", ([int]$dur + $Ramp + 10), "--out", (Join-Path $dir "mysql.json")) -PassThru -NoNewWindow

    $jargs = @(
        "-n", "-t", "rencana.jmx",
        "-l", (Join-Path $dir "hasil.jtl"),
        "-e", "-o", (Join-Path $dir "laporan"),
        "-Jhost=$AppHost", "-Jport=$AppPort", "-Jdatadir=data",
        "-Jramp=$Ramp", "-Jduration=$dur",
        "-Jthreads_login=$(Share $n 0.10)", "-Jthreads_cari=$(Share $n 0.55)",
        "-Jthreads_laporan=$(Share $n 0.15)", "-Jthreads_tulis=$(Share $n 0.20)"
    )
    & $jmeter @jargs
    if ($LASTEXITCODE -ne 0) { throw "JMeter gagal pada tahap $label" }

    $pantau | Wait-Process
    RunSql "cek_konsistensi.sql" @("-t") (Join-Path $dir "konsistensi.txt")
    if ($SlowLog -and (Test-Path $SlowLog)) {
        Copy-Item $SlowLog (Join-Path $dir "slow.log")
        python ringkas_slow.py (Join-Path $dir "slow.log") 5 | Out-File -Encoding utf8 (Join-Path $dir "slow_ringkas.txt")
    }
    Start-Sleep -Seconds 5
}

RunSql "reset_demo.sql" @() $null
python ringkas_jtl.py $Out --detail
Write-Host "SELESAI. Dashboard: $Out\<label>\laporan\index.html"
