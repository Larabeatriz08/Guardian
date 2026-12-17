# Inicia o servidor Guardian (usado pela Tarefa Agendada do Windows)
Set-Location $PSScriptRoot

# le as configuracoes secretas de config.local.txt (nunca vai para o GitHub)
$cfg = Join-Path $PSScriptRoot "config.local.txt"
if (Test-Path $cfg) {
    Get-Content $cfg | ForEach-Object {
        if ($_ -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+?)\s*$') {
            Set-Item -Path ("Env:" + $Matches[1]) -Value $Matches[2]
        }
    }
}

New-Item -ItemType Directory -Force logs | Out-Null
& "$PSScriptRoot\.venv\Scripts\python.exe" -m uvicorn backend.main:app --host 127.0.0.1 --port 8765 2>&1 |
    Out-File -FilePath "logs\servidor.log" -Append -Encoding utf8