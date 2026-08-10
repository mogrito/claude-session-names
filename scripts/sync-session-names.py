#!/usr/bin/env python3
"""
살아있는 Claude 세션의 표시 이름을 "<핸들> - <Claudian 대화 제목>" 으로 맞춘다.

  84 - Implement AWS SMS service
  ff - 하네스 아키텍처 및 스킬.메모리 참조 구조

배경
  - CLI 는 세션마다 `~/.claude/sessions/<pid>.json` 을 만들고 그 안의 `name` 을
    `/list-agents` 표시와 SendMessage 주소로 쓴다. 기본값은 작업폴더에서 파생된
    `claudian-vault-sample-84` 라 어느 창인지 알 수 없다.
  - Claudian 은 `<vault>/.claudian/sessions/*.meta.json` 에 대화 제목을 이미 저장한다.
  - 둘을 sessionId 로 이어 붙이면 이름이 제목이 된다. 반영은 즉시, 재시작 불필요.

핸들
  - CLI 가 원래 붙인 두 글자 접미사(`-84`)를 그대로 쓴다. 이름을 덮어쓰면 사라지므로
    처음 본 시점에 `~/.claude/session-handles.json` 에 적어 둔다.
  - 이미 이름이 바뀌어 접미사를 못 본 세션은 sessionId 앞 두 글자를 쓴다.
  - 겹치면 세 글자로 늘린다.

read-only 가 아니다. 세션 레지스트리의 name/nameSource 두 필드와 핸들 기록 파일만
고쳐 쓴다. 대화 내용.설정.권한은 건드리지 않는다.
"""
import json, os, glob, re, sys

REG = os.path.expanduser("~/.claude/sessions")
HANDLES = os.path.expanduser("~/.claude/session-handles.json")
MAXLEN = 34


def alive(pid):
    """프로세스가 살아 있는지 확인한다.

    윈도우에서는 os.kill(pid, 0) 이 확인이 아니라 TerminateProcess 로 이어져
    대상 프로세스를 실제로 죽인다. 그래서 OS 별로 갈라 놓는다.
    """
    if not isinstance(pid, int) or pid <= 0:
        return False
    if sys.platform == "win32":
        import ctypes
        SYNCHRONIZE = 0x00100000
        h = ctypes.windll.kernel32.OpenProcess(SYNCHRONIZE, False, pid)
        if not h:
            return False
        ctypes.windll.kernel32.CloseHandle(h)
        return True
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True                       # 남의 프로세스여도 살아는 있다
    except OSError:
        return False


def load_json(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def load_titles(vault):
    """vault 의 Claudian meta 에서 sessionId -> 제목 맵. 파일 앞 4KB 만 읽는다."""
    out = {}
    for p in glob.glob(os.path.join(vault, ".claudian/sessions/*.meta.json")):
        try:
            head = open(p, encoding="utf-8", errors="ignore").read(4096)
        except OSError:
            continue
        t = re.search(r'"title"\s*:\s*"(.*?)"', head)
        if not t:
            continue
        title = t.group(1).split("\\n")[0].strip()
        if not title or title == "untitled session":
            continue
        for sid in re.findall(r'"(?:sessionId|providerSessionId)"\s*:\s*"([0-9a-f-]{36})"', head):
            out.setdefault(sid, title)
    return out


def cli_title(sid):
    """Claudian 이 없을 때 쓰는 대체 제목.

    Claude Code 는 대화 기록에 자동 생성 제목을 ai-title 레코드로 남긴다.
    기록 파일이 수 MB 로 커질 수 있으므로 끝부분 256KB 만 읽고 마지막 값을 쓴다.
    """
    hits = glob.glob(os.path.expanduser(f"~/.claude/projects/*/{sid}.jsonl"))
    if not hits:
        return None
    p = hits[0]
    try:
        size = os.path.getsize(p)
        with open(p, "rb") as f:
            f.seek(max(0, size - 262144))
            chunk = f.read().decode("utf-8", "ignore")
    except OSError:
        return None
    found = None
    for m in re.finditer(r'"aiTitle"\s*:\s*"(.*?)"', chunk):
        found = m.group(1)
    return found.strip() if found else None


def pick_handle(d, handles, used):
    """CLI 가 붙였던 접미사를 우선 쓰고, 없으면 sessionId 앞자리로 만든다."""
    sid = d.get("sessionId", "")
    h = handles.get(sid)
    if not h:
        m = re.search(r"-([0-9a-z]{2})$", d.get("name", "")) if d.get("nameSource") == "derived" else None
        h = m.group(1) if m else sid[:2]
        handles[sid] = h
    base, n = h, 3
    while h in used and n <= 8:
        h = sid[:n]
        n += 1
    if h in used:
        h = base + "~"
    used.add(h)
    return h


def clean(title, room):
    t = re.sub(r"\s+", " ", title).strip().replace("[", "(").replace("]", ")")
    return t[:room].rstrip() + ".." if len(t) > room else t


def main():
    entries = []
    for p in glob.glob(os.path.join(REG, "*.json")):
        d = load_json(p, None)
        if d and alive(d.get("pid")):
            entries.append((p, d))
    entries.sort(key=lambda e: e[1].get("startedAt", 0))

    handles = load_json(HANDLES, {})
    before = json.dumps(handles, sort_keys=True)
    cache, used_h, changed = {}, set(), []

    for p, d in entries:
        cwd = d.get("cwd") or ""
        sid = d.get("sessionId", "")
        h = pick_handle(d, handles, used_h)

        # Claudian 제목을 먼저 쓰고, 없으면 Claude Code 자동 제목으로 넘어간다
        title = None
        if os.path.isdir(os.path.join(cwd, ".claudian")):
            if cwd not in cache:
                cache[cwd] = load_titles(cwd)
            title = cache[cwd].get(sid)
        if not title:
            title = cli_title(sid)
        if not title:
            continue                      # 제목 생성 전이면 기본 이름을 그대로 둔다
        new = f"{h} - {clean(title, MAXLEN)}"
        if new == d.get("name"):
            continue
        d["name"], d["nameSource"] = new, "explicit"
        save_json(p, d)
        changed.append(new)

    if json.dumps(handles, sort_keys=True) != before:
        save_json(HANDLES, handles)

    if "--quiet" not in sys.argv:
        for name in changed:
            print(name)
        print(f"{len(changed)}건 변경 / 살아있는 세션 {len(entries)}건")


if __name__ == "__main__":
    main()
