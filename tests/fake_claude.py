#!/usr/bin/env python3
"""시험용 가짜 Claude Code. 실제 `claude -p --output-format json`과 같은 모양으로 답한다."""
import json, os, sys, time
args, prompt = sys.argv[1:], sys.stdin.read()
with open(os.environ["FAKE_LOG"], "a") as f:
    f.write(json.dumps({"args": args, "prompt": prompt, "cwd": os.getcwd()}, ensure_ascii=False) + "\n")
time.sleep(float(os.environ.get("FAKE_DELAY", "0")))
text = "잘 받았어요. 다음은요?"
for mark, out in {"느리게": None, "고장": None, "끝내자": "좋아요, 정리됐어요.\n[끝]", "결제해": "돈이 드는 일이에요.\n[승인필요] 결제할까요?",
                  "열쇠": "ghp_" + "a" * 36}.items():
    if mark in prompt:
        if mark == "느리게": time.sleep(20)
        if mark == "고장": print("boom", file=sys.stderr); sys.exit(1)
        text = out
print(json.dumps({"type": "result", "is_error": False, "result": text, "session_id": "s-1"}))
