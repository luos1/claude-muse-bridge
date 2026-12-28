#!/usr/bin/env bash
# 맥에 우편함을 설치한다. 관리자 비밀번호는 필요 없다. 다시 실행하면 새 버전으로 바꾸고 대화 기록은 남긴다.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"; DIR="$HOME/claude-joy"; LABEL="local.claude-joy"; PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
die() { echo; echo "멈췄어요: $1"; exit 1; }
[ "$(uname)" = "Darwin" ] || die "이 설치 파일은 맥에서만 돌아가요."
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

PY="$(command -v python3 || true)"; [ -n "$PY" ] && "$PY" -c 'import sys, sqlite3; sys.exit(sys.version_info < (3, 9) or sqlite3.sqlite_version_info < (3, 24))' 2>/dev/null || die "파이썬 3.9 이상이 필요해요. 'xcode-select --install'을 실행한 뒤 다시 해 주세요."
CLAUDE="$(command -v claude || true)"; [ -n "$CLAUDE" ] || die "Claude Code를 찾지 못했어요."
TS="$(command -v tailscale || true)"; [ -n "$TS" ] || TS="/Applications/Tailscale.app/Contents/MacOS/Tailscale"
IP="$("$TS" ip -4 2>/dev/null | head -1 || true)"; [[ "$IP" == 100.* ]] || die "테일스케일 주소를 찾지 못했어요. 테일스케일을 켠 뒤 다시 해 주세요."

echo "1/3 Claude Code가 답하는지, 작업 폴더 밖 파일을 못 읽는지 확인해요. 1분쯤 걸릴 수 있어요."
mkdir -p "$DIR/joy"; chmod 700 "$DIR"; cp "$SRC/bridge.py" "$DIR/"; cp "$SRC/joy/joy.py" "$SRC/joy/joy-hook.sh" "$DIR/joy/"
MODEL=""
for m in ${CLAUDE_JOY_MODEL:-sonnet opus}; do
  rc=0; "$PY" "$DIR/bridge.py" check "$CLAUDE" "$m" || rc=$?
  [ "$rc" = 2 ] && die "안전 점검에서 떨어졌어요. 켜지 않았어요."
  [ "$rc" = 0 ] && { MODEL="$m"; break; }
done
[ -n "$MODEL" ] || die "Claude Code가 답하지 못했어요. 'claude'를 실행해 로그인을 확인한 뒤 다시 해 주세요."

echo "2/3 맥을 켜면 우편함도 켜지게 등록해요."
"$PY" "$DIR/bridge.py" setup "$IP" "$CLAUDE" "$MODEL"
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<P
<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict><key>Label</key><string>$LABEL</string>
<key>ProgramArguments</key><array><string>/usr/bin/caffeinate</string><string>-i</string><string>$PY</string><string>$DIR/bridge.py</string><string>run</string></array>
<key>RunAtLoad</key><true/><key>KeepAlive</key><true/><key>ThrottleInterval</key><integer>15</integer>
<key>StandardOutPath</key><string>$DIR/log.txt</string><key>StandardErrorPath</key><string>$DIR/log.txt</string></dict></plist>
P
launchctl bootout "gui/$UID/$LABEL" 2>/dev/null || true
for i in 1 2 3 4 5; do launchctl bootstrap "gui/$UID" "$PLIST" 2>/dev/null && break; sleep 1; done
for i in $(seq 20); do curl -fs --noproxy '*' -m 2 "http://$IP:8799/health" >/dev/null && break; [ "$i" = 20 ] && die "우편함이 켜지지 않았어요. $DIR/log.txt 를 보여 주세요."; sleep 1; done

echo "3/3 조이에게 보낼 글을 만들어요."
CODE="$("$PY" "$DIR/bridge.py" code)"
sed -e "s|{{IP}}|$IP|g" -e "s|{{CODE}}|$CODE|g" "$SRC/joy/message.md" > "$DIR/joy-message.txt"; chmod 600 "$DIR/joy-message.txt"
LC_ALL=en_US.UTF-8 pbcopy < "$DIR/joy-message.txt" || true
cat <<M

다 됐어요. (사용 모델: $MODEL)

 1. 조이에게 보낼 글이 복사돼 있어요. 30분 안에 조이 채팅에 붙여 넣으세요.
    글 파일: $DIR/joy-message.txt
 2. 대화 화면: http://$IP:8799
    이름은 아무거나, 비밀번호는 $("$PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["owner_password"])' "$DIR/config.json")
M
