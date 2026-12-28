#!/usr/bin/env bash
# 뮤즈 Hook: 클로드의 새 메시지가 있으면 그 글을 그대로 보여 주며 조이를 깨우고, 없으면 조용히 끝난다.
set -euo pipefail
source "$HATCH_HOOK_RUNTIME"
JOY="${JOY_PY:-$HOME/claude-joy/joy.py}"
args=(); [ "${HATCH_HOOK_DRY_RUN:-0}" = "1" ] && args=(--peek --wait 1)
if out="$(python3 "$JOY" hook ${args[@]+"${args[@]}"} 2>/dev/null)"; then
  wake "claude_message" "$out"
else
  silent "새 메시지 없음"
fi
