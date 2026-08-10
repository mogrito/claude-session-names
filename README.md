# claude-session-names

Claude 세션을 여러 개 띄우면 목록에서 어느 것이 무슨 작업인지 구분되지 않습니다.
이 플러그인은 세션 이름을 그 대화의 제목으로 바꿔줍니다.

터미널의 Claude Code, Obsidian 의 [Claudian](https://github.com/YishenTu/claudian) 둘 다 됩니다.

**설치 전**

```
my-project-84
my-project-ff
my-project-14
```

**설치 후**

```
84 - 결제 웹훅 재시도 설계
ff - 리팩터링 - 도메인 레이어 분리
14 - 배포 스크립트 점검
```

앞의 두 글자는 원래 이름에 붙어 있던 번호입니다. "14 번한테" 처럼 짧게 부르시라고 남겨둡니다.

## 왜 만들었나

Claude Code 에 세션끼리 목록을 보고 말을 걸 수 있는 기능이 생겼습니다.
그런데 `/list-agents` 목록에는 폴더 이름에서 만들어진 비슷한 이름만 나열되어, 어느 세션인지 알 수 없었습니다.

## 이런 분께

- Claude 세션을 서너 개씩 띄워두고 작업하는 분
- 세션끼리 작업을 넘길 때 어느 것이 어느 작업인지 헷갈리셨던 분

## 필요한 것

- Claude Code 2.1 이상
- Python 3

Obsidian 과 Claudian 은 없어도 됩니다. 있으면 Claudian 이 지어준 제목을 우선으로 씁니다.

## 설치하기

Claude 대화창에 아래 두 줄을 차례로 입력해주세요.

```
/plugin marketplace add mogrito/claude-session-names
```

```
/plugin install session-names@claude-session-names
```

끝나면 Claude 를 다시 켜주세요. 새로 여는 세션부터 적용됩니다.
Claudian 을 쓰신다면 Obsidian 을 다시 켜주세요.

### 명령이 듣지 않을 때

Claudian 은 창 안에서 Claude 를 띄우는 방식이라 설치 화면이 그냥 넘어가기도 합니다.
그때는 `~/.claude/settings.json` 에 아래 두 항목을 넣어달라고 요청하세요. 같은 이름의 항목이 이미 있으면 그 안에 한 줄만 더하면 됩니다.

```json
{
  "extraKnownMarketplaces": {
    "claude-session-names": {
      "source": { "source": "github", "repo": "mogrito/claude-session-names" }
    }
  },
  "enabledPlugins": {
    "session-names@claude-session-names": true
  }
}
```

저장하고 다시 켜면 됩니다.

## 잘 되고 있는지 확인하기

아무 세션에서나 말을 한 번 걸고 `/list-agents` 를 입력해보세요.

**설치 전** — 이름이 비슷해 구분되지 않습니다.

```
Other Claude sessions (3):
  [unknown]  ·  my-project-14  ·  /Users/me/my-project  ·  started 1h ago
  [unknown]  ·  my-project-ff  ·  /Users/me/my-project  ·  started 2h ago
  [unknown]  ·  my-project-84  ·  /Users/me/my-project  ·  started 3m ago
```

**설치 후** — 이렇게 나오면 정상입니다.

```
Other Claude sessions (3):
  [idle]     ·  14 - 핸드오프 정리  ·  /Users/me/my-project  ·  started 1h ago
  [idle]     ·  ff - 결제 모듈 점검  ·  /Users/me/my-project  ·  started 2h ago
  [unknown]  ·  my-project-84  ·  /Users/me/my-project  ·  started 3m ago
```

한 줄을 뜯어보면 이렇습니다.

- `14` — 세션을 짧게 부르는 번호
- `핸드오프 정리` — 그 세션의 대화 제목
- `started 1h ago` — 세션을 연 지 지난 시간
- `[idle]` — 쉬는 중인지 표시하는 자리

맨 아래처럼 안 바뀐 줄이 섞여도 괜찮습니다. 3분 전에 막 열려 제목이 아직 없는 세션입니다.
그 세션에서 한 번 대화하면 이름이 붙습니다.

## 다른 세션에 일 넘기기

이름이 붙으면 세션끼리 말 걸기가 쉬워집니다. 대화창에 이렇게 부탁하세요.

```
14 번한테 지금 어디까지 했는지 물어봐줘
```

```
ff 에 이 결과 전달하고 이어서 정리해달라고 해줘
```

Claude 가 그 세션으로 메시지를 보내고, 답이 오면 알려줍니다.

## 자주 묻는 것

**이름은 언제 바뀌나요**

메시지를 보낼 때마다 자동으로 맞춰집니다. 따로 실행할 것은 없습니다.

**대화 내용을 밖으로 보내나요**

보내지 않습니다. 전부 이 컴퓨터 안에서 처리합니다. 대화 제목만 읽고 세션 이름만 바꿉니다.

**느려지지 않나요**

한 번에 0.05초 정도입니다. 대화가 길어져도 같습니다. 제목이 든 파일의 필요한 부분만 읽기 때문입니다.

**앞의 두 글자는 무엇인가요**

원래 이름 끝에 붙어 있던 번호입니다. 번호를 못 찾은 세션은 내부 식별자의 앞 두 글자를 씁니다.

**제목은 어디서 오나요**

Claude 가 대화마다 자동으로 지어둔 제목을 씁니다.
Claudian 을 쓰신다면 Claudian 이 지은 제목을 먼저 쓰고, 없을 때 Claude 쪽 제목으로 넘어갑니다.

**`[unknown]` 은 무엇인가요**

세션이 쉬는 중인지 알려주는 자리입니다.
Claudian 세션은 이 값을 보고하지 않아 늘 `[unknown]` 으로 보입니다. 이 플러그인과는 무관합니다.

**윈도우에서도 되나요**

따로 하실 것은 없습니다. 맥은 `python3`, 윈도우는 `py` 로 알아서 갈라 실행합니다.
다만 실제 윈도우 기기에서는 확인하지 못했습니다. 안 되면 [이슈](https://github.com/mogrito/claude-session-names/issues)로 알려주세요.

## 지우기

```
/plugin uninstall session-names@claude-session-names
```

바뀐 이름은 세션을 다시 열면 원래대로 돌아옵니다.

## 플러그인 없이 쓰기

`scripts/sync-session-names.py` 를 `.claude/scripts/` 에 넣고,
`manual-settings.example.json` 내용을 `.claude/settings.json` 에 합치면 됩니다.

## 원리

Claude 는 세션마다 이름표 파일을 만들고 그 이름을 목록에 보여줍니다.
기본 이름이 폴더 이름에서 만들어지기 때문에, 같은 폴더에서 여러 개 열면 다 비슷해집니다.

한편 대화 제목은 따로 저장됩니다. 이 플러그인은 둘을 이어붙여 이름표를 제목으로 바꿉니다.

건드리는 것은 이름표 파일의 이름 항목과, 번호를 기억해두는 작은 기록 파일 하나뿐입니다.

## 라이선스

MIT
