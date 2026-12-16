#!/usr/bin/env python3
"""Title and text cards for the build film (storyboard session 1).

Renders each card as HTML through headless Chrome at 3840 x 2160 PNG.
One style for all of them: near-black ground, white Avenir Next Condensed,
an orange accent the color of the flame.

    python3 tools/film_cards.py [OUT_DIR] [NASA_JPG]

OUT_DIR defaults to ~/Movies/Tonie Rocket/plasma-cut/media/cards (outside this
repo, beside the FilmCraft project). NASA_JPG is the STS-26 launch photo
EC88-0197-1 from images.nasa.gov (public domain), kept beside the project in
media/nasa/. Card text follows docs/build-video.md; change it there first.
"""
import array
import os
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FILM = Path.home() / "Movies/Tonie Rocket/plasma-cut/media"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else FILM / "cards"
NASA = Path(sys.argv[2]) if len(sys.argv) > 2 else FILM / "nasa/EC88-0197-1.jpg"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
WAV = REPO / "sounds/firmware/launch.wav"

ORANGE = "#ff6b1a"
CSS = f"""
html,body{{margin:0;width:1920px;height:1080px;background:#0b0b0c;overflow:hidden}}
body{{font-family:'Avenir Next Condensed';color:#fff;display:flex;flex-direction:column;
  justify-content:center;padding:0 200px;box-sizing:border-box}}
.big{{font-weight:800;font-size:150px;line-height:1;letter-spacing:4px;text-transform:uppercase}}
.mid{{font-weight:800;font-size:112px;line-height:1.02;letter-spacing:2px;text-transform:uppercase}}
.sub{{font-weight:500;font-size:58px;color:#c9c9c9;margin-top:34px;line-height:1.2}}
.sub b{{color:{ORANGE};font-weight:800}}
.rule{{width:180px;height:10px;background:{ORANGE};margin:44px 0 0}}
.num{{font-weight:800;font-size:64px;color:{ORANGE};letter-spacing:6px;margin-bottom:22px}}
.center{{align-items:center;text-align:center}}
.center .rule{{margin-left:auto;margin-right:auto}}
"""


def page(body, cls=""):
    return f"<!DOCTYPE html><html><head><meta charset=utf-8><style>{CSS}</style></head><body class='{cls}'>{body}</body></html>"


def rule_card(n, head, line):
    return page(f"<div class=num>RULE {n}</div><div class=mid>{head}</div><div class=sub>{line}</div><div class=rule></div>")


def waveform_svg(width=1520, height=360, bars=190):
    with wave.open(str(WAV)) as w:
        rate, frames = w.getframerate(), w.readframes(w.getnframes())
    pcm = array.array("h", frames)
    step = len(pcm) // bars
    peaks = [max(abs(x) for x in pcm[i * step:(i + 1) * step]) for i in range(bars)]
    top = max(peaks) or 1
    dur = len(pcm) / rate
    split = 8.0 / dur  # the STS-131 roar fades in from 8.0 s (sounds/README.md)
    bw = width / bars
    out = []
    for i, p in enumerate(peaks):
        h = max(4, p / top * height)
        col = "#ffffff" if i / bars < split else ORANGE
        out.append(f"<rect x='{i * bw:.1f}' y='{(height - h) / 2:.1f}' width='{bw * 0.62:.1f}' height='{h:.1f}' rx='2' fill='{col}'/>")
    sx = split * width
    labels = (f"<text x='0' y='{height + 70}' fill='#c9c9c9' font-size='40' font-weight='500'>STS-26 · 1988</text>"
              f"<text x='{sx:.0f}' y='{height + 70}' fill='{ORANGE}' font-size='40' font-weight='500'>STS-131 · 2010</text>")
    return (f"<svg width='{width}' height='{height + 90}' viewBox='0 0 {width} {height + 90}' "
            f"style='font-family:Avenir Next Condensed'>{''.join(out)}{labels}</svg>")


CARDS = {
    "R03-title.png": page("<div class=big style='font-size:220px;letter-spacing:10px'>Tonie Rocket</div><div class=rule></div>", "center"),
    "R07-rule1.png": rule_card(1, "Works on its own", "No app. No Wi-Fi. Just plug it in."),
    "R08-rule2.png": rule_card(2, "Safe for a three-year-old", "No sharp edges. Can't come off the wall."),
    "R09-rule3.png": rule_card(3, "Holds everything", "The box and every one of his Tonies."),
    "R38-waveform.png": page(
        f"{waveform_svg()}<div class=sub style='margin-top:60px;font-size:62px;color:#fff;font-style:italic'>"
        "“…Americans return to space as Discovery clears the tower.”</div>", "center"),
    "R58-github.png": page(
        "<div class=mid style='text-transform:none;font-size:92px;white-space:nowrap'>github.com/scottdube/tonie-rocket</div>"
        "<div class=sub>The CAD, the boards, the code and the sound. <b>Free.</b></div><div class=rule></div>"),
    "R39-nasa.png": page(
        f"<img src='{NASA.as_uri()}' style='position:absolute;inset:0;width:1920px;height:1080px;object-fit:cover;object-position:50% 30%'>"
        "<div style='position:absolute;left:48px;bottom:40px;font-weight:500;font-size:30px;color:#fff;"
        "text-shadow:0 0 8px #000,0 0 3px #000'>Discovery, STS-26, 29 September 1988 · Photo: NASA</div>"),
}


def render(name, html, tmp):
    src = Path(tmp) / (name + ".html")
    src.write_text(html)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--user-data-dir={tmp}/profile", "--allow-file-access-from-files",
                    "--force-device-scale-factor=2", "--window-size=1920,1080",
                    f"--screenshot={OUT / name}", src.as_uri()],
                   check=True, capture_output=True, timeout=60)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, html in CARDS.items():
            render(name, html, tmp)
            print(OUT / name)


if __name__ == "__main__":
    main()
