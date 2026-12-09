# ManuWright + RefWright: everything a paper needs, in one run (Windows 10/11).
# Open PowerShell normally (Start menu > "PowerShell", NOT as administrator) and paste:
#   [Net.ServicePointManager]::SecurityProtocol='Tls12'; iex ([Text.Encoding]::UTF8.GetString((iwr https://raw.githubusercontent.com/grotyx/Academic_writing_c_claudecode/v1.11.18/install/install.ps1 -UseBasicParsing).RawContentStream.ToArray()))
# (The bytes are decoded as UTF-8 explicitly: Windows PowerShell 5.1 may otherwise misread the Korean text.)
# Safe to run again: every step checks first and skips what is already there.
# Installs into your user account: Git, uv, Node.js, the AI tools you subscribe to (Claude Code, Codex,
# Antigravity), ManuWright, VS Code + their extensions
# Obsidian + RefWright, and connects them. No administrator rights are needed.
$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'   # Invoke-WebRequest is many times slower with the progress bar
[Console]::OutputEncoding = [Text.Encoding]::UTF8
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$MwVersion = if ($env:MW_VERSION) { $env:MW_VERSION } else { '1.11.18' }
$Vault = if ($env:MW_VAULT) { $env:MW_VAULT } else { Join-Path $env:USERPROFILE 'RefWright-Library' }
$Paper = if ($env:MW_PAPER) { $env:MW_PAPER } else { Join-Path $env:USERPROFILE 'Papers\first-paper' }
$env:UV_NATIVE_TLS = '1'; $env:UV_SYSTEM_CERTS = '1'; $env:NODE_USE_SYSTEM_CA = '1'   # hospital networks that inspect HTTPS use their own certificate
$NodeDir = Join-Path $env:LOCALAPPDATA 'manuwright\node'
$Tmp = Join-Path ([IO.Path]::GetTempPath()) ("mw-" + [Guid]::NewGuid())
New-Item -ItemType Directory -Force $Tmp | Out-Null

function Say($t) { Write-Host ""; Write-Host $t -ForegroundColor Cyan }
function Ok($t) { Write-Host "  OK  $t" -ForegroundColor Green }
function Fail($t) {
  Write-Host ""; Write-Host "  X  $t" -ForegroundColor Red
  Write-Host "  이 창을 그대로 강사(또는 담당자)에게 보여 주세요. 문제를 고친 뒤 같은 명령을 다시 붙여 넣으면 이어서 설치합니다."
  Remove-Item -Recurse -Force $Tmp -ErrorAction SilentlyContinue
  throw "install stopped"
}
function Have($c) { [bool](Get-Command $c -CommandType Application -ErrorAction SilentlyContinue) }
function RefreshPath {
  $env:Path = [Environment]::GetEnvironmentVariable('Path', 'User') + ';' + [Environment]::GetEnvironmentVariable('Path', 'Machine') + ";$env:USERPROFILE\.local\bin"
}
function AddUserPath($dir) {
  $user = [Environment]::GetEnvironmentVariable('Path', 'User')
  if (-not (($user -split ';') -contains $dir)) { [Environment]::SetEnvironmentVariable('Path', "$dir;$user", 'User') }
  RefreshPath
}
function WingetInstall($id) {  # $true only when winget installed it; many managed PCs have no winget or block it
  if (-not (Have winget)) { return $false }
  winget install --id $id -e --silent --source winget --scope user --accept-source-agreements --accept-package-agreements 2>&1 | Out-Null
  $ok = ($LASTEXITCODE -eq 0)
  RefreshPath
  return $ok
}
function Download($url, $out) {
  try { Invoke-WebRequest $url -OutFile $out -UseBasicParsing -ErrorAction Stop } catch { Fail "받지 못했습니다: $url ($($_.Exception.Message))" }
}
function LatestTag($repo) {  # the tag GitHub's /releases/latest redirects to (api.github.com allows 60 calls an hour per network)
  $r = Invoke-WebRequest "https://github.com/$repo/releases/latest" -UseBasicParsing
  $u = if ($r.BaseResponse.ResponseUri) { $r.BaseResponse.ResponseUri } else { $r.BaseResponse.RequestMessage.RequestUri }
  return ($u.AbsoluteUri -split '/')[-1]
}
function RunInstaller($url) {  # their own PowerShell: an installer that sets $ErrorActionPreference or calls exit cannot stop this one
  $script:InstallerLog = & powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol='Tls12'; irm $url | iex" 2>&1
  RefreshPath
}
function FirstPath($paths) { foreach ($p in $paths) { if (Test-Path $p) { return $p } }; return $null }
function PickAI($a) {  # "1 3", "1,3", fullwidth digits; empty = 1; anything else = $null (ask again)
  if (-not "$a".Trim()) { return '1' }   # Enter
  $t = @((($a -replace '１', '1' -replace '２', '2' -replace '３', '3' -replace ',', ' ').Trim() -split '\s+') | Where-Object { $_ })
  if (-not $t) { return $null }
  if (@($t | Where-Object { $_ -notin '1', '2', '3' }).Count) { return $null }
  return ($t -join ' ')
}
function VerGe($a, $b) { try { [version]$a -ge [version]$b } catch { $false } }   # version $a >= $b
function NodeOk { if (-not (Have node)) { return $false }; VerGe ((node --version) -replace '^v', '') '18.0' }   # RefWright's bridge and Codex need Node.js 18+

function Main {
  $admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  if ($admin) { Fail "관리자 권한 PowerShell 에서는 실행하지 마세요. 시작 메뉴에서 PowerShell 을 그냥(일반 권한으로) 열고 다시 붙여 넣으세요." }
  Set-Location $env:USERPROFILE
  RefreshPath
  Say "ManuWright + RefWright 설치 (Windows). 10-15분쯤 걸립니다. 중간에 질문이 두 번 나옵니다."
  Write-Host "  관리자 권한은 필요 없습니다."
  $Email = Read-Host "  문헌 검색(PubMed, Unpaywall)에 쓸 이메일 주소 (Enter = 나중에)"
  Write-Host "  어떤 AI 를 구독하고 있나요? 구독한 것만 설치합니다."
  Write-Host "    1) Claude (Pro, Max, Team)           -> Claude Code"
  Write-Host "    2) ChatGPT (Plus, Pro, Business)     -> Codex"
  Write-Host "    3) Google Gemini (Google AI Pro 등)  -> Antigravity"
  $AI = $null
  for ($i = 0; $i -lt 3 -and -not $AI; $i++) {
    $AI = PickAI (Read-Host "  번호를 모두 띄어 쓰세요 (예: 1 2, Enter = 1)")
    if (-not $AI) { Write-Host "  1, 2, 3 중에서 골라 번호만 쓰세요." } }
  if (-not $AI) { Fail "구독한 AI 를 고르지 못했습니다." }
  $Only = (@(@{ '1' = 'claude'; '2' = 'codex'; '3' = 'agy' }.GetEnumerator() | Where-Object { $AI -match $_.Key } | Sort-Object Key | ForEach-Object { $_.Value })) -join ','

  Say "[1/9] Git (Claude Code 가 사용)"
  if ($AI -notmatch '1') { Ok "필요 없음 (Claude Code 를 고르지 않음)" } elseif (Have git) { Ok "이미 있음" } else {
    if (-not (WingetInstall 'Git.Git')) {
      # Git for Windows tags look like v2.47.1.windows.1 (installer Git-2.47.1-64-bit.exe) or .windows.2 (Git-2.47.1.2-64-bit.exe)
      $tag = LatestTag 'git-for-windows/git'
      $ver = ($tag.TrimStart('v') -replace '\.windows\.1$', '') -replace '\.windows\.(\d+)$', '.$1'
      Download "https://github.com/git-for-windows/git/releases/download/$tag/Git-$ver-64-bit.exe" "$Tmp\git.exe"
      Start-Process "$Tmp\git.exe" -ArgumentList '/VERYSILENT', '/NORESTART', '/CURRENTUSER' -Wait
      AddUserPath "$env:LOCALAPPDATA\Programs\Git\cmd" }
    if (-not (Have git)) { Fail "Git 을 설치하지 못했습니다. https://git-scm.com/download/win 에서 설치한 뒤 다시 실행하세요." }; Ok "설치함" }

  Say "[2/9] uv (Python 도구 설치기)"
  if (Have uv) { Ok "이미 있음" } else {
    RunInstaller 'https://astral.sh/uv/install.ps1'
    if (-not (Have uv)) { $script:InstallerLog | Write-Host; Fail "uv 를 설치하지 못했습니다 (인터넷 연결 확인)." }; Ok "설치함" }

  Say "[3/9] Node.js (문헌 라이브러리 연결에 필요)"
  if (NodeOk) { Ok "이미 있음 ($(node --version))" } else {
    if (Have node) { Write-Host "  $(node --version) 은(는) 오래되어 새 버전을 따로 설치합니다 (기존 것은 그대로 둡니다)." }
    $base = 'https://nodejs.org/dist/latest-v22.x'
    Download "$base/SHASUMS256.txt" "$Tmp\sums.txt"
    $line = Get-Content "$Tmp\sums.txt" | Where-Object { $_ -match 'win-x64\.zip$' } | Select-Object -First 1
    if (-not $line) { Fail "Node.js 목록을 받지 못했습니다." }
    $sum, $file = $line.Trim() -split '\s+'
    Download "$base/$file" "$Tmp\node.zip"
    if ((Get-FileHash "$Tmp\node.zip" -Algorithm SHA256).Hash -ne $sum.ToUpper()) { Fail "Node.js 파일 검증(SHA-256)에 실패했습니다." }
    try {
      Expand-Archive "$Tmp\node.zip" "$Tmp\node" -Force -ErrorAction Stop
      New-Item -ItemType Directory -Force (Split-Path $NodeDir) | Out-Null
      Remove-Item -Recurse -Force $NodeDir -ErrorAction SilentlyContinue
      Move-Item (Get-ChildItem "$Tmp\node" | Select-Object -First 1).FullName $NodeDir -ErrorAction Stop
    } catch { Fail "Node.js 를 풀지 못했습니다: $($_.Exception.Message)" }
    & "$NodeDir\node.exe" --version 2>&1 | Out-Null
    if ($LASTEXITCODE) { Fail "Node.js 가 실행되지 않습니다 (백신 프로그램이 막았을 수 있음)." }
    AddUserPath $NodeDir
    Ok "설치함 ($(& "$NodeDir\node.exe" --version))" }

  Say "[4/9] AI 도구 (구독한 것)"
  if ($AI -match '1') {
    if (Have claude) { Ok "Claude Code 이미 있음" } else {
      RunInstaller 'https://claude.ai/install.ps1'
      AddUserPath "$env:USERPROFILE\.local\bin"
      if (-not (Have claude)) { $script:InstallerLog | Write-Host; Fail "Claude Code 를 설치하지 못했습니다." }; Ok "Claude Code 설치함" }
  }
  if ($AI -match '2') {
    if (Have codex) { Ok "Codex 이미 있음" } else {
      & npm.cmd install -g @openai/codex 2>&1 | Out-Null   # npm.cmd, not npm.ps1: no execution-policy change needed
      if (Test-Path "$env:APPDATA\npm\codex.cmd") { AddUserPath "$env:APPDATA\npm" }   # an IT-installed Node puts it here
      RefreshPath
      if (-not (Have codex)) { Fail "Codex 를 설치하지 못했습니다." }; Ok "Codex 설치함" }
  }
  if ($AI -match '3') {
    if (Have agy) { Ok "Antigravity 이미 있음" } else {
      RunInstaller 'https://antigravity.google/cli/install.ps1'
      AddUserPath "$env:LOCALAPPDATA\agy\bin"   # where its installer puts agy.exe
      if (-not (Have agy)) { $script:InstallerLog | Write-Host; Fail "Antigravity 를 설치하지 못했습니다." }; Ok "Antigravity 설치함" }
  }

  Say "[5/9] ManuWright $MwVersion"
  $have = if (Have manuwright) { ((manuwright --version) -split ' ')[1] } else { '' }
  if ($have -and (VerGe $have $MwVersion)) { Ok "이미 있음 ($have)" } else {   # a newer one stays
    $source = if ($env:MW_SOURCE) { $env:MW_SOURCE } else { "manuwright==$MwVersion" }
    uv tool install --force --refresh $source 2>&1 | Out-Null
    if ($LASTEXITCODE -and (Have git)) { uv tool install --force "git+https://github.com/grotyx/Academic_writing_c_claudecode@v$MwVersion" 2>&1 | Out-Null }
    RefreshPath
    $have = if (Have manuwright) { ((manuwright --version) -split ' ')[1] } else { '' }
    if (-not $env:MW_SOURCE -and $have -ne $MwVersion) { Fail "ManuWright $MwVersion 를 설치하지 못했습니다 (지금: $have)." }; Ok "설치함" }
  AddUserPath "$env:USERPROFILE\.local\bin"   # manuwright (and uv's tools) for new windows, whichever AI was chosen

  Say "[6/9] VS Code (+ AI 확장)"
  $codePaths = @("$env:LOCALAPPDATA\Programs\Microsoft VS Code\bin\code.cmd", "$env:ProgramFiles\Microsoft VS Code\bin\code.cmd")
  $code = FirstPath $codePaths
  if ($code) { Ok "VS Code 이미 있음" } else {
    if (-not (WingetInstall 'Microsoft.VisualStudioCode')) {
      Download 'https://update.code.visualstudio.com/latest/win32-x64-user/stable' "$Tmp\vscode.exe"
      Start-Process "$Tmp\vscode.exe" -ArgumentList '/VERYSILENT', '/NORESTART', '/MERGETASKS=!runcode' -Wait }
    $code = FirstPath $codePaths
    if (-not $code) { Fail "VS Code 를 설치하지 못했습니다." }; Ok "VS Code 설치함" }
  if ($Only -match 'claude') {
    & $code --install-extension anthropic.claude-code --force 2>&1 | Out-Null
    if ($LASTEXITCODE) { Fail "VS Code 에 Claude Code 확장을 넣지 못했습니다." }; Ok "Claude Code 확장" }
  if ($Only -match 'codex') {
    & $code --install-extension openai.chatgpt --force 2>&1 | Out-Null
    if ($LASTEXITCODE) { Fail "VS Code 에 Codex 확장을 넣지 못했습니다." }; Ok "Codex 확장" }

  Say "[7/9] Obsidian (문헌 라이브러리 앱)"
  $obsPaths = @("$env:LOCALAPPDATA\Programs\Obsidian\Obsidian.exe", "$env:ProgramFiles\Obsidian\Obsidian.exe")
  $obsidian = FirstPath $obsPaths
  if ($obsidian) { Ok "이미 있음" } else {
    if (-not (WingetInstall 'Obsidian.Obsidian')) {
      $tag = LatestTag 'obsidianmd/obsidian-releases'
      Download "https://github.com/obsidianmd/obsidian-releases/releases/download/$tag/Obsidian-$($tag.TrimStart('v')).exe" "$Tmp\obsidian.exe"
      Start-Process "$Tmp\obsidian.exe" -ArgumentList '/S' -Wait }
    $obsidian = FirstPath $obsPaths
    if (-not $obsidian) { Fail "Obsidian 을 설치하지 못했습니다." }; Ok "설치함" }

  Say "[8/9] 문헌 라이브러리 (RefWright) 와 에이전트 연결"
  if (Get-Process Obsidian -ErrorAction SilentlyContinue) {
    if ((Read-Host "  Obsidian 이 열려 있습니다. 닫고 계속할까요? [Y/n]") -match '^[nN]') { Fail "Obsidian 을 닫은 뒤 다시 실행하세요." }
    Get-Process Obsidian -ErrorAction SilentlyContinue | ForEach-Object { $_.CloseMainWindow() | Out-Null }   # a normal close: Obsidian saves first
    for ($i = 0; $i -lt 15 -and (Get-Process Obsidian -ErrorAction SilentlyContinue); $i++) { Start-Sleep 1 }
    if (Get-Process Obsidian -ErrorAction SilentlyContinue) { Fail "Obsidian 이 닫히지 않았습니다. Obsidian 을 직접 닫은 뒤 다시 실행하세요." } }
  $mwArgs = @('obsidian', 'install', '--new-vault', $Vault, '--enable-mcp', '--yes')
  if ($Email) { $mwArgs += @('--email', $Email) }
  $log = $null | manuwright @mwArgs 2>&1
  if ($LASTEXITCODE) { $log | Write-Host; Fail "RefWright 를 설치하지 못했습니다." }
  $lib = ($log | Where-Object { "$_" -like 'Library vault: *' } | Select-Object -First 1)
  $lib = if ($lib) { "$lib".Substring(15) } else { $Vault }   # an existing library is reused
  Ok "라이브러리 $lib"
  $null | manuwright agents update --only $Only 2>&1 | Out-Null   # update also refreshes an older plugin; stdin from $null: nothing waits for an answer
  if ($LASTEXITCODE) { Fail "에이전트에 ManuWright 를 넣지 못했습니다." }; Ok "ManuWright 플러그인"
  $log = $null | manuwright obsidian connect --vault $lib --only $Only --yes 2>&1
  if ($LASTEXITCODE) { $log | Write-Host; Fail "문헌 라이브러리를 연결하지 못했습니다." }; Ok "문헌 라이브러리"

  $null | manuwright config set auto-update on 2>&1 | Out-Null

  Say "[9/9] 첫 논문 폴더와 점검"
  if (Test-Path "$Paper\project.json") { Ok "$Paper 이미 있음" } else {
    New-Item -ItemType Directory -Force (Split-Path $Paper) | Out-Null
    $null | manuwright init $Paper 2>&1 | Out-Null
    if ($LASTEXITCODE) { Fail "첫 논문 폴더를 만들지 못했습니다." }; Ok "$Paper 만듦" }
  $null | manuwright check --setup --only $Only
  if ($LASTEXITCODE) { Fail "위 점검에서 X 가 나온 항목이 있습니다." }

  # Obsidian first, alone: its trust question must be answered before VS Code starts the library connection
  Say 'Obsidian 이 열립니다. "작성자를 신뢰하고 플러그인 사용하기"(Trust author and enable plugins) 를 누르세요.'
  $bridge = Join-Path $lib '.obsidian\plugins\academic-paper-citation-manager\mcp-bridge.cjs'
  if (-not (Get-Process Obsidian -ErrorAction SilentlyContinue)) { Remove-Item $bridge -ErrorAction SilentlyContinue }   # wait for this start's
  Start-Process $obsidian
  for ($i = 0; $i -lt 90 -and -not (Test-Path $bridge); $i++) { Start-Sleep 2 }
  if (Test-Path $bridge) { Ok "라이브러리 연결 준비됨" } else { Write-Host "  (아직 누르지 않았다면 지금 누르세요. Obsidian 은 작업하는 동안 켜 두세요.)" }
  $codeWasOpen = [bool](Get-Process Code -ErrorAction SilentlyContinue)   # an open VS Code keeps its old PATH
  Start-Process (Join-Path (Split-Path (Split-Path $code)) 'Code.exe') -ArgumentList "`"$Paper`""
  Say "설치가 끝났습니다. 남은 일:"
  Write-Host '  1. VS Code 가 첫 논문 폴더(Papers\first-paper)로 열립니다. "Yes, I trust the authors" 를 누르세요.'
  Write-Host '  2. 로그인:'
  if ($Only -match 'claude') { Write-Host '     - Claude Code: 오른쪽 위(또는 왼쪽)의 Claude 아이콘을 눌러 로그인' }
  if ($Only -match 'codex') { Write-Host '     - Codex: 왼쪽의 Codex(ChatGPT) 아이콘을 눌러 ChatGPT 계정으로 로그인' }
  if ($Only -match 'agy') { Write-Host '     - Antigravity: VS Code 메뉴 Terminal > New Terminal 에서 agy 를 입력하고 Google 계정으로 로그인'
    if ($codeWasOpen) { Write-Host '       (VS Code 가 이미 열려 있었다면 모두 닫았다가 다시 열어야 agy 를 찾습니다.)' } }
  Write-Host '  3. 라이브러리 검색·요약을 쓰려면 Obsidian 설정 > RefWright > API key 에 OpenRouter 키를 넣으세요 (없으면 문헌 추가·인용만 되고 검색 색인은 만들어지지 않습니다)'
  Write-Host '  4. AI 에게 말을 걸어 보세요: "내 라이브러리에서 문헌 하나 찾아줘"'
  Write-Host '  Obsidian 은 작업하는 동안 켜 두세요. 그래야 AI 가 라이브러리를 씁니다.'
  Remove-Item -Recurse -Force $Tmp -ErrorAction SilentlyContinue
}

Main
