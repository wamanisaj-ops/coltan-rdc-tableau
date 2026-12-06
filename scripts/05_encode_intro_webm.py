"""
05_encode_intro_webm.py — Copie WebM (VP9 + Opus) de la vidéo d'accueil, docs/intro/coltan_intro.webm.

Le lecteur docs/intro/index.html propose le MP4 (H.264) puis ce WebM : le navigateur intégré de
Tableau Desktop / Tableau Public (Qt WebEngine) ne lit pas le H.264, mais lit le VP9. Sans
ffmpeg, l'encodage passe par Chrome (Playwright) : lecture du MP4 et MediaRecorder sur
video.captureStream(), en temps réel (~10 s). La vidéo est servie en http local : captureStream
refuse une vidéo lue depuis file:// (origine opaque).

Usage : python scripts/05_encode_intro_webm.py   (Google Chrome installé requis pour le H.264)
"""

from __future__ import annotations

import base64
import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "intro" / "coltan_intro.mp4"
OUT = SRC.with_suffix(".webm")

RECORD_JS = """async () => {
  const v = document.querySelector('video');
  await new Promise(r => v.readyState >= 3 ? r() : v.addEventListener('canplaythrough', r, {once: true}));
  const stream = v.captureStream();
  const mime = ['video/webm;codecs=vp9,opus', 'video/webm;codecs=vp9'].find(m => MediaRecorder.isTypeSupported(m));
  const rec = new MediaRecorder(stream, {mimeType: mime, videoBitsPerSecond: 6_000_000});
  const chunks = [];
  rec.ondataavailable = e => e.data.size && chunks.push(e.data);
  const done = new Promise(r => rec.onstop = r);
  v.currentTime = 0;
  rec.start();
  await v.play();
  await new Promise(r => v.addEventListener('ended', r, {once: true}));
  rec.stop();
  await done;
  const buf = await new Blob(chunks, {type: mime}).arrayBuffer();
  let s = ''; const b = new Uint8Array(buf);
  for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode(...b.subarray(i, i + 0x8000));
  return {mime, data: btoa(s)};
}"""


def main() -> None:
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args) -> None:
            pass

    handler = functools.partial(Quiet, directory=str(SRC.parent))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", args=["--autoplay-policy=no-user-gesture-required"])
            page = browser.new_page()
            page.goto(base)   # même origine que la vidéo : captureStream autorisé
            page.set_content(f'<video src="{base}{SRC.name}" preload="auto"></video>')
            res = page.evaluate(RECORD_JS)
            browser.close()
    finally:
        server.shutdown()
    OUT.write_bytes(base64.b64decode(res["data"]))
    print(f"[05] {OUT.relative_to(ROOT).as_posix()} ({OUT.stat().st_size // 1024} Ko, {res['mime']})")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
