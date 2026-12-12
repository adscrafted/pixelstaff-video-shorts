#!/usr/bin/env python3
"""Render a web page to a vertical MP4, frame by frame, with a voiceover.

  python3 render_short.py scene.html voice.mp3 out.mp4 [--fps 30] [--size 1080x1920] [--at 1.5,8 (PNG stills only)]

The page sets window.DUR (seconds) and window.seek(t), which draws the moment t and nothing else: no timers, no CSS
animation, no Math.random, so every run gives the same video. seek may return a promise. Standard library only: it
drives Chromium over its debugging pipe and pipes JPEGs into ffmpeg.
"""
import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FFMPEG_AUDIO = ["-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-af", "apad,loudnorm=I=-14:TP=-1.5:LRA=7"]


def chrome_bin():
    for b in (os.environ.get("CHROME_BIN"), "chromium", "google-chrome-stable", "google-chrome"):
        if b and shutil.which(b):
            return shutil.which(b)
    sys.exit("no Chromium found: set CHROME_BIN")


class Page:
    def __init__(self, url, w, h):
        self.tmp = tempfile.mkdtemp(prefix="short-")
        r3, self.w = os.pipe()
        self.r, w4 = os.pipe()

        def fds():                                     # Chromium reads fd 3 and writes fd 4
            a, b = os.dup(r3), os.dup(w4)
            os.dup2(a, 3)
            os.dup2(b, 4)
        self.p = subprocess.Popen(
            [chrome_bin(), "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", "--hide-scrollbars",
             "--allow-file-access-from-files", "--force-device-scale-factor=1", f"--window-size={w},{h}",
             f"--user-data-dir={self.tmp}", "--remote-debugging-pipe", "about:blank"],
            preexec_fn=fds, close_fds=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.close(r3)
        os.close(w4)
        self.buf, self.n, self.sid = b"", 0, None
        t = self.call("Target.createTarget", url="about:blank")["targetId"]
        self.sid = self.call("Target.attachToTarget", targetId=t, flatten=True)["sessionId"]
        self.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
        self.call("Page.enable")
        self.call("Page.navigate", url=url)
        self.js("""new Promise((ok, no) => { const t0 = Date.now(), go = () => (window.seek && window.DUR
            && document.readyState === 'complete') ? document.fonts.ready.then(() => ok(1))
            : Date.now() - t0 > 20000 ? no(new Error('the page never set window.DUR and window.seek')) : setTimeout(go, 50); go(); })""")

    def _read(self):
        while b"\0" not in self.buf:
            d = os.read(self.r, 1 << 20)
            if not d:
                sys.exit("Chromium stopped")
            self.buf += d
        m, self.buf = self.buf.split(b"\0", 1)
        return json.loads(m)

    def call(self, method, **params):
        self.n += 1
        m = {"id": self.n, "method": method, "params": params, **({"sessionId": self.sid} if self.sid else {})}
        os.write(self.w, json.dumps(m).encode() + b"\0")
        while (r := self._read()).get("id") != self.n:
            pass
        if "error" in r:
            sys.exit(f"{method}: {r['error'].get('message')}")
        return r["result"]

    def js(self, expr):
        r = self.call("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        if r.get("exceptionDetails"):
            d = r["exceptionDetails"]
            sys.exit("page error: " + str((d.get("exception") or {}).get("description") or d.get("text")))
        return r["result"].get("value")

    def shot(self, t, fmt="jpeg"):
        self.js(f"Promise.resolve(window.seek({t:.5f})).then(() => 1)")
        q = {"quality": 92} if fmt == "jpeg" else {}
        return base64.b64decode(self.call("Page.captureScreenshot", format=fmt, **q)["data"])

    def close(self):
        self.p.kill()
        self.p.wait()
        shutil.rmtree(self.tmp, ignore_errors=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("scene")
    a.add_argument("audio")
    a.add_argument("out")
    a.add_argument("--fps", type=int, default=30)
    a.add_argument("--size", default="1080x1920")
    a.add_argument("--at", default="")
    o = a.parse_args()
    w, h = map(int, o.size.split("x"))
    pg = Page(Path(o.scene).resolve().as_uri(), w, h)
    try:
        dur = float(pg.js("window.DUR"))
        if not 0 < dur <= 180:
            sys.exit("window.DUR must be between 0 and 180 seconds")
        if o.at:
            for x in o.at.split(","):
                p = Path(o.out).with_suffix("")
                Path(f"{p}-{x}.png").write_bytes(pg.shot(float(x), "png"))
            return
        ff = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(o.fps), "-c:v", "mjpeg", "-i", "-",
             "-i", o.audio, "-map", "0:v", "-map", "1:a", "-t", str(dur), "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "2", *FFMPEG_AUDIO, "-movflags", "+faststart", o.out],
            stdin=subprocess.PIPE)
        for i in range(round(dur * o.fps)):
            ff.stdin.write(pg.shot(i / o.fps))
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg failed")
    finally:
        pg.close()
    print(f"{o.out}: {dur:.1f}s, {Path(o.out).stat().st_size} bytes")


if __name__ == "__main__":
    main()
