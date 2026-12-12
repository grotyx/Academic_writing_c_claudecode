#!/bin/bash
# ManuWright + RefWright: everything a paper needs, in one run (macOS).
# Paste into Terminal (Applications > Utilities > Terminal):
#   curl -fsSL https://raw.githubusercontent.com/grotyx/Academic_writing_c_claudecode/v1.11.25/install/install.sh | bash
# Safe to run again: every step checks first and skips what is already there.
# Installs into your user account only (no administrator password): uv, Node.js, Claude Code,
# ManuWright, VS Code, Obsidian + RefWright, and the AI tools you subscribe to (Claude Code, Codex,
# Antigravity), and connects them.
set -u
MW_VERSION="${MW_VERSION:-1.11.25}"
APPS="${MW_APPS_DIR:-/Applications}"
VAULT="${MW_VAULT:-$HOME/RefWright-Library}"
PAPER="${MW_PAPER:-$HOME/Papers/first-paper}"
BIN="$HOME/.local/bin"
export PATH="$BIN:$PATH"
export UV_NATIVE_TLS=1 UV_SYSTEM_CERTS=1 NODE_USE_SYSTEM_CA=1   # hospital networks that inspect HTTPS use their own certificate
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

say()  { printf '\n\033[1m%s\033[0m\n' "$1"; }
ok()   { printf '  \033[32m✓\033[0m %s\n' "$1"; }
fail() { printf '\n  \033[31m✗ %s\033[0m\n' "$1"
         printf '  이 창을 그대로 강사(또는 담당자)에게 보여 주세요. 문제를 고친 뒤 같은 명령을 다시 붙여 넣으면 이어서 설치합니다.\n'
         exit 1; }
ask()  {  # the question goes to the terminal itself: stdout is captured by $(...), stdin is the curl pipe
  local a=""; { printf '  %s ' "$1" >/dev/tty && read -r a </dev/tty; } 2>/dev/null || a=""; printf '%s' "$a"; }
have() { command -v "$1" >/dev/null 2>&1; }
tell() { { printf '%s\n' "$1" >/dev/tty; } 2>/dev/null; }   # a line on the terminal itself (stdout may be captured)
pick() { local a t out=""; a="$(printf '%s' "$1" | sed 's/１/1/g; s/２/2/g; s/３/3/g; s/,/ /g')"; for t in $a; do case "$t" in 1|2|3) out="$out $t" ;; *) return 1 ;; esac; done; [ -n "$out" ] || { [ -z "${1// /}" ] && out=1 || return 1; }; printf '%s' "${out# }"; }   # "1 3", "1,3", "１ ３"; empty = 1; anything else fails
node_ok() { local v; v="$(node --version 2>/dev/null)"; v="${v#v}"; [ "${v%%.*}" -ge 18 ] 2>/dev/null; }   # RefWright's bridge and Codex need Node.js 18+
ver_ge()  { [ "$(printf '%s\n%s\n' "$1" "$2" | sort -t. -k1,1n -k2,2n -k3,3n | head -n1)" = "$2" ]; }   # version $1 >= $2
mw_version() { manuwright --version 2>/dev/null | awk '{print $2}'; }
app()  { [ -d "$APPS/$1.app" ] || [ -d "$HOME/Applications/$1.app" ]; }
app_path() { for d in "$APPS" "$HOME/Applications"; do [ -d "$d/$1.app" ] && { printf '%s' "$d/$1.app"; return; }; done; }
put_app() {  # copy an .app into /Applications, or ~/Applications when that is not writable
  local dest="$APPS"; [ -w "$dest" ] || { dest="$HOME/Applications"; mkdir -p "$dest"; }
  cp -R "$1" "$dest/" || fail "$(basename "$1") 을(를) $dest 에 복사하지 못했습니다."
}

# The whole run is one function: bash reads all of it before the first step, so nothing a step
# runs can swallow the rest of the script from the curl pipe.
main() {
  [ "$(uname -s)" = Darwin ] || fail "이 설치 파일은 macOS 용입니다. Windows 는 install.ps1 을 쓰세요."
  ARCH=x64; [ "$(sysctl -n hw.optional.arm64 2>/dev/null)" = 1 ] && ARCH=arm64   # uname -m says x86_64 under Rosetta

  say "ManuWright + RefWright 설치 (macOS). 10분쯤 걸립니다. 중간에 질문이 두 번 나옵니다."
  printf '  관리자 암호는 필요 없습니다.\n'
  cd "$HOME" || fail "홈 폴더로 이동하지 못했습니다."
  EMAIL="$(ask '문헌 검색(PubMed·Unpaywall)에 쓸 이메일 주소 (Enter = 나중에):')"
  tell "  어떤 AI 를 구독하고 있나요? 구독한 것만 설치합니다."
  tell "    1) Claude (Pro, Max, Team)           → Claude Code"
  tell "    2) ChatGPT (Plus, Pro, Business)     → Codex"
  tell "    3) Google Gemini (Google AI Pro 등)  → Antigravity"
  for _ in 1 2 3; do
    AI="$(pick "$(ask '번호를 모두 띄어 쓰세요 (예: 1 2, Enter = 1):')")" && break
    AI=""; tell "  1, 2, 3 중에서 골라 번호만 쓰세요."
  done
  [ -n "$AI" ] || fail "구독한 AI 를 고르지 못했습니다."
  ONLY=""; [[ "$AI" == *1* ]] && ONLY="$ONLY,claude"; [[ "$AI" == *2* ]] && ONLY="$ONLY,codex"; [[ "$AI" == *3* ]] && ONLY="$ONLY,agy"
  ONLY="${ONLY#,}"   # the agents the user chose: an older one already on the computer is left alone

  say "[1/9] uv (Python 도구 설치기)"
  if have uv; then ok "이미 있음"; else
    curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null || fail "uv 를 설치하지 못했습니다 (인터넷 연결 확인)."
    have uv || fail "uv 를 설치했지만 찾지 못했습니다."; ok "설치함"; fi

  say "[2/9] Node.js (문헌 라이브러리 연결에 필요)"
  if node_ok; then ok "이미 있음 ($(node --version))"; else
    have node && printf '  %s 은(는) 오래되어 새 버전을 따로 설치합니다 (기존 것은 그대로 둡니다).\n' "$(node --version)"
    BASE=https://nodejs.org/dist/latest-v22.x
    LINE="$(curl -fsSL "$BASE/SHASUMS256.txt" | grep "darwin-$ARCH.tar.gz$")" || fail "Node.js 목록을 받지 못했습니다."
    SUM="${LINE%% *}"; FILE="${LINE##* }"
    curl -fsSL "$BASE/$FILE" -o "$TMP/node.tgz" || fail "Node.js 를 받지 못했습니다."
    [ "$(shasum -a 256 "$TMP/node.tgz" | cut -d' ' -f1)" = "$SUM" ] || fail "Node.js 파일 검증(SHA-256)에 실패했습니다."
    rm -rf "$HOME/.manuwright/node"; mkdir -p "$HOME/.manuwright/node" "$BIN"
    tar -xzf "$TMP/node.tgz" -C "$HOME/.manuwright/node" --strip-components 1 || fail "Node.js 압축을 풀지 못했습니다."
    for t in node npm npx; do ln -sf "$HOME/.manuwright/node/bin/$t" "$BIN/$t"; done
    hash -r   # forget where an older node was found
    ok "설치함 ($(node --version))"; fi

  say "[3/9] AI 도구 (구독한 것)"
  if [[ "$AI" == *1* ]]; then
    if have claude; then ok "Claude Code 이미 있음"; else
      curl -fsSL https://claude.ai/install.sh | bash >/dev/null || fail "Claude Code 를 설치하지 못했습니다."
      have claude || fail "Claude Code 를 설치했지만 찾지 못했습니다."; ok "Claude Code 설치함"; fi
  fi
  if [[ "$AI" == *2* ]]; then
    if have codex; then ok "Codex 이미 있음"; else
      # into ~/.local (already on PATH): a Node.js the IT department installed may own its global folder
      npm install -g --prefix "$HOME/.local" @openai/codex >/dev/null 2>&1 || fail "Codex 를 설치하지 못했습니다."
      have codex || fail "Codex 를 설치했지만 찾지 못했습니다."; ok "Codex 설치함"; fi
  fi
  if [[ "$AI" == *3* ]]; then
    if have agy; then ok "Antigravity 이미 있음"; else
      curl -fsSL https://antigravity.google/cli/install.sh | bash >/dev/null 2>&1 || fail "Antigravity 를 설치하지 못했습니다."
      have agy || fail "Antigravity 를 설치했지만 찾지 못했습니다."; ok "Antigravity 설치함"; fi
  fi

  # uv's Python reads certificates from a file, not the Keychain: hand it the Keychain's, so a hospital
  # network that inspects HTTPS (its certificate is in the System keychain) still works for ManuWright
  security find-certificate -a -p /System/Library/Keychains/SystemRootCertificates.keychain \
    /Library/Keychains/System.keychain >"$TMP/ca.pem" 2>/dev/null && [ -s "$TMP/ca.pem" ] && export SSL_CERT_FILE="$TMP/ca.pem"
  # new Terminal windows find ~/.local/bin (manuwright, claude, node); run without it on PATH, or uv thinks it is set up
  PATH="/usr/bin:/bin" "$(command -v uv)" tool update-shell >/dev/null 2>&1

  say "[4/9] ManuWright $MW_VERSION"
  if have manuwright && ver_ge "$(mw_version)" "$MW_VERSION"; then ok "이미 있음 ($(mw_version))"; else   # a newer one stays
    uv tool install --force --refresh "${MW_SOURCE:-manuwright==$MW_VERSION}" >/dev/null 2>&1 \
      || uv tool install --force "git+https://github.com/grotyx/Academic_writing_c_claudecode@v$MW_VERSION" >/dev/null 2>&1 \
      || fail "ManuWright 를 설치하지 못했습니다."
    [ -n "${MW_SOURCE:-}" ] || [ "$(mw_version)" = "$MW_VERSION" ] \
      || fail "ManuWright $MW_VERSION 를 설치하지 못했습니다 (다른 버전이 남아 있음)."; ok "설치함"; fi

  say "[5/9] VS Code (+ AI 확장)"
  if app "Visual Studio Code"; then ok "VS Code 이미 있음"; else
    curl -fsSL "https://update.code.visualstudio.com/latest/darwin-universal/stable" -o "$TMP/vscode.zip" || fail "VS Code 를 받지 못했습니다."
    ditto -x -k "$TMP/vscode.zip" "$TMP/vscode" || fail "VS Code 압축을 풀지 못했습니다."
    put_app "$TMP/vscode/Visual Studio Code.app"; ok "VS Code 설치함"; fi
  CODE="$(app_path "Visual Studio Code")/Contents/Resources/app/bin/code"
  if [[ ",$ONLY," == *,claude,* ]]; then
    "$CODE" --install-extension anthropic.claude-code --force >/dev/null 2>&1 && ok "Claude Code 확장" || fail "VS Code 에 Claude Code 확장을 넣지 못했습니다."; fi
  if [[ ",$ONLY," == *,codex,* ]]; then
    "$CODE" --install-extension openai.chatgpt --force >/dev/null 2>&1 && ok "Codex 확장" || fail "VS Code 에 Codex 확장을 넣지 못했습니다."; fi

  say "[6/9] Obsidian (문헌 라이브러리 앱)"
  if app Obsidian; then ok "이미 있음"; else
    # the latest tag from GitHub's redirect, not api.github.com (60 calls an hour per network)
    TAG="$(curl -fsSLI -o /dev/null -w '%{url_effective}' https://github.com/obsidianmd/obsidian-releases/releases/latest)"
    TAG="${TAG##*/}"; [ "${TAG#v}" != "$TAG" ] || fail "Obsidian 최신 버전을 찾지 못했습니다."
    URL="https://github.com/obsidianmd/obsidian-releases/releases/download/$TAG/Obsidian-${TAG#v}.dmg"
    curl -fsSL "$URL" -o "$TMP/obsidian.dmg" || fail "Obsidian 을 받지 못했습니다."
    hdiutil attach -nobrowse -quiet -mountpoint "$TMP/obsidian" "$TMP/obsidian.dmg" || fail "Obsidian 디스크 이미지를 열지 못했습니다."
    put_app "$TMP/obsidian/Obsidian.app"; hdiutil detach -quiet "$TMP/obsidian"; ok "설치함"; fi

  say "[7/9] 문헌 라이브러리 (RefWright)"
  if pgrep -x Obsidian >/dev/null; then
    [[ "$(ask 'Obsidian 이 열려 있습니다. 닫고 계속할까요? [Y/n]:')" =~ ^[nN] ]] && fail "Obsidian 을 닫은 뒤 다시 실행하세요."
    osascript -e 'quit app "Obsidian"' >/dev/null 2>&1   # a normal quit: Obsidian saves first
    for _ in $(seq 1 15); do pgrep -x Obsidian >/dev/null || break; sleep 1; done
    pgrep -x Obsidian >/dev/null && fail "Obsidian 이 닫히지 않았습니다. Obsidian 을 직접 닫은 뒤 다시 실행하세요."; fi
  set -- --new-vault "$VAULT" --enable-mcp --yes
  [ -n "$EMAIL" ] && set -- "$@" --email "$EMAIL"
  manuwright obsidian install "$@" </dev/null >"$TMP/obsidian.log" 2>&1 || { cat "$TMP/obsidian.log"; fail "RefWright 를 설치하지 못했습니다."; }
  LIB="$(sed -n 's/^Library vault: //p' "$TMP/obsidian.log")"; LIB="${LIB:-$VAULT}"   # an existing library is reused
  ok "라이브러리 $LIB"

  say "[8/9] AI 도구에 ManuWright 와 라이브러리 연결"
  # update, not install: it also updates a plugin an older ManuWright left, and asks nothing
  manuwright agents update --only "$ONLY" </dev/null >/dev/null 2>&1 && ok "ManuWright 플러그인" || fail "에이전트에 ManuWright 를 넣지 못했습니다."
  manuwright obsidian connect --vault "$LIB" --only "$ONLY" --yes </dev/null >"$TMP/connect.log" 2>&1 && ok "문헌 라이브러리" \
    || { cat "$TMP/connect.log"; fail "문헌 라이브러리를 연결하지 못했습니다."; }

  manuwright config set auto-update on </dev/null >/dev/null 2>&1

  say "[9/9] 첫 논문 폴더와 점검"
  if [ -f "$PAPER/project.json" ]; then ok "$PAPER 이미 있음"; else
    mkdir -p "$(dirname "$PAPER")"
    manuwright init "$PAPER" </dev/null >/dev/null 2>&1 && ok "$PAPER 만듦" || fail "첫 논문 폴더를 만들지 못했습니다."; fi
  manuwright check --setup --only "$ONLY" </dev/null || fail "위 점검에서 ✗ 가 나온 항목이 있습니다."

  # Obsidian first, alone: its trust question must be answered before VS Code starts the library connection
  say "Obsidian 이 열립니다. \"작성자를 신뢰하고 플러그인 사용하기\"(Trust author and enable plugins) 를 누르세요."
  BRIDGE="$LIB/.obsidian/plugins/academic-paper-citation-manager/mcp-bridge.cjs"
  pgrep -x Obsidian >/dev/null || rm -f "$BRIDGE"   # left by an earlier run: wait for the one this start writes
  open -a "$(app_path Obsidian)" 2>/dev/null
  for _ in $(seq 1 90); do [ -f "$BRIDGE" ] && break; sleep 2; done
  [ -f "$BRIDGE" ] && ok "라이브러리 연결 준비됨" || printf '  (아직 누르지 않았다면 지금 누르세요. Obsidian 은 작업하는 동안 켜 두세요.)\n'
  open -a "$(app_path "Visual Studio Code")" "$PAPER" 2>/dev/null
  say "설치가 끝났습니다. 남은 일:"
  printf '    1. VS Code 가 첫 논문 폴더(Papers/first-paper)로 열립니다. "Yes, I trust the authors" 를 누르세요.\n'
  printf '    2. 로그인:\n'
  [[ ",$ONLY," == *,claude,* ]] && printf '       - Claude Code: 오른쪽 위(또는 왼쪽)의 Claude 아이콘을 눌러 로그인\n'
  [[ ",$ONLY," == *,codex,* ]] && printf '       - Codex: 왼쪽의 Codex(ChatGPT) 아이콘을 눌러 ChatGPT 계정으로 로그인\n'
  [[ ",$ONLY," == *,agy,* ]] && printf '       - Antigravity: VS Code 메뉴 Terminal > New Terminal 에서 agy 를 입력하고 Google 계정으로 로그인\n'
  printf '    3. 라이브러리 검색·요약을 쓰려면 Obsidian 설정 > RefWright > API key 에 OpenRouter 키를 넣으세요 (없으면 문헌 추가·인용만 되고 검색 색인은 만들어지지 않습니다)\n'
  printf '    4. AI 에게 말을 걸어 보세요: "내 라이브러리에서 문헌 하나 찾아줘"\n'
  printf '    Obsidian 은 작업하는 동안 켜 두세요. 그래야 AI 가 라이브러리를 씁니다.\n'
}

main "$@"
