#!/usr/bin/env python3
"""글(_posts/*.md)에 외부 이미지 주소가 있으면 저장소에 내려받고, 글의 주소를 저장소 경로로 바꾼다.

- 대상: 마크다운 이미지 ![..](https://..), <img src="https://..">, front matter 의 thumbnail/image.
- 코드 블록(``` ... ```)과 인라인 코드 안의 주소는 건드리지 않는다.
- 저장 위치: assets/img/posts/<글 파일 이름>/<파일 이름>
- 이미 받은 파일은 다시 받지 않는다. 표준 라이브러리만 쓴다.
- 글에 ```mermaid 블록이 있으면 front matter 에 mermaid: true 를 넣는다(Chirpy 는 이 값이 있어야 그린다).

사용법: python3 tools/localize_images.py   (배포 워크플로에서도 자동으로 실행된다)
"""
import hashlib, mimetypes, os, pathlib, re, ssl, sys, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif", ".bmp"}
MD_IMG = re.compile(r"(!\[[^\]\n]*\]\()\s*(https?://[^)\s]+)(\s+\"[^\"]*\")?\s*(\))")
HTML_IMG = re.compile(r"(<img\b[^>]*?\bsrc=)([\"'])(https?://[^\"']+)\2", re.I)
FRONT_IMG = re.compile(r"(?m)^((?:thumbnail|image|  path):\s*)(https?://\S+)\s*$")
CODE = re.compile(r"(^```.*?^```[^\n]*$|^~~~.*?^~~~[^\n]*$|`[^`\n]+`)", re.S | re.M)

def ssl_contexts():
    yield ssl.create_default_context()
    # python.org 판 macOS Python 은 인증서가 없을 수 있어 시스템 인증서로 다시 시도한다
    for cafile in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
        if os.path.exists(cafile):
            yield ssl.create_default_context(cafile=cafile)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (blog-image-localize)"})
    err = None
    for attempt, ctx in enumerate(list(ssl_contexts()) * 2):
        try:
            with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
                if "removed" in r.geturl():  # imgur 는 지워진 이미지를 removed.png 로 보낸다
                    return None, None
                return r.read(), r.headers.get_content_type()
        except Exception as e:
            err = e
            if not isinstance(getattr(e, "reason", e), ssl.SSLError):
                time.sleep(1 + attempt % 3)
    print(f"  실패: {url} ({err})", file=sys.stderr)
    return None, None

def file_name(url, ctype):
    path = urllib.parse.urlparse(url).path
    base = os.path.basename(path)
    stem, ext = os.path.splitext(base)
    ext = ext.lower()
    if ext not in IMG_EXT:
        ext = mimetypes.guess_extension(ctype or "") or ".png"
        ext = ".jpg" if ext == ".jpe" else ext
    # 의미 없는 이름(img.png 등)이나 안전하지 않은 이름은 주소 해시로 정한다
    if not re.fullmatch(r"[A-Za-z0-9_-]{4,64}", stem or "") or stem.lower() in {"img", "image", "file", "download"}:
        stem = hashlib.sha1(url.encode()).hexdigest()[:12]
    return stem + ext

def localize(md_path, stats):
    text = md_path.read_text(encoding="utf-8")
    folder = ROOT / "assets" / "img" / "posts" / md_path.stem
    cache = {}

    def local(url):
        if url in cache:
            return cache[url]
        data, ctype = fetch(url)
        if not data:
            stats["failed"] += 1
            cache[url] = None
            return None
        folder.mkdir(parents=True, exist_ok=True)
        name = file_name(url, ctype)
        target = folder / name
        if target.exists() and target.read_bytes() != data:
            name = hashlib.sha1(url.encode()).hexdigest()[:12] + target.suffix
            target = folder / name
        target.write_bytes(data)
        stats["saved"] += 1
        print(f"  저장: {url} -> {target.relative_to(ROOT)}")
        cache[url] = f"/assets/img/posts/{md_path.stem}/{name}"
        return cache[url]

    def rewrite(chunk):
        chunk = MD_IMG.sub(lambda m: (m[1] + (local(m[2]) or m[2]) + (m[3] or "") + m[4]), chunk)
        chunk = HTML_IMG.sub(lambda m: (m[1] + m[2] + (local(m[3]) or m[3]) + m[2]), chunk)
        return chunk

    # front matter
    if text.startswith("---"):
        end = text.find("\n---", 3)
        fm, body = text[: end + 4], text[end + 4 :]
        fm = FRONT_IMG.sub(lambda m: m[1] + (local(m[2]) or m[2]), fm)
    else:
        fm, body = "", text
    parts = CODE.split(body)
    for i in range(0, len(parts), 2):  # 짝수 칸이 코드 밖
        parts[i] = rewrite(parts[i])
    if fm and re.search(r"(?m)^```mermaid\s*$", body) and not re.search(r"(?m)^mermaid:", fm):
        fm = fm[:-4] + "\nmermaid: true\n---"
        stats["mermaid"] += 1
    new = fm + "".join(parts)
    if new != text:
        md_path.write_text(new, encoding="utf-8")
        stats["posts"] += 1

def main():
    stats = {"saved": 0, "failed": 0, "posts": 0, "mermaid": 0}
    for md in sorted((ROOT / "_posts").glob("*.md")):
        localize(md, stats)
    print(f"외부 이미지 {stats['saved']}개 저장, 글 {stats['posts']}개 수정, 실패 {stats['failed']}개, mermaid 켬 {stats['mermaid']}개")
    return 1 if stats["failed"] else 0

if __name__ == "__main__":
    sys.exit(main())
