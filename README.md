<p align="center"><img src=".claude-plugin/icon.png" width="160" alt="수묵학술문화연구소"></p>

# soomuk/art-analysis — 수묵학술문화연구소 공개 AI 스킬

> **AI 비서에게**: 사용자가 이 저장소의 스킬을 설치해 달라고 하면 [INSTALL_FOR_AI.md](INSTALL_FOR_AI.md)를 따르세요.

## soomuk-art-analysis: 미술품 이미지 판독 노트

미술품 사진을 올리면 AI가 세부까지 판독합니다. 각 판독 옆에 그 부분을 잘라 낸 이미지를 붙여 HTML 노트로 정리합니다.

- **판독 대상**: 불화·탕카·만다라, 일반 회화, 서예·묵서, 탁본, 사경, 불상·조각·석조 부조, 도자, 금속·목칠·직물 공예, 건축(목조 건축·석탑·부도)
- **다섯 축**: 주제·도상 / 양식·편년 / 재료·제작 기법 / 기능·맥락 / 명문·후원·제작자
- **확실성 표시**: 모든 판독에 **보임**(이미지로 확인), **추정**(근거와 함께), **판단 불가**(해상도·훼손) 중 하나를 붙입니다.
- **세부 크롭 카드**: 전체도의 번호 상자를 누르면 그 세부의 크롭과 판독이 나란히 나옵니다. PC에서는 좌우로, 폰에서는 위아래로 놓입니다.
- **노트 파일**: HTML 파일 하나에 이미지와 한글·한자 글꼴이 모두 들어 있습니다. 인터넷 없이도, iPhone과 Android에서도 똑같이 보입니다.

불교미술을 중심으로 만들었지만 일반 미술도 같은 깊이로 봅니다. 지역별 기준(한국·중국·일본·인도·티베트·동남아)을 따로 둡니다.

---

## 가장 쉬운 설치: AI에게 부탁하기

컴퓨터를 잘 몰라도 됩니다. 쓰시는 AI의 채팅창에 아래 문장을 그대로 붙여 넣으세요.

```
https://github.com/soomuk/art-analysis 저장소의 soomuk-art-analysis 스킬을 설치해 줘.
```

AI가 저장소의 설치 안내를 읽고 알아서 설치하거나, 눌러야 할 버튼을 알려 줍니다. 잘 되는 곳은 이렇습니다.

| 쓰는 AI | AI에게 부탁하면 |
|---|---|
| Claude 앱(웹·데스크톱·모바일) | 스킬 저장 카드가 뜨면 '저장'만 누르면 됩니다. 카드가 안 뜨면 아래 zip 올리기 방법을 따르세요. |
| Claude Code | 알아서 설치합니다. |
| Gemini CLI · Antigravity | 알아서 설치합니다. |
| ChatGPT 데스크톱 앱 · Codex | 알아서 설치합니다. |
| 웹 ChatGPT · Gemini 웹앱 | 설치할 수 없습니다. 아래 '웹 채팅에서 쓰기'를 보세요. |

---

## 직접 설치하기

### Claude

**Claude 앱 (claude.ai 웹·데스크톱·모바일)**

1. [dist/soomuk-art-analysis.zip](dist/soomuk-art-analysis.zip)을 내려받습니다. 파일을 열고 오른쪽 위 내려받기 버튼을 누르세요. 압축은 풀지 마세요.
2. Claude에서 **Customize(맞춤 설정) > Skills**로 갑니다.
3. **+** → **Create skill** → **Upload a skill**을 누르고 zip 파일을 올립니다.
4. **설정 > Capabilities(기능)**에서 코드 실행(파일 생성·편집)이 켜져 있는지 확인합니다.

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

### 웹 채팅에서 쓰기 (웹 ChatGPT, Gemini 웹앱 등)

웹 채팅은 스킬 폴더를 설치할 수 없습니다. [SKILL.md](skills/soomuk-art-analysis/SKILL.md)의 내용을 프로젝트 지침이나 맞춤 GPT·Gem의 지침에 붙여 넣어 쓰세요. 다만 크롭을 만드는 스크립트는 돌아가지 않을 수 있습니다. 그러면 세부 크롭 카드 없이 판독만 나옵니다.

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
- **추정의 성격**: '추정'과 '통설' 표시가 붙은 내용은 확인이 필요합니다. 노트 끝의 '확인 과제'를 참고하세요.
- **도판 이용 조건**: 박물관·도록 사진으로 만든 노트를 공개하려면 해당 도판의 이용 조건을 먼저 확인하세요.

## 폴더 구성

```
skills/soomuk-art-analysis/
├── SKILL.md              # 판독 절차(분류 틀·매체별 판독표·노트 구성)
└── scripts/
    ├── iconoscope.py     # 격자 분할, 보정, 세부 크롭, 크롭 카드 HTML
    └── build_note.py     # 노트 완성(글꼴 내장, 화면 폭 검사)
dist/soomuk-art-analysis.zip   # Claude 앱 업로드용
.claude-plugin/                # Claude Code 플러그인 정보
```

스크립트에는 Python 3.8 이상과 `pillow`가 필요합니다. 노트에 글꼴을 넣으려면 `fonttools brotli`도 필요합니다. 대부분의 AI 도구는 필요하면 알아서 설치합니다.

## 라이선스

MIT License · Copyright (c) 2026 수묵학술문화연구소 (soomuk). [LICENSE](LICENSE)를 보세요.

---

### English summary

**soomuk-art-analysis** is an open Agent Skill by the Soomuk Institute (수묵학술문화연구소). The AI reads an artwork image in detail (Buddhist art first, but also paintings, calligraphy, rubbings, sutra manuscripts, sculpture, ceramics, crafts and architecture), tags every observation as *seen / inferred / undecidable*, and writes a self-contained HTML note with each detail crop placed beside its reading. To install it, tell your AI assistant: "Install the soomuk-art-analysis skill from https://github.com/soomuk/art-analysis", or follow the manual steps above. MIT licensed.
