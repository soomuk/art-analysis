<p align="center"><img src=".claude-plugin/icon.png" width="160" alt="soomuk-art-analysis"></p>

# soomuk/art-analysis — 미술품 이미지 판독 AI 스킬

**제작** 한민수(동명대), 진영아(신라대) · **라이선스** 스킬은 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko), 판독 노트는 [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.ko)

> [!WARNING]
> **상업 거래에 쓰지 마십시오.** 이 스킬과 판독 노트는 연구·교육용 AI 보조 판독 자료이며 **감정서가 아닙니다.** 진위·감정가·시세 판단이나 매매·경매·위탁·담보·보험 등 상업 거래의 근거로 쓸 수 없고, 그렇게 써서 생긴 결과에 제작자는 책임지지 않습니다. 진위나 가치 판단은 공인 감정기관과 전문가에게 맡기십시오. 자세한 내용은 [NOTICE.md](NOTICE.md)를 보세요.

> **AI 비서에게**: 사용자가 이 저장소의 스킬을 설치해 달라고 하면 [INSTALL_FOR_AI.md](INSTALL_FOR_AI.md)를 따르세요.

## soomuk-art-analysis: 미술품 이미지 판독 노트

미술품 사진을 올리면 AI가 세부까지 판독합니다. 각 판독 옆에 그 부분을 잘라 낸 이미지를 붙여 HTML 노트로 정리합니다.

- **판독 대상**: 불화·탕카·만다라, 일반 회화, 서예·묵서, 탁본, 사경, 불상·조각·석조 부조, 도자, 금속·목칠·직물 공예, 건축(목조 건축·석탑·부도)
- **다섯 축**: 주제·도상 / 양식·편년 / 재료·제작 기법 / 기능·맥락 / 명문·후원·제작자
- **확실성 표시**: 모든 판독에 **보임**(이미지로 확인), **추정**(근거와 함께), **판단 불가**(해상도·훼손) 중 하나를 붙입니다.
- **세부 크롭 카드**: 전체도의 번호 상자를 누르면 그 세부의 크롭과 판독이 나란히 나옵니다. PC에서는 좌우로, 폰에서는 위아래로 놓입니다.
- **노트 파일**: HTML 파일 하나에 이미지와 한글·한자 글꼴이 모두 들어 있습니다. 인터넷 없이도, iPhone과 Android에서도 똑같이 보입니다.
- **전문 용어 병기·각주**: `시무외인(施無畏印)`처럼 한글 뒤에 한자를 병기하고, 풀이를 그 판독 카드 바로 아래 각주로 붙입니다.
- **기준작 비교 장**: 가품 가능성이 높아 보이면, 소장처가 확실한 기준작 사진과 같은 부위를 나란히 놓고 차이를 적은 장을 붙입니다. 기준작 사진은 공공누리 제1유형·퍼블릭 도메인·CC 등 이용 조건이 허락할 때만 싣고, 아니면 원본 링크로 대신합니다.
- **제작 표시**: 모든 노트의 머리와 끝에 제작자(한민수·진영아), 라이선스(CC BY-NC-ND 4.0), 상업 거래 금지 경고가 자동으로 들어갑니다.
- **하지 않는 일**: 진위 확정("진품이다/가품이다"), 감정가·가격 산정, 감정서·소견서 작성. 진위는 근거를 들어 의문을 제기하는 데까지만 합니다.

불교미술을 중심으로 만들었지만 일반 미술도 같은 깊이로 봅니다. 지역별 기준(한국·중국·일본·인도·티베트·동남아)을 따로 둡니다.

---

## 설치하기

### Claude 채팅에서 설치 (가장 쉬운 방법)

Claude 웹·데스크톱·모바일 앱의 채팅창에 이렇게 입력합니다.

```
https://github.com/soomuk/art-analysis 저장소의 soomuk-art-analysis 스킬을 설치해줘
```

스킬 저장 카드가 뜨면 **저장**을 누르면 됩니다. 카드가 뜨지 않으면 아래 zip 올리기 방법을 쓰세요.

### zip 파일 하나 올리기 (Claude·Gemini·ChatGPT 공통)

Claude·Gemini·ChatGPT 모두 **스킬 zip 파일을 올리는 메뉴**가 있습니다. 세 곳 모두 같은 파일을 씁니다.

**① 파일 받기** → [soomuk-art-analysis.zip 바로 내려받기](https://github.com/soomuk/art-analysis/raw/main/dist/soomuk-art-analysis.zip) (압축은 풀지 마세요)

**② 쓰시는 AI에서 올리기**

| 쓰는 AI | 누를 곳 |
|---|---|
| **Claude** (웹·데스크톱) | 맞춤 설정(Customize) → 스킬(Skills) → **+** → Create skill → **Upload a skill** → zip 선택. 설정 → 기능(Capabilities)에서 코드 실행이 켜져 있어야 합니다. |
| **Gemini** (gemini.google.com 웹, Mac 앱) | 설정(Settings) → 스킬(Skills) → 만들기(Create) → **업로드(Upload)** → zip 선택. 개인 계정은 만 18세 이상. 폰 앱에서는 올리기가 안 되고, 올린 뒤에는 폰에서도 쓸 수 있습니다. |
| **ChatGPT** (Business·Enterprise·Edu 등 업무용 계정) | 사이드바의 스킬(Skills) → 만들기(Create) → **컴퓨터에서 업로드(Upload from your computer)** → zip 선택. 스킬 메뉴가 안 보이면 아래 '스킬 메뉴가 없을 때'를 보세요. |

**③ 쓰기** → 작품 사진을 올리고 "이 작품 판독 노트 만들어 줘"라고 하면 됩니다. Gemini는 채팅창에 `/soomuk-art-analysis`를 입력해 직접 부를 수도 있습니다.

> **Gemini·ChatGPT에서 "설치해 줘"라고만 하면 왜 안 되나요?**
> 두 곳의 채팅 AI는 사용자 계정의 설정 버튼을 대신 누를 수 없습니다. 그래서 채팅으로 부탁하면 위 ①·② 순서를 안내받게 됩니다. Claude 채팅은 저장 카드를 띄워 주므로 저장만 누르면 됩니다. 컴퓨터 안에서 일하는 AI(Claude Code, Gemini CLI, Codex 등)는 아래 명령으로 직접 설치합니다.

---

## 개발 도구에 설치하기 (명령어)

### Claude

**Claude Code**

```
/plugin marketplace add soomuk/art-analysis
/plugin install soomuk-art-analysis@soomuk
```

### Gemini

**Gemini CLI**

```bash
gemini skills install https://github.com/soomuk/art-analysis.git --path skills/soomuk-art-analysis
```

설치 뒤 세션에서 `/skills reload`를 입력합니다. 스킬 기능이 꺼져 있으면 설정에서 Agent Skills를 켜세요.

**Antigravity**

- CLI: `skills/soomuk-art-analysis` 폴더를 `~/.gemini/antigravity-cli/skills/` 아래에 복사합니다.
- 앱·IDE: 작업 폴더의 `.agents/skills/` 아래에 복사합니다.

### ChatGPT

**ChatGPT 데스크톱 앱 · Codex**

`skills/soomuk-art-analysis` 폴더를 사용자 스킬 폴더 `~/.agents/skills/` 아래에 복사하고 앱을 다시 시작합니다. Windows는 `C:\Users\<사용자>\.agents\skills\`입니다.

### 그 밖의 AI 도구 (Cursor, Copilot, OpenCode 등)

```bash
npx skills add soomuk/art-analysis
```

### 스킬 메뉴가 없을 때 (개인 ChatGPT 요금제 등)

1. [SKILL.md](https://raw.githubusercontent.com/soomuk/art-analysis/main/skills/soomuk-art-analysis/SKILL.md)를 열어 전체를 복사합니다.
2. ChatGPT **프로젝트 지침**이나 **맞춤 GPT의 지침** 칸에 붙여 넣습니다. 한 번만 쓸 때는 대화 첫 메시지에 붙여 넣고 "아래 지침대로 이 작품을 판독해 줘"라고 해도 됩니다.

이 방법은 스크립트가 함께 들어가지 않습니다. AI가 코드를 실행할 수 있으면 스크립트 기능을 직접 짜서 쓰고, 그렇지 못하면 세부 크롭 카드 대신 위치 좌표로 판독을 적습니다.

---

## 쓰는 법

1. 작품 사진을 올리고 이렇게 부탁합니다.
   ```
   이 작품 판독 노트 만들어 줘. 알려진 정보: ○○사 소장, 18세기 영산회상도.
   ```
2. **알려진 정보**: 소장처, 연대, 작품명은 아는 만큼만 적으면 됩니다. 판독이 정확해집니다.
3. **확인 먼저 하기**: "판독만 먼저 보여 줘"라고 하면 판독 목록을 보여 주고 멈춥니다. 틀린 곳을 고쳐 주면 반영해서 노트를 만듭니다.
4. **좋은 사진**: 긴 변 1,500px 이상의 고해상도 사진이 좋습니다. 명문, 굽, 측면·뒷면 같은 부분 사진을 함께 주면 '판단 불가'가 줄어듭니다.

## 알아 두실 점

- **분석 품질**: 스킬은 보는 순서와 항목을 정해 줄 뿐입니다. 수인·지물·인장 같은 세부를 얼마나 정확히 읽는지는 쓰는 AI 모델의 시각 능력에 달려 있습니다.
- **AI마다 다른 점**: Gemini·ChatGPT 앱은 스킬 안의 스크립트가 인터넷에 접속하지 못합니다. 그래서 노트에 넣을 한글·한자 글꼴을 받지 못해 기본 글꼴로 대신 보일 수 있고, 환경에 따라 크롭 카드가 빠질 수 있습니다. 판독 절차와 확실성 표시는 어디서나 같습니다.
- **추정의 성격**: '추정'과 '통설' 표시가 붙은 내용은 확인이 필요합니다. 노트 끝의 '확인 과제'를 참고하세요.
- **도판 이용 조건**: 박물관·도록 사진으로 만든 노트를 공개하려면 해당 도판의 이용 조건을 먼저 확인하세요.
- **상업 거래 금지**: 노트를 작품 판매·경매 자료나 감정 근거로 쓰지 마십시오. 노트 라이선스(CC BY-NC-ND 4.0)도 영리 이용과 고친 판의 배포를 허락하지 않습니다.

## 폴더 구성

```
skills/soomuk-art-analysis/
├── SKILL.md              # 판독 절차(분류 틀·매체별 판독표·용어 각주·기준작 비교·노트 구성)
├── LICENSE.txt           # 스킬 묶음용 라이선스 사본
└── scripts/
    ├── iconoscope.py     # 격자 분할, 보정, 세부 크롭, 크롭 카드·기준작 비교 HTML
    └── build_note.py     # 노트 완성(용어 병기·각주, 제작 표시, 글꼴 내장, 화면 폭 검사)
dist/soomuk-art-analysis.zip   # Claude 앱 업로드용
.claude-plugin/                # Claude Code 플러그인 정보
LICENSE · NOTICE.md            # 라이선스와 적용 범위, 상업 거래 금지 경고
CITATION.cff                   # 인용 정보
```

스크립트에는 Python 3.8 이상과 `pillow`가 필요합니다. 노트에 글꼴을 넣으려면 `fonttools brotli`도 필요합니다. 대부분의 AI 도구는 필요하면 알아서 설치합니다.

## 라이선스

| 대상 | 권리자 | 조건 |
|---|---|---|
| 스킬 지침·스크립트·문서 | 한민수(동명대), 진영아(신라대) | [CC BY-NC-SA 4.0](LICENSE) — 저작자 표시·비영리·동일조건 변경 허락 |
| 이 스킬로 만든 판독 노트 | 제작 표시: 한민수(동명대), 진영아(신라대) | [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.ko) — 저작자 표시·비영리·변경 금지 |
| 노트 속 작품 도판 | 각 소장처·촬영자 | 위 두 라이선스 대상 아님 |

- 스킬을 고쳐 다시 배포할 때는 제작자 표시를 남기고, 비영리로, 같은 CC BY-NC-SA 4.0으로만 배포해야 합니다. 스킬을 감정 영업 등 영리 목적으로 쓸 수 없습니다.
- v1.1.0(2026-11-28)부터 MIT에서 CC BY-NC-SA 4.0으로 바꿨습니다. 그 전에 받은 사본에는 당시 MIT 조건이 적용됩니다.
- 노트를 공유할 때는 노트에 들어간 제작 표시를 지우지 마십시오. 영리 이용이나 고친 판의 배포는 [Issues](https://github.com/soomuk/art-analysis/issues)로 따로 허락을 구하십시오.
- 연구에 쓰셨다면 다음처럼 밝혀 주시면 감사하겠습니다. GitHub 오른쪽의 **Cite this repository**에서도 복사할 수 있습니다.

  > 한민수·진영아, 「soomuk-art-analysis: 미술품 이미지 판독 노트 스킬」, v1.1.0, 2026, https://github.com/soomuk/art-analysis

자세한 내용은 [NOTICE.md](NOTICE.md)를 보세요.

---

### English summary

**soomuk-art-analysis** is an open Agent Skill by Han Minsu (Tongmyong University) and Jin Youngah (Silla University). The AI reads an artwork image in detail (Buddhist art first, but also paintings, calligraphy, rubbings, sutra manuscripts, sculpture, ceramics, crafts and architecture), tags every observation as *seen / inferred / undecidable*, and writes a self-contained HTML note with each detail crop placed beside its reading. In the Claude app, just ask in chat: "Install the soomuk-art-analysis skill from https://github.com/soomuk/art-analysis" and press Save on the card. To install it in Claude, Gemini or ChatGPT by upload, download [dist/soomuk-art-analysis.zip](https://github.com/soomuk/art-analysis/raw/main/dist/soomuk-art-analysis.zip) and upload it on the app's Skills page (Claude: Customize → Skills → Upload a skill; Gemini web/Mac: Settings → Skills → Create → Upload; ChatGPT work accounts: Skills → Create → Upload from your computer). Coding agents (Claude Code, Gemini CLI, Codex, etc.) can install it with the commands above. The skill is licensed under CC BY-NC-SA 4.0 (non-commercial); every note it produces carries the authors' credit and is shared under CC BY-NC-ND 4.0.

**Warning:** the notes are AI-assisted reading aids for research and education, **not authentication or appraisal reports**. Do not use them to judge authenticity or price, or as evidence in any sale, auction, collateral or insurance transaction. The authors accept no liability for such use. See [NOTICE.md](NOTICE.md).
