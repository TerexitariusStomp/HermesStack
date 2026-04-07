Param(
  [Parameter(ValueFromRemainingArguments = $true)]
  [string[]]$HermesArgs
)

$composeFile = Join-Path $PSScriptRoot "..\\docker-compose.yml"
if (-not (Test-Path $composeFile)) {
  Write-Error "Compose file not found at $composeFile"
  exit 1
}

if (-not $HermesArgs -or $HermesArgs.Count -eq 0) {
  $HermesArgs = @("chat")
} elseif ($HermesArgs[0].StartsWith("-")) {
  $HermesArgs = @("chat") + $HermesArgs
}

docker compose -f $composeFile exec hermes-overseer hermes @HermesArgs
