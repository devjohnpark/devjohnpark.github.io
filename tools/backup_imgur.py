#!/usr/bin/env python3
"""글에 쓴 imgur 이미지를 assets/img/imgur/ 에 내려받아 백업한다.

글 본문은 imgur 주소를 그대로 쓰고, 이 백업은 imgur 가 이미지를 지우거나
접속이 막혔을 때 대신 보여 줄 사본이다(_includes/metadata-hook.html 참고).
이미 받은 파일은 다시 받지 않는다. 표준 라이브러리만 쓴다.

사용법: python3 tools/backup_imgur.py
"""
import os, re, ssl, sys, time, urllib.request, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEST = ROOT / "assets" / "img" / "imgur"
PATTERN = re.compile(r"https?://i\.imgur\.com/([A-Za-z0-9]+\.(?:png|jpe?g|gif|webp|svg|mp4))", re.I)

def ssl_contexts():
    yield ssl.create_default_context()
    # python.org 판 macOS Python 은 인증서가 없을 수 있어 시스템 인증서로 한 번 더 시도한다
    for cafile in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
        if os.path.exists(cafile):
            yield ssl.create_default_context(cafile=cafile)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (blog-image-backup)"})
    err = None
    for attempt, ctx in enumerate(list(ssl_contexts()) * 2):
        try:
            with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
                # imgur 는 지워진 이미지에 removed.png 로 돌려보낸다
                if "removed" in r.geturl():
                    return None
                return r.read()
        except Exception as e:
            err = e
            if not isinstance(getattr(e, "reason", e), ssl.SSLError):
                time.sleep(1 + attempt % 3)
    print(f"  실패: {url} ({err})", file=sys.stderr)
    return None

def main():
    names = set()
    for md in sorted((ROOT / "_posts").glob("*.md")):
        names.update(PATTERN.findall(md.read_text(encoding="utf-8")))
    DEST.mkdir(parents=True, exist_ok=True)
    new = failed = 0
    for name in sorted(names):
        path = DEST / name
        if path.exists():
            continue
        data = fetch(f"https://i.imgur.com/{name}")
        if not data:
            failed += 1
            continue
        path.write_bytes(data)
        new += 1
        print(f"  백업: {name}")
    print(f"imgur 이미지 {len(names)}개 중 새로 백업 {new}개, 실패 {failed}개")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
