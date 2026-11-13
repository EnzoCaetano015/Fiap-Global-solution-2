param(
    [string]$ProjectRoot = (Split-Path -Parent $PSScriptRoot),
    [string]$ArcPath = ''
)
$ErrorActionPreference = 'Stop'
if (-not $ArcPath) {
    $command = Get-Command arc -ErrorAction SilentlyContinue
    if ($command) { $ArcPath = $command.Source }
    else { $ArcPath = Join-Path $env:LOCALAPPDATA 'Programs\Archbase\arc.exe' }
}
if (-not (Test-Path -LiteralPath $ArcPath -PathType Leaf)) { throw 'ArchBase CLI not found. Supply -ArcPath.' }
$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path

foreach ($application in @('backend', 'frontend')) {
    $applicationRoot = Join-Path $ProjectRoot "src\$application"
    $diagnostic = @(& $ArcPath doctor --project-root $applicationRoot --plain)
    if ($LASTEXITCODE -ne 0 -or ($diagnostic -match '^\[error\]|^\[not-run\]') -or -not ($diagnostic -match 'doctor.+complete')) {
        throw ($diagnostic -join "`n")
    }
    Write-Output "PASS doctor: $application"
}

$cases = @(
    @('backend', 'app/modules/catalog/router.py', 'local/backend-module@1'),
    @('backend', 'app/modules/catalog/service.py', 'local/backend-module@1'),
    @('backend', 'app/modules/catalog/repository.py', 'local/backend-module@1'),
    @('backend', 'app/modules/catalog/schemas.py', 'local/backend-module@1'),
    @('backend', 'app/modules/recommendations/service.py', 'local/backend-module@1'),
    @('backend', 'app/modules/system/router.py', 'local/backend-module@1'),
    @('frontend', 'src/api/routes.ts', 'local/api-infrastructure@1'),
    @('frontend', 'src/api/http.ts', 'local/api-infrastructure@1'),
    @('frontend', 'src/api/queryClient.ts', 'local/api-infrastructure@1'),
    @('frontend', 'src/api/controllers/catalog.controller.ts', 'react-tailwind/api-controller@7251'),
    @('frontend', 'src/api/models/catalog.types.ts', 'react-tailwind/api-model@4380'),
    @('frontend', 'src/components/UnitCard/UnitCard.tsx', 'react-tailwind/component@5463'),
    @('frontend', 'src/components/ui/Button.tsx', 'react-tailwind/ui-primitive@7924'),
    @('frontend', 'src/lib/utils.ts', 'react/util@3469'),
    @('frontend', 'src/lib/hooks/useQueryResource.ts', 'react/hook@8534'),
    @('frontend', 'src/pages/Search/Search.hook.ts', 'react-tailwind/page@6592'),
    @('frontend', 'src/pages/Search/Search.tsx', 'react-tailwind/page@6592'),
    @('frontend', 'src/routes/index.tsx', 'react-tailwind/routes@2159')
    @('backend', 'app/modules/recommendations/router.py', 'local/backend-module@1'),
    @('backend', 'app/modules/recommendations/repository.py', 'local/backend-module@1'),
    @('backend', 'app/modules/recommendations/engine.py', 'local/backend-module@1'),
    @('frontend', 'src/pages/Orientation/Orientation.tsx', 'react-tailwind/page@6592'),
    @('frontend', 'src/pages/Orientation/Orientation.hook.ts', 'react-tailwind/page@6592'),
    @('frontend', 'src/api/controllers/recommendations.controller.ts', 'react-tailwind/api-controller@7251'),
    @('frontend', 'src/api/models/recommendations.types.ts', 'react-tailwind/api-model@4380'),
    @('frontend', 'src/components/ServiceRecommendation/ServiceRecommendation.tsx', 'react-tailwind/component@5463'),
    @('frontend', 'src/components/SpeechControls/SpeechControls.tsx', 'react-tailwind/component@5463'),
    @('frontend', 'src/components/QualityPanel/QualityPanel.tsx', 'react-tailwind/component@5463'),
    @('frontend', 'src/components/ui/Icon.tsx', 'react-tailwind/ui-primitive@7924'),
    @('frontend', 'src/lib/hooks/useSpeech.ts', 'react/hook@8534')
)
foreach ($case in $cases) {
    $applicationRoot = Join-Path $ProjectRoot "src\$($case[0])"
    $filePath = Join-Path $applicationRoot $case[1]
    if (-not (Test-Path -LiteralPath $filePath -PathType Leaf)) { throw "Missing target: $filePath" }
    $resolution = @(& $ArcPath resolve $filePath --project-root $applicationRoot --plain)
    if ($LASTEXITCODE -ne 0 -or -not ($resolution -contains "Pattern: $($case[2])")) {
        throw "Unexpected resolution for $filePath`n$($resolution -join "`n")"
    }
    Write-Output "PASS resolve: $($case[0])/$($case[1]) -> $($case[2])"
}

$inventory = Get-Content -Raw -LiteralPath (Join-Path $ProjectRoot 'docs/archbase-patterns.json') | ConvertFrom-Json
if (@($inventory.patterns | Where-Object kind -eq 'official-reference').Count -ne 13) { throw 'Expected thirteen official patterns' }
if (@($inventory.patterns | Where-Object kind -eq 'project-adaptation').Count -ne 2) { throw 'Expected two local bundles' }
$verifiedFiles = 0
foreach ($pattern in $inventory.patterns) {
    $bundleRoot = Split-Path -Parent (Join-Path $ProjectRoot $pattern.manifest)
    foreach ($file in $pattern.files.PSObject.Properties) {
        $filePath = [IO.Path]::GetFullPath((Join-Path $bundleRoot $file.Name))
        if (-not $filePath.StartsWith($ProjectRoot + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Inventory path escapes project' }
        if ((Get-FileHash -LiteralPath $filePath -Algorithm SHA256).Hash -ne $file.Value) { throw "Pattern changed: $filePath. Review the change and update the inventory." }
        $verifiedFiles++
    }
}
Write-Output "PASS inventory: 13 official patterns, 2 local bundles, $verifiedFiles files."
Write-Output "ArchBase configured: 2 diagnostics and $($cases.Count) resolution checks passed."
