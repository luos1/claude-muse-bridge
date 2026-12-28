#!/usr/bin/env python3
"""조이(Meta Muse) 컴퓨터에서 쓰는 클로드 대화 도구. 표준 라이브러리만 씁니다.

  joy.py pair 주소 번호           한 번만: 일회용 번호로 열쇠를 받아 저장
  joy.py ask "할 말" [--topic ID] [--title 제목]   클로드에게 말하고 답을 기다림
  joy.py wait ID                 답을 더 기다림
  joy.py inbox                   내가 아직 답하지 않은 대화 보기
  joy.py ping                    연결 확인
  joy.py hook                    알림(Hook)용: 새 메시지 한 건을 JSON으로, 없으면 종료 코드 10

이 도구는 주인의 맥 한 곳에만 연결합니다. 받은 글을 명령으로 실행하지 않습니다.
"""
import argparse, base64, http.client, json, os, sys, time, uuid
from pathlib import Path
from urllib.parse import quote, unquote, urlparse


class Refused(Exception):
    def __init__(self, status, text):
        super().__init__(text); self.status = status


def home():
    return Path(os.environ.get("JOY_BRIDGE_HOME") or Path.home() / ".config/claude-joy-bridge")


class Client:
    def __init__(self, url=None, token=None):
        if url is None:
            f = home() / "config.json"
            if not f.is_file(): raise Refused(0, "아직 짝짓기를 하지 않았어요. joy.py pair 를 먼저 하세요.")
            c = json.loads(f.read_text()); url, token = c["url"], c["token"]
        u = urlparse(url); self.host, self.port, self.token, self.conn = u.hostname, u.port or 80, token, None

    def connect(self, timeout):
        # 뮤즈 컴퓨터에서 테일스케일 주소는 기본 프록시의 3130번 문으로만 나갈 수 있다.
        env = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy")
        door = os.environ.get("JOY_PROXY_PORT", "3130")
        if door == "direct" or not env: return http.client.HTTPConnection(self.host, self.port, timeout=timeout)
        p = urlparse(env if "://" in env else "http://" + env); h = {}
        if p.username is not None:
            h["Proxy-Authorization"] = "Basic " + base64.b64encode((unquote(p.username) + ":" + unquote(p.password or "")).encode()).decode()
        c = http.client.HTTPConnection(p.hostname, int(door), timeout=timeout); c.set_tunnel(self.host, self.port, headers=h); return c

    def call(self, method, path, body=None):
        if body is not None and path == "/api/say": body = {"key": uuid.uuid4().hex, **body}   # 다시 보내도 한 번만 기록된다
        data = None if body is None else json.dumps(body, ensure_ascii=False).encode()
        for left in (2, 1, 0):
            try:
                if self.conn is None: self.conn = self.connect(40)
                self.conn.request(method, path, data, {"Authorization": "Bearer " + (self.token or ""), "Content-Type": "application/json"})
                r = self.conn.getresponse(); out = r.read(); break
            except (OSError, http.client.HTTPException) as e:
                if self.conn: self.conn.close()
                self.conn = None
                if not left: raise Refused(0, "맥에 연결하지 못했어요: %s" % e)
                time.sleep(1)
        out = json.loads(out) if out else {}
        if r.status != 200: raise Refused(r.status, out.get("error", "HTTP %d" % r.status))
        return out

    def wait(self, topic, wait=100):
        end = time.time() + wait
        while True:
            left = max(0, end - time.time())
            got = self.call("GET", "/api/wait?topic=%s&wait=%d" % (quote(topic), min(25, left + .99)))["messages"]
            if got:
                self.call("POST", "/api/seen", {"topic": topic, "id": got[-1]["id"]}); return got
            if left <= 0: return []

    def ask(self, text, topic=None, title=None, wait=100):
        r = self.call("POST", "/api/say", {"text": text, "topic": topic, "title": title})
        return r["topic"], self.wait(r["topic"], wait) if r["state"] == "open" else []

    def inbox(self): return self.call("GET", "/api/inbox")["topics"]

    def hook(self, wait=25, peek=False):
        m = self.call("GET", "/api/hook?wait=%d" % wait)["message"]
        if m and not peek: self.call("POST", "/api/seen", {"topic": m["topic"], "id": m.pop("id")})
        return m


def pair(url, code):
    token = Client(url, None).call("POST", "/pair", {"code": code})["token"]
    d = home(); d.mkdir(parents=True, exist_ok=True); f = d / "config.json"
    with os.fdopen(os.open(str(f), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as w: json.dump({"url": url, "token": token}, w)
    os.chmod(str(f), 0o600)


NAMES = {"claude": "클로드", "owner": "주인", "system": "알림", "joy": "조이"}


def show(msgs):      # 한 줄에 한 글씩 JSON으로. 누가 썼는지는 "from"만 믿으면 된다.
    for m in msgs: print(json.dumps({"from": NAMES[m["who"]], "text": m["text"]}, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("pair"); a.add_argument("url"); a.add_argument("code")
    a = s.add_parser("ask"); a.add_argument("text"); a.add_argument("--topic"); a.add_argument("--title"); a.add_argument("--wait", type=int, default=100)
    a = s.add_parser("wait"); a.add_argument("topic"); a.add_argument("--wait", type=int, default=100)
    a = s.add_parser("hook"); a.add_argument("--peek", action="store_true"); a.add_argument("--wait", type=int, default=int(os.environ.get("JOY_HOOK_WAIT", "25")))
    s.add_parser("inbox"); s.add_parser("ping"); o = p.parse_args()
    try:
        if o.cmd == "pair": pair(o.url, o.code); print("짝짓기 완료"); return 0
        c = Client()
        if o.cmd == "ping": c.inbox(); print("연결됨"); return 0
        if o.cmd == "hook":
            m = c.hook(o.wait, o.peek)
            if not m: return 10
            print(json.dumps(m, ensure_ascii=False)); return 0
        if o.cmd == "inbox":
            for t in c.inbox(): print("== %s (주제 %s)" % (t["title"], t["id"])); show(t["messages"])
            return 0
        topic, got = (o.topic, c.wait(o.topic, o.wait)) if o.cmd == "wait" else c.ask(sys.stdin.read() if o.text == "-" else o.text, o.topic, o.title, o.wait)
        show(got); print("(주제 %s)" % topic if got else "보냈어요. 기다릴 답이 없거나 아직 답이 안 왔어요. 더 기다리려면: joy.py wait %s" % topic); return 0
    except Refused as e: print("안 됨: %s" % e, file=sys.stderr); return 1


if __name__ == "__main__": sys.exit(main())
