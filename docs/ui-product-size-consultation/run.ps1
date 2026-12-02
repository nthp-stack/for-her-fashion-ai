param([ValidateSet('dev','build','preview','check')][string]$Mode = 'dev')
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
  $taskVitePackage = & node (Join-Path $PSScriptRoot 'runtime.mjs') --package-root vite
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  if ($Mode -eq 'check' -or $Mode -eq 'build') {
    $taskTypescriptPackage = & node (Join-Path $PSScriptRoot 'runtime.mjs') --package-root typescript
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & node (Join-Path $taskTypescriptPackage 'bin\tsc') -p tsconfig.json
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  }
  if ($Mode -ne 'check') {
    $taskViteArgs = @('--config', (Join-Path $PSScriptRoot 'vite.config.mjs'))
    if ($Mode -eq 'build') { $taskViteArgs = @('build') + $taskViteArgs }
    if ($Mode -eq 'preview') { $taskViteArgs = @('preview') + $taskViteArgs }
    & node (Join-Path $taskVitePackage 'bin\vite.js') @taskViteArgs
    exit $LASTEXITCODE
  }
} finally { Pop-Location }
