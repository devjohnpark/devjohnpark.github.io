#!/usr/bin/env python3
"""새로 올린 글을 Jekyll(Chirpy) 형식으로 정리한다. 배포 워크플로에서 자동으로 실행된다.

글을 쓸 때는 front matter 에 categories, tags 만 적고 본문 첫 제목을 `# 제목` 으로 쓰면 된다.

    ---
    categories: [Database, RDB]
    tags: [index, join]
    ---

    # 조인의 성능 저하 원인

    본문...

이 스크립트가 하는 일 (title 이나 date 가 없거나 파일 이름에 날짜가 없는 글만 손댄다):
- 본문의 첫 `# 제목` 을 title 로 옮기고 본문에서 그 줄을 지운다.
- date 가 없으면 지금 시각(한국 시간)을 넣는다.
- render_with_liquid: false 를 넣는다(코드의 {{ }} 가 깨지지 않게).
- 파일 이름에 날짜가 없으면 `YYYY-MM-DD-제목.md` 로 바꾼다.
- 처음 쓰는 카테고리는 _data/category_tree.yml 에 추가한다(사이드바 트리에 보이게).

표준 라이브러리만 쓴다. 사용법: python3 tools/prepare_posts.py
"""
import json, os, pathlib, re, sys
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTS = ROOT / "_posts"
TREE = ROOT / "_data" / "category_tree.yml"
DATED = re.compile(r"^\d{4}-\d{2}-\d{2}-")
FENCE = re.compile(r"^(`{3,}|~{3,})")


def split_front_matter(text):
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            nl = text.find("\n", end + 4)
            body = text[nl + 1:] if nl != -1 else ""
            return text[4:end + 1], body
    return "", text


def has_key(fm, key):
    return re.search(rf"(?m)^{key}\s*:", fm) is not None


def take_title(body):
    """코드 블록 밖의 첫 `# 제목` 줄을 꺼내고 본문에서 지운다."""
    lines, fence = body.split("\n"), None
    for i, line in enumerate(lines):
        m = FENCE.match(line.strip())
        if m:
            fence = None if fence and line.strip().startswith(fence) else (fence or m.group(1))
            continue
        if fence is None and re.match(r"^#\s+\S", line):
            title = re.sub(r"\s+#+\s*$", "", line[1:].strip())
            del lines[i]
            if i < len(lines) and not lines[i].strip():
                del lines[i]
            return title, "\n".join(lines).lstrip("\n")
    return None, body


def slugify(title):
    s = re.sub(r"[^\w가-힣\s-]", "", title).strip().lower()
    return re.sub(r"[\s_-]+", "-", s)[:60].strip("-") or "post"


def parse_categories(fm):
    m = re.search(r"(?m)^categories[ \t]*:[ \t]*(.*)$", fm)
    if not m:
        return []
    value = m.group(1).strip()
    if value.startswith("["):
        items = value.strip("[]").split(",")
    elif value:
        items = [value]
    else:  # 블록 목록
        items = re.findall(r"^\s+-\s+(.+)$", fm[m.end():].split("\n\n")[0], re.M)
    return [i.strip().strip("'\"") for i in items if i.strip()]


def add_to_tree(cats):
    """처음 보는 카테고리를 _data/category_tree.yml 에 추가한다."""
    if not cats or not TREE.exists():
        return False
    lines = TREE.read_text(encoding="utf-8").rstrip("\n").split("\n")
    parents = {}  # 이름 -> 줄 번호
    for i, l in enumerate(lines):
        m = re.match(r"^- name: (.+)$", l)
        if m:
            parents[m.group(1).strip()] = i
    parent = cats[0]
    child = cats[1] if len(cats) > 1 else None
    changed = False
    if parent not in parents:
        lines.append(f"- name: {parent}")
        parents[parent] = len(lines) - 1
        changed = True
    if child:
        start = parents[parent]
        end = start + 1
        while end < len(lines) and not lines[end].startswith("- name:"):
            end += 1
        block = lines[start + 1:end]
        if f"    - {child}" not in block:
            if "  children:" not in block:
                lines.insert(start + 1, "  children:")
                end += 1
            lines.insert(end, f"    - {child}")
            changed = True
    if changed:
        TREE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return changed


def main():
    now = datetime.now(ZoneInfo("Asia/Seoul"))
    changed = 0
    for path in sorted(POSTS.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        fm, body = split_front_matter(text)
        needs = not has_key(fm, "title") or not has_key(fm, "date") or not DATED.match(path.name)
        if not needs:
            continue

        add = []
        title = None
        if not has_key(fm, "title"):
            title, body = take_title(body)
            if not title:
                title = DATED.sub("", path.stem).replace("-", " ").strip() or "제목 없음"
                print(f"  경고: {path.name} 에 '# 제목' 이 없어 파일 이름을 제목으로 씁니다", file=sys.stderr)
            add.append(f"title: {json.dumps(title, ensure_ascii=False)}")
        else:
            title = json.loads(re.search(r"(?m)^title\s*:\s*(.*)$", fm).group(1).strip()) \
                if re.search(r'(?m)^title\s*:\s*"', fm) else \
                re.search(r"(?m)^title\s*:\s*(.*)$", fm).group(1).strip().strip("'")
        if not has_key(fm, "date"):
            add.append(f"date: {now.strftime('%Y-%m-%d %H:%M:%S %z')}")
        if not has_key(fm, "render_with_liquid"):
            add.append("render_with_liquid: false")

        new_fm = "\n".join(add) + ("\n" if add else "") + fm
        path.write_text(f"---\n{new_fm}---\n\n{body.lstrip(chr(10))}", encoding="utf-8")

        target = path
        if not DATED.match(path.name):
            d = re.search(r"(?m)^date\s*:\s*(\d{4}-\d{2}-\d{2})", new_fm).group(1)
            target = POSTS / f"{d}-{slugify(title)}.md"
            n = 1
            while target.exists():
                target = POSTS / f"{d}-{slugify(title)}-{n}.md"
                n += 1
            path.rename(target)

        if add_to_tree(parse_categories(new_fm)):
            print(f"  카테고리 추가: {parse_categories(new_fm)}")
        print(f"  정리: {path.name} -> {target.name} (제목: {title})")
        changed += 1
    print(f"새 글 {changed}개 정리")
    return 0


if __name__ == "__main__":
    sys.exit(main())
