#!/usr/bin/env bash
# 우편함을 끄고 자동 실행을 지운다. 대화 기록은 ~/claude-joy 에 남는다.
L=local.claude-joy; launchctl bootout "gui/$UID/$L" 2>/dev/null; rm -f "$HOME/Library/LaunchAgents/$L.plist"; echo "껐어요. 기록은 $HOME/claude-joy 폴더에 남아 있어요."
