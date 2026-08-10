# claude-session-names

여러 개 띄워 둔 Claude Code 세션이 `/list-agents` 에서 전부 똑같이 생긴 이름으로 보이는 문제를 없앤다.
세션 표시 이름을 그 세션의 실제 대화 제목으로 바꿔서, 어느 창인지 목록만 보고 알 수 있게 한다.

```
# 적용 전
claudian-vault-sample-84
claudian-vault-sample-ff
claudian-vault-sample-14

# 적용 후
84 - 결제 웹훅 재시도 설계
ff - 리팩터링 - 도메인 레이어 분리
14 - 배포 스크립트 점검
```

앞의 두 글자는 원래 이름의 접미사다. "84 한테 물어봐줘" 처럼 짧게 지칭하려고 남겨 둔다.

## 무엇을 하는가

Claude Code 는 세션마다 `~/.claude/sessions/<pid>.json` 을 만들고, 그 안의 `name` 을 `/list-agents` 표시와
세션 간 메시지 주소로 쓴다. 기본값은 작업 폴더 이름에서 파생되기 때문에, 같은 폴더에서 여러 세션을 띄우면
전부 비슷해진다.

한편 [Claudian](https://github.com/YishenTu/claudian) 플러그인은 대화마다 제목을 자동 생성해
`<vault>/.claudian/sessions/*.meta.json` 에 저장해 둔다.

이 스크립트는 두 곳을 `sessionId` 로 이어 붙여 이름을 제목으로 바꾼다. 반영은 즉시이고 세션 재시작이 필요 없다.

## 요구사항

- Claude Code 2.1.x 이상 (세션 레지스트리 `~/.claude/sessions/` 를 쓰는 버전)
- Obsidian + Claudian 플러그인 (대화 제목의 원천)
- Python 3.8 이상

Claudian 을 쓰지 않으면 제목 원천이 없어서 동작하지 않는다. 그 경우 `load_titles()` 를 다른 원천으로 바꿔 쓰면 된다.

## 설치

**1. 스크립트를 vault 에 둔다**

```bash
mkdir -p <vault>/.claude/scripts
cp sync-session-names.py <vault>/.claude/scripts/
```

**2. 훅을 등록한다** — `<vault>/.claude/settings.json`

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/scripts/sync-session-names.py\" --quiet",
            "timeout": 5
          }
        ]
      }
    ]
  }
}
```

프롬프트를 보낼 때마다 실행된다. 실행 시간은 0.05초 수준이라 체감되지 않는다.

**3. 확인**

새 세션을 열고 아무 말이나 한 뒤 `/list-agents` 를 실행한다. 수동으로 돌려도 된다.

```bash
python3 <vault>/.claude/scripts/sync-session-names.py
```

## 핸들 규칙

이름을 덮어쓰면 원래 접미사가 사라지므로, 처음 본 시점에 `~/.claude/session-handles.json` 에 적어 둔다.

- CLI 가 붙였던 두 글자 접미사를 그대로 쓴다
- 접미사를 못 본 세션은 `sessionId` 앞 두 글자를 쓴다
- 겹치면 세 글자로 늘린다

## 무엇을 고치는가

건드리는 것은 두 가지뿐이다.

- `~/.claude/sessions/<pid>.json` 의 `name` 과 `nameSource` 필드
- 핸들 기록 파일 `~/.claude/session-handles.json`

대화 내용, 설정, 권한, vault 파일은 읽기만 한다. 제목을 읽을 때도 meta 파일 앞 4KB 만 읽기 때문에,
대화 본문이 수 MB 로 커져도 속도가 변하지 않는다.

## 한계

- 제목이 아직 생성되지 않은 새 대화는 기본 이름 그대로다. 첫 응답 뒤 제목이 붙으면 다음 프롬프트 때 바뀐다
- vault 밖(터미널 등)에서 띄운 세션은 제목 원천이 없어 대상에서 제외된다
- `/list-agents` 의 `[unknown]` 상태 표시는 이 스크립트와 무관하다. Claudian 이 SDK 모드로 CLI 를 띄우면서
  상태를 보고하지 않아서 생기는 값이고, 터미널에서 띄운 세션만 `[idle]` 등으로 나온다
- 세션 간 메시지를 보낼 때 필요한 참조 코드(`[8d5a58]`)는 런타임에만 존재해 디스크에서 알 수 없다.
  이름에 미리 넣을 수 없고, 목록을 조회하는 쪽에서 받아 써야 한다

## 제거

`settings.json` 의 `hooks` 블록을 지우면 된다. 이미 바뀐 이름은 세션을 다시 띄우면 기본값으로 돌아간다.

## 라이선스

MIT
