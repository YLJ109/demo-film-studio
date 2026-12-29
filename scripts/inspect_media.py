"""Read-only stream inventory, frame cadence, changing pixels and optional loudness. Python 3.10+."""
import argparse
import hashlib
import json
import math
import shutil
import statistics
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def run(*args):
    p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL)
    if p.returncode:
        raise ValueError(p.stderr.decode("utf8", "replace")[-700:])
    return p.stdout, p.stderr.decode("utf8", "replace")


def rate(x):
    try:
        return round(float(Fraction(str(x))), 4)
    except (ValueError, ZeroDivisionError):
        return None


def window(file, start, seconds, region):
    if not (start >= 0 and math.isfinite(start) and 0 < seconds <= 30):
        raise ValueError("Use a 0–30s sample, with a non-negative start.")
    # Same filter emits timestamps and the small frames. Do not force a constant fps.
    vf = ""
    if region:
        x, y, w, h = region
        if min(x, y) < 0 or min(w, h) < 2:
            raise ValueError("Bad ROI")
        vf = f"crop={w}:{h}:{x}:{y},"
    vf += f"trim=duration={seconds},scale=192:108:flags=area,format=gray,showinfo"
    import re
    data, log = run("ffmpeg", "-nostdin", "-nostats", "-hide_banner", "-loglevel", "info",
                    "-ss", str(start), "-i", file, "-map", "0:v:0", "-an", "-sn",
                    "-vf", vf, "-fps_mode", "passthrough", "-f", "rawvideo", "pipe:1")
    ts = [float(n) for n in re.findall(r"\bpts_time:\s*([+0-9.eE-]+)", log)]
    size = 192*108
    if len(ts) < 2 or len(ts)*size != len(data):
        raise ValueError("Not enough matching samples and timestamps. Check start or video stream.")
    delta = [(b-a)*1000 for a, b in zip(ts, ts[1:])]
    last, runs, same, longest = None, 0, 0, 0
    for i in range(len(ts)):
        now = hashlib.blake2s(memoryview(data)[i*size:(i+1)*size], digest_size=12).digest()
        if now == last:
            runs += 1
            same += 1
        else:
            runs = 0
        longest, last = max(longest, runs), now
    p95 = sorted(delta)[math.ceil(len(delta)*.95)-1]
    return dict(start_s=start, first_pts_s=ts[0], last_pts_s=ts[-1], decoded=len(ts),
                median_gap_ms=round(statistics.median(delta), 3), p95_gap_ms=round(p95, 3),
                max_gap_ms=round(max(delta), 3), non_increasing_pts=sum(d <= 0 for d in delta),
                adjacent_same_luma=same, longest_same_run_frames=longest+1, roi=region,
                note="灰度缩略图相同只供定位。静止页面会重复，光标或噪点也会改变像素。不能据此证明原生帧率。")


def inspect(file, arg):
    file = str(Path(file).resolve(strict=True))
    meta = json.loads(run("ffprobe", "-v", "error", "-show_format", "-show_streams", "-show_chapters",
                          "-of", "json", file)[0])
    streams = meta["streams"]
    videos = [s for s in streams if s["codec_type"] == "video"]
    audio = [s for s in streams if s["codec_type"] == "audio"]
    result = dict(file=Path(file).name, duration_s=rate(meta["format"].get("duration")),
                  chapters=[(rate(c["start_time"]), c.get("tags", {}).get("title", "")) for c in meta.get("chapters", [])])
    keys = ("index codec_name width height sample_aspect_ratio pix_fmt color_space color_range color_transfer "
            "r_frame_rate avg_frame_rate time_base start_time duration nb_frames sample_rate channels").split()
    result["streams"] = [{k:s[k] for k in keys if k in s} for s in videos + audio]
    for s, v in zip(result["streams"], videos):
        s["rotation"] = next((r["rotation"] for r in v.get("side_data_list", []) if "rotation" in r), 0)
    result["warnings"] = [] if audio else ["没有音轨，请核对是否另有同期声"]
    if arg.sample:
        if not videos:
            raise ValueError("Sample needs video.")
        if arg.roi:
            x,y,w,h = arg.roi
            vw,vh = videos[0]["width"],videos[0]["height"]
            if result["streams"][0]["rotation"] % 180:
                vw,vh = vh,vw
            if x+w > vw or y+h > vh:
                raise ValueError("ROI exceeds the displayed source.")
        result["samples"] = [window(file, a, b, arg.roi) for a,b in arg.sample]
    if arg.loudness and audio:
        levels = []
        for i in range(len(audio)):
            log = run("ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-i", file, "-map", f"0:a:{i}",
                      "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-")[1]
            m = json.loads(log[log.rindex("{"):log.rindex("}")+1])
            levels.append(dict(track=i, LUFS_I=m["input_i"], dBTP=m["input_tp"], LRA=m["input_lra"]))
        result["audio_measurements"] = levels
    if arg.decode:
        run("ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", file, "-map", "0:v?", "-map", "0:a?",
            "-f", "null", "-")
        result["full_decode"] = "ok"
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="+")
    p.add_argument("--sample", action="append", type=float, nargs=2, metavar=("START_S","LENGTH_S"))
    p.add_argument("--roi", type=int, nargs=4, metavar=("X","Y","W","H"))
    p.add_argument("--loudness", action="store_true")
    p.add_argument("--decode", action="store_true")
    a = p.parse_args()
    for tool in ["ffprobe"] + (["ffmpeg"] if a.sample or a.loudness or a.decode else []):
        if not shutil.which(tool):
            p.error("Missing "+tool)
    if a.roi and not a.sample:
        p.error("--roi requires --sample")
    errors = False
    for f in a.files:
        try:
            print(json.dumps(inspect(f, a), ensure_ascii=False, indent=2))
        except (OSError,KeyError,ValueError) as e:
            errors = True
            print(f"{f}: {e}", file=sys.stderr)
    return int(errors)


if __name__ == "__main__":
    sys.exit(main())
