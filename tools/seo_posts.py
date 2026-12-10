#!/usr/bin/env python3
"""구글 검색용 정보를 글에 채운다. 배포 워크플로에서 자동으로 실행된다(이미 있는 값은 건드리지 않는다).

- description: 본문 앞부분을 150자 안팎으로 요약해 넣는다(검색 결과 설명문, 구조화 데이터).
- image: 대표 이미지. thumbnail 이 있으면 그것을, 새 글이면 본문 첫 이미지를 쓴다.
         (글 위쪽에 큰 이미지로 보이지 않게 CSS 로 숨긴다. 구글 구조화 데이터와 공유 미리보기에만 쓰인다)
- 이미지 대체 텍스트가 image1 처럼 의미 없거나 비어 있으면 가장 가까운 소제목(없으면 글 제목)으로 바꾼다.

표준 라이브러리만 쓴다. 사용법: python3 tools/seo_posts.py [--new-only]
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FENCE = re.compile(r"^(`{3,}|~{3,})")
MAX = 150


def split(text):
    end = text.find("\n---", 4)
    nl = text.find("\n", end + 4)
    return text[4:end + 1], text[nl + 1:]


def get(fm, key):
    m = re.search(rf"(?m)^{key}[ \t]*:[ \t]*(.*)$", fm)
    if not m:
        return None
    v = m.group(1).strip()
    if v.startswith('"'):
        try:
            return json.loads(v)
        except ValueError:
            pass
    return v.strip("'")


def outside_code(body):
    """(코드 밖인지, 줄) 목록"""
    fence, out = None, []
    for line in body.split("\n"):
        m = FENCE.match(line.strip())
        if m:
            if fence and line.strip().startswith(fence):
                fence = None
            elif not fence:
                fence = m.group(1)
            out.append((False, line))
            continue
        out.append((fence is None, line))
    return out


def plain(md):
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", md)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"`([^`]*)`", r"\1", s)
    s = re.sub(r"(\*\*|__|\*|_|~~)", "", s)
    s = s.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&").replace("\\", "")
    return re.sub(r"\s+", " ", s).strip()


def make_description(body):
    parts = []
    for ok, line in outside_code(body):
        t = line.strip()
        if not ok or not t or t.startswith(("#", "|", ">", "!", "<", "---", "$$")):
            continue
        t = re.sub(r"^([-*+]|\d+\.)\s+", "", t)
        t = plain(t)
        if len(t) < 2:
            continue
        parts.append(t)
        if sum(len(p) for p in parts) >= MAX:
            break
    text = " ".join(parts)
    if len(text) <= MAX:
        return text
    cut = text[:MAX]
    # 문장 끝에서 자를 수 있으면 거기서 자른다
    m = re.search(r"^(.{60,}[.!?다요])\s", cut)
    return (m.group(1) if m else cut.rstrip() + "…").strip()


def fix_alts(body, title):
    heading, lines = title, []
    for ok, line in outside_code(body):
        if ok:
            h = re.match(r"^#{1,6}\s+(.+?)\s*#*$", line)
            if h:
                heading = plain(h.group(1)) or title
            line = re.sub(r"!\[(image\d*|)\]\(",
                          lambda m: "![" + heading.replace("]", "").replace("[", "") + "](", line)
        lines.append(line)
    return "\n".join(lines)


def first_local_image(body):
    for ok, line in outside_code(body):
        if ok:
            m = re.search(r"!\[[^\]]*\]\((/assets/[^)\s]+)", line)
            if m:
                return m.group(1)
    return None


def process(path, new_only):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return False
    fm, body = split(text)
    if new_only and get(fm, "description") is not None:
        return False
    title = get(fm, "title") or path.stem
    add = []
    if get(fm, "description") is None:
        desc = make_description(body)
        if desc:
            add.append(f"description: {json.dumps(desc, ensure_ascii=False)}")
    if get(fm, "image") is None:
        img = get(fm, "thumbnail")
        if not img and new_only:  # 새 글은 티스토리처럼 본문 첫 이미지를 대표 이미지로
            img = first_local_image(body)
            if img:
                add.append(f"thumbnail: {img}")
        if img:
            add.append(f"image: {img}")
    new_body = fix_alts(body, title)
    if not add and new_body == body:
        return False
    path.write_text("---\n" + fm + "\n".join(add) + ("\n" if add else "") + "---\n" + new_body, encoding="utf-8")
    return True


def main():
    new_only = "--new-only" in sys.argv
    n = sum(process(p, new_only) for p in sorted((ROOT / "_posts").glob("*.md")))
    print(f"SEO 정보 채운 글 {n}개")


if __name__ == "__main__":
    main()
