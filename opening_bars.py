#!/usr/bin/env python3
"""Opening-bars edit: a centre slit opens at constant speed to a full 9:16 frame.

  python3 opening_bars.py clip.mov out.mp4 --text "line one|line two"

Needs ffmpeg and ffprobe. Keeps the clip's own sound unless --audio is given.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

W, H = 1080, 1920
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
        check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clip")
    p.add_argument("out")
    p.add_argument("--text", default="", help='on-screen text; "|" starts a new line')
    p.add_argument("--open", type=float, default=6.0, help="seconds until fully open (default 6)")
    p.add_argument("--start", type=float, default=0, help="where to start in the clip, seconds")
    p.add_argument("--duration", type=float, default=8.6, help="length of the edit, seconds")
    p.add_argument("--audio", help="track to use in place of the clip's sound")
    p.add_argument("--audio-start", type=float, default=0, help="where to start in the track")
    p.add_argument("--text-y", type=float, default=0.27, help="top of text, fraction of height")
    p.add_argument("--size", type=int, default=50, help="font size in pixels")
    p.add_argument("--font", default=FONT)
    p.add_argument("--fps", type=int, default=30, help="use 25 for 50 fps footage")
    a = p.parse_args()

    if os.path.realpath(a.clip) == os.path.realpath(a.out):
        sys.exit("The output would overwrite the clip; choose another name.")
    info = probe(a.clip)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if not video:
        sys.exit("No video stream in the clip.")
    dur = min(a.duration, float(info["format"]["duration"]) - a.start)
    if dur <= 0:
        sys.exit("--start is past the end of the clip.")
    if not 0 < a.open <= dur:
        sys.exit(f"--open must be above 0 and at most the edit's length ({dur:.2f}s).")
    if a.text and not os.path.exists(a.font):
        sys.exit(f"Font not found: {a.font} (choose one with --font)")

    chain = []
    if video.get("color_transfer") in ("arib-std-b67", "smpte2084"):  # phone HDR to SDR
        chain.append("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
                     "tonemap=mobius,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    chain.append(f"scale={W}:{H}:force_original_aspect_ratio=increase,"
                 f"crop={W}:{H},setsar=1,fps={a.fps},format=yuv420p")

    with tempfile.TemporaryDirectory() as tmp:
        texts = []
        for i, line in enumerate(a.text.split("|") if a.text else []):
            path = os.path.join(tmp, f"{i}.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write(line.strip())
            y = round(H * a.text_y + i * a.size * 1.22)
            texts.append(f"drawtext=fontfile='{a.font}':textfile='{path}':expansion=none:"
                         f"fontsize={a.size}:fontcolor=white:borderw=2:bordercolor=black@0.55:"
                         f"x=(w-text_w)/2:y={y}:y_align=font")
        half = H // 2
        move = f"{half}*min(t/{a.open}\\,1)"
        graph = (f"[0:v]{','.join(chain)}[v];"
                 f"color=black:s={W}x{half}:r={a.fps},split[b1][b2];"
                 f"[v][b1]overlay=x=0:y=-{move}:shortest=1[t];"
                 f"[t][b2]overlay=x=0:y={half}+{move}:shortest=1"
                 f"{''.join(',' + t for t in texts)},format=yuv420p[o]")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(a.start), "-i", a.clip]
        if a.audio:
            cmd += ["-ss", str(a.audio_start), "-i", a.audio]
        cmd += ["-filter_complex", graph, "-map", "[o]", "-map", "1:a:0" if a.audio else "0:a:0?",
                "-t", str(dur), "-c:v", "libx264", "-crf", "17", "-preset", "slow",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", a.out]
        subprocess.run(cmd, check=True)
    print(f"{a.out}: {dur:.2f}s, fully open at {a.open:.2f}s")


if __name__ == "__main__":
    main()
