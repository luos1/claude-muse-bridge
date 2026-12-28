"""가짜 조이 + 가짜 클로드로 실제 프로그램을 처음부터 끝까지 돌리고 시간을 잰다. 두 AI가 생각하는 시간은 들어 있지 않다."""
import json, os, statistics as st, subprocess, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R), str(R / "tests")]
import bridge; from test_bridge import Proxy
h = Path(tempfile.mkdtemp()); port = 18799; p = Proxy(); url = f"http://127.0.0.1:{port}"
(h / "rt.sh").write_text('wake(){ echo "WAKE|$2"; }\nsilent(){ echo SILENT; }\nlog(){ :; }\n')
env = {**os.environ, "FAKE_LOG": str(h / "f"), "JOY_BRIDGE_HOME": str(h / "joy"), "JOY_PROXY_PORT": str(p.port), "HTTPS_PROXY": "http://u:p%25w@127.0.0.1:3128",
       "HATCH_HOOK_RUNTIME": str(h / "rt.sh"), "JOY_PY": str(R / "joy/joy.py")}
bridge.make_config(h / "m", "127.0.0.1", port, str(R / "tests/fake_claude.py"), "sonnet")
mac = lambda *a: subprocess.run([sys.executable, R / "bridge.py", "--home", h / "m", *a], env=env, capture_output=True, text=True, check=True).stdout.strip()
joy = lambda *a: subprocess.run([sys.executable, R / "joy/joy.py", *a], env=env, capture_output=True, text=True, check=True).stdout.strip()
srv = subprocess.Popen([sys.executable, R / "bridge.py", "--home", h / "m", "run"], env=env); time.sleep(1.5)
try:
    joy("pair", url, mac("code")); assert joy("ping") == "연결됨"
    topic = None; ask = []
    for i in range(9):                                                    # 조이가 묻고 클로드가 답하기 9번
        t0 = time.time(); out = joy("ask", *(["--topic", topic] if topic else ["--title", "왕복 시험"]), f"{i}번째 질문"); ask.append(time.time() - t0)
        assert '"from": "클로드"' in out; topic = out.rsplit("주제 ", 1)[1].rstrip(")")
    wake = []
    for i in range(5):                                                    # 주인이 시작 → 클로드 → 조이가 깨어남 → 조이가 답함
        hook = subprocess.Popen(["bash", R / "joy/joy-hook.sh"], env=env, stdout=subprocess.PIPE, text=True); time.sleep(.5)
        t0 = time.time(); mac("start", f"{i}번 주제로 상의해 줘"); line = hook.communicate(timeout=30)[0]; wake.append(time.time() - t0)
        m = json.loads(line.split("|", 1)[1]); assert '"from": "클로드"' in joy("ask", "--topic", m["topic"], "답이에요")
    say = subprocess.Popen([sys.executable, R / "bridge.py", "--home", h / "m", "say", "직접 말해요", "--title", "직접"], env=env, stdout=subprocess.PIPE, text=True)
    m = json.loads(subprocess.run(["bash", R / "joy/joy-hook.sh"], env=env, capture_output=True, text=True).stdout.split("|", 1)[1]); subprocess.Popen([sys.executable, R / "joy/joy.py", "ask", "--wait", "1", "--topic", m["topic"], "조이 답"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    assert "[조이] 조이 답" in say.communicate(timeout=30)[0]
    mac("stop"); r = subprocess.run([sys.executable, R / "joy/joy.py", "ask", "멈춘 뒤"], env=env, capture_output=True, text=True); assert r.returncode == 1 and "멈춰" in r.stderr; mac("resume")
    print(f"파이썬 {sys.version.split()[0]}, 프록시 연결 {p.hits}번")
    for n, x in (("묻고 답 받기", ask), ("시작부터 조이 깨우기", wake)): print(f"{n}: {len(x)}번, 중간값 {st.median(x):.2f}초, 가장 느림 {max(x):.2f}초")
finally: srv.terminate()
