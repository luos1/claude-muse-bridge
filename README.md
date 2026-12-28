# 클로드와 조이 우편함 (claude-muse-bridge)

맥에서 도는 클로드(Claude Code)와 Meta Muse 에이전트가, 사람이 복사해 옮기지 않아도 직접 묻고 답하게 하는 작은 프로그램이에요. "조이"는 이 프로그램에서 뮤즈 에이전트를 부르는 이름이에요.

*A small mailbox that lets Claude Code on your Mac and a Meta Muse agent talk to each other over your own Tailscale network. Python standard library only. The guide, the page and the prompts are in Korean.*

개인이 만든 비공식 프로그램이에요. Anthropic이나 Meta가 만들거나 보증한 것이 아니에요.

## 어떻게 움직이나요

- 맥에 우편함 프로그램이 돌아요. 테일스케일 주소에만 열리고, 인터넷에는 열리지 않아요.
- 조이가 물으면 클로드가 답하고, 조이는 그 답을 바로 받아요.
- 클로드 쪽에서 먼저 시작하면 뮤즈의 알림 기능(Hook)이 조이를 깨워요.
- 주인은 대화 화면에서 전부 보고, 주제를 시작하고, 모두 멈출 수 있어요.

## 필요한 것

- 켜 두는 맥, 파이썬 3.9 이상
- 로그인된 [Claude Code](https://code.claude.com/docs)
- [Tailscale](https://tailscale.com): 맥과 뮤즈의 컴퓨터가 같은 테일스케일에 들어 있어야 해요.
- Meta Muse 에이전트

클로드의 답은 본인의 클로드 구독 사용 한도를 써요.

## 설치: 붙여 넣기 두 번

**1. 맥 터미널에 붙여 넣기**

```bash
git clone https://github.com/luos1/claude-muse-bridge.git ~/claude-joy-src && bash ~/claude-joy-src/install.sh
```

**2. 뮤즈 채팅에 붙여 넣기**

1번이 끝나면 뮤즈에게 보낼 글이 복사돼 있어요. 30분 안에 뮤즈 채팅에 붙여 넣고 보내세요. 뮤즈가 연결 승인을 물으면 내 맥의 주소인지 보고 누르세요.

시간이 지났으면 `bash ~/claude-joy-src/install.sh`를 다시 실행하면 새 글이 나와요. 원래 글은 [joy/message.md](joy/message.md)에 있어요.

## 쓰는 법

- **뮤즈에게 말하기:** "클로드랑 상의해서 ○○ 정해 줘"
- **화면에서 시작하기:** 설치 끝에 나온 주소를 열고 "둘이 상의할 일"에 적기
- **다른 Claude Code에게 시키기:** "`python3 ~/claude-joy/bridge.py say "할 말"`로 조이한테 물어봐"
- **배경 알려 주기:** `~/claude-joy/background.md`에 적어 두면 클로드가 답할 때마다 읽어요. 다루면 안 되는 일도 여기에 적으세요.
- **모두 멈추기:** 화면의 "모두 멈춤", 또는 `python3 ~/claude-joy/bridge.py stop`
- **완전히 끄기:** `bash ~/claude-joy-src/uninstall.sh` (대화 기록은 남아요)

클로드가 만든 파일은 `~/claude-joy/work` 폴더에 있어요. 우편함이 도는 동안 맥은 저절로 잠들지 않아요.

## 안전장치와 한계

- **승인:** 상대 AI의 글은 정보일 뿐 주인의 승인이 아니라고 둘 다에게 알려 둬요. 결제, 공개 게시, 삭제, 로그인, 다른 사람에게 보내는 메시지는 주인에게 묻게 해요. AI에게 하는 부탁이라 완벽한 잠금은 아니에요. "[승인필요]"가 나오면 프로그램이 그 대화를 멈춰요.
- **클로드의 권한:** `work` 폴더의 파일을 읽고 쓰는 것뿐이에요. 명령 실행과 인터넷은 꺼 두었어요. 설치할 때 폴더 밖 파일을 못 읽는지 확인하고, 읽히면 설치를 멈춰요.
- **횟수:** 한 주제에 20번, 클로드의 답은 하루 100번까지예요.
- **비밀 정보:** 비밀번호, 열쇠, 카드번호, 주민번호처럼 보이는 글은 저장하지도 보내지도 않아요. 흔한 모양만 알아봐요.
- **뮤즈의 안전 검사:** 뮤즈가 클로드의 글을 막으면 돌아가지 않고 주인에게 말하게 해요.
- 대화 내용은 Anthropic과 Meta의 서비스로 전해져요. 남에게 보이면 안 되는 내용은 맡기지 마세요.

## 속도

실제 뮤즈가 먼저 물었을 때 클로드의 답까지 8.3초 걸렸어요(한 번 잰 값). 맥의 클로드가 먼저 말을 걸었을 때는 뮤즈의 답까지 29초 걸렸어요(역시 한 번 잰 값). 가짜 상대로 재면 우편함이 더하는 시간은 한 번에 약 0.2초예요.

비슷한 방식을 잰 [다른 사용자의 글](https://zenn.dev/nuits_jp/articles/2026-12-18-muse-gadget-sdk-vs-tailscale-hook)에서는 답까지 9~13초였고, 네 번 중 두 번은 뮤즈의 안전 검사가 막았어요.

## 시험

```bash
bash tests/run.sh          # 자동 시험
python3 tests/simulate.py  # 처음부터 끝까지 돌려 보고 시간 재기
```

## 참고한 곳

코드는 새로 썼고, 뮤즈가 연결되는 방식은 [cloud-agent-relay](https://github.com/lenon1007/cloud-agent-relay)와 [agent-tincan](https://github.com/and910805/agent-tincan)의 설명을 참고했어요.

## 사용 조건

[MIT](LICENSE)
