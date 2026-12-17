# Roda na conta do usuario comum. Pergunta ao servidor se precisa travar a tela.
$API = "http://127.0.0.1:8765"

while ($true) {
    try {
        $resp = Invoke-RestMethod -Uri "$API/lock/status" -TimeoutSec 5
        if ($resp.pendente) {
            rundll32.exe user32.dll,LockWorkStation
            Invoke-RestMethod -Method Post -Uri "$API/lock/ack" -TimeoutSec 5 | Out-Null
        }
    } catch {
        # servidor fora do ar: so espera e tenta de novo
    }
    Start-Sleep -Seconds 3
}