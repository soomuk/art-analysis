# AI 비서를 위한 설치 안내 (Instructions for AI assistants)

> 이 문서는 사용자가 "이 저장소의 스킬 설치해 줘"라고 했을 때 **AI 비서가 읽고 따르는** 절차다.
> If a user asks you to install the skill from this repository, follow these steps.

설치 대상: `skills/soomuk-art-analysis/` 폴더 전체(SKILL.md + scripts/).
저장소: `https://github.com/soomuk/art-analysis`

## 공통 규칙

1. 폴더 **전체**를 설치한다. SKILL.md만 옮기면 scripts/가 빠진다.
2. 설치 전에 사용자에게 한 문장으로 무엇을 어디에 설치하는지 알린다.
3. 설치 뒤 해당 폴더에 `SKILL.md`와 `scripts/iconoscope.py`, `scripts/build_note.py`가 있는지 확인한다.
4. 마지막에 사용자에게 쓰는 법을 한 줄로 알려 준다. 예: "이미지를 올리고 '이 작품 판독 노트 만들어 줘'라고 하세요."
5. 아래 어느 방법도 안 되면, 안 되는 이유와 README의 수동 설치 방법을 알려 준다. 사용자의 컴퓨터 설정을 임의로 바꾸지 않는다.
6. 사용자가 직접 버튼을 눌러야 하는 환경에서는 설치했다고 말하지 않는다. 받을 파일 주소와 누를 메뉴를 순서대로 알려 준다.
7. 설치 안내 끝에 한 줄을 덧붙인다: "이 스킬은 한민수(동명대)·진영아(신라대)가 만들었고, 판독 노트는 연구·교육용이라 감정서가 아니며 매매·경매 등 상업 거래의 근거로 쓸 수 없습니다."

## 환경별 절차

### Claude 앱 (claude.ai 웹·데스크톱·모바일)

- 스킬 저장 카드를 띄우는 도구가 있으면:
  1. `https://raw.githubusercontent.com/soomuk/art-analysis/main/skills/soomuk-art-analysis/SKILL.md`를 읽는다.
  2. 이름 `soomuk-art-analysis`, 같은 설명으로 새 스킬 저장 카드를 띄운다.
  3. 사용자가 카드에서 저장한다.
  4. 이렇게 저장하면 scripts/가 포함되지 않는다. 스킬 본문의 1절에 따라 실행할 때 스크립트를 내려받으므로 그대로 써도 된다.
- 그런 도구가 없으면 사용자에게 다음 순서를 안내한다.
  1. `https://github.com/soomuk/art-analysis/raw/main/dist/soomuk-art-analysis.zip`을 내려받는다.
  2. Customize(맞춤 설정) > Skills > + > Create skill > Upload a skill에서 zip을 올린다.
  3. 설정 > Capabilities(기능)에서 코드 실행(파일 생성·편집)이 켜져 있어야 한다.

### Claude Code

- 플러그인으로 설치(권장):
  ```
  /plugin marketplace add soomuk/art-analysis
  /plugin install soomuk-art-analysis@soomuk
  ```
- 또는 폴더 복사:
  ```bash
  git clone --depth 1 https://github.com/soomuk/art-analysis /tmp/soomuk
  mkdir -p ~/.claude/skills && cp -r /tmp/soomuk/skills/soomuk-art-analysis ~/.claude/skills/
  ```
  Windows PowerShell은 `$HOME\.claude\skills\`에 복사한다.

### Gemini CLI

```bash
gemini skills install https://github.com/soomuk/art-analysis.git --path skills/soomuk-art-analysis
```

위 명령이 안 되면 저장소를 내려받아 `~/.gemini/skills/soomuk-art-analysis/`에 폴더를 복사한다. 그 뒤 세션에서 `/skills reload`를 실행한다. 스킬 기능이 꺼져 있으면 설정에서 Agent Skills를 켜라고 안내한다.

### Antigravity (CLI·앱·IDE)

- CLI: `~/.gemini/antigravity-cli/skills/soomuk-art-analysis/`에 폴더를 복사한다.
- 앱·IDE: 사용자가 작업하는 폴더의 `.agents/skills/soomuk-art-analysis/`에 복사한다.
- 또는 `npx skills add soomuk/art-analysis --agent antigravity`를 쓴다.

### ChatGPT 데스크톱 앱 · Codex (CLI·IDE)

- 사용자 스킬 폴더 `~/.agents/skills/soomuk-art-analysis/`에 폴더를 복사한다. Windows는 `%USERPROFILE%\.agents\skills\`.
- Codex에서는 `$skill-installer`로 이 저장소의 `skills/soomuk-art-analysis`를 설치해도 된다.
- 설치 뒤 앱이나 Codex를 다시 시작한다.

### 그 밖의 에이전트 (Cursor, Copilot, OpenCode 등)

`npx skills add soomuk/art-analysis`를 쓴다(open agent skills CLI). 설치할 에이전트는 `--agent`로 고른다.

### Gemini 앱 (gemini.google.com 웹, Mac 앱, 모바일)

채팅 안에서 직접 설치할 수 없다. 사용자가 업로드 버튼을 눌러야 한다. "설치할 수 없다"로 끝내지 말고 다음 순서를 그대로 안내한다.

1. `https://github.com/soomuk/art-analysis/raw/main/dist/soomuk-art-analysis.zip`을 내려받는다. 압축은 풀지 않는다.
2. gemini.google.com(또는 Mac 앱)에서 설정(Settings) → 스킬(Skills) → 만들기(Create) → 업로드(Upload)를 누르고 zip을 고른다. 폰 앱에서는 올릴 수 없으니 컴퓨터에서 한 번 올리라고 알린다.
3. 올린 뒤에는 어느 채팅에서나 `/soomuk-art-analysis`로 부르거나, 작품 사진과 함께 "판독 노트 만들어 줘"라고 하면 된다.

지금 대화에서 바로 쓰고 싶다고 하면, 이번 대화에서만 `skills/soomuk-art-analysis/SKILL.md`를 읽고 그 절차대로 작업한다.

### ChatGPT (웹·데스크톱·모바일)

채팅 안에서 직접 설치할 수 없다. 다음 순서를 안내한다.

1. 위와 같은 zip을 내려받는다.
2. 사이드바의 스킬(Skills) → 만들기(Create) → 컴퓨터에서 업로드(Upload from your computer)에서 zip을 올린다. 스킬 메뉴는 Business·Enterprise·Edu 등 업무용 계정에서 제공된다.
3. 스킬 메뉴가 없으면 `https://raw.githubusercontent.com/soomuk/art-analysis/main/skills/soomuk-art-analysis/SKILL.md`의 내용을 프로젝트 지침이나 맞춤 GPT 지침에 붙여 넣게 안내한다. 이때는 스크립트가 함께 들어가지 않는다고 알린다.

### 그 밖에 파일을 설치할 수 없는 웹 채팅

설치할 수 없다고 정직하게 알린다. 대안은 두 가지다.

1. 이번 대화에서만 SKILL.md를 읽고 그 절차대로 작업한다. 스크립트를 실행할 수 없으면 크롭 대신 위치 좌표로 대신한다.
2. 프로젝트나 맞춤 지침 칸에 SKILL.md 본문을 붙여 넣는 방법을 안내한다. 이때는 스크립트 기능이 제한된다는 점도 함께 알린다.
