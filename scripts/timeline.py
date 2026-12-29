"""Validate a flat picture cut and write chapter metadata. Times are absolute integer frames."""
import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys


def verify(plan, fps, require_files, expected):
    with plan.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    ids, marks, end, prev, cache = set(), [], 0, None, {}
    for n, row in enumerate(rows, 2):
        if None in row or not all(row[k] and row[k].strip() for k in
                ("id","chapter","start","end","case","source","in","out","proof")):
            raise ValueError(f"第{n}行列数或必填值错误")
        item = row["id"]
        a,b,i,j,x = [int(row[k]) for k in ("start","end","in","out","overlap")]
        if item in ids or min(a,i,x)<0 or b<=a or j<=i:
            raise ValueError(f"{item} 编号或区间无效")
        if a != end-x or x >= b-a or (prev and x+prev[1] >= prev[0]) or (not prev and x):
            raise ValueError(f"{item} 存在空隙、重叠未登记或转场过长，应从第{end-x}帧开始")
        speed=Fraction(row.get("speed") or 1)
        if speed <= 0 or abs((b-a)*speed-(j-i))>Fraction(1,2):
            raise ValueError(f"{item} 源时长与成片时长/速度不符，检查代理时基与裁切")
        if require_files:
            src = (plan.parent/row["source"]).resolve(strict=True)
            if src not in cache:
                info = subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
                    "-show_entries","stream=duration","-of","json",str(src)])
                streams = json.loads(info)["streams"]
                if not streams or "duration" not in streams[0]:
                    raise ValueError(f"{item} 无视频流时长，请核对源文件时基")
                cache[src] = Fraction(streams[0]["duration"])
            if j > cache[src]*fps+1:
                raise ValueError(f"{item} 超出素材结尾")
        if not marks or marks[-1][1] != row["chapter"]:
            marks.append((a, row["chapter"]))
        end,prev=b,(b-a,x)
        ids.add(item)
    if not rows or (expected is not None and end!=expected):
        raise ValueError(f"总帧数有误，得到 {end}，目标 {expected}")
    return rows, marks, end


def escape(name):
    if "\n" in name or "\r" in name:
        raise ValueError("章节名不可换行")
    return "".join(("\\" if c in "\\=;#" else "")+c for c in name)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan", type=Path)
    p.add_argument("--fps", default="60", help="60 or 60000/1001")
    p.add_argument("--require-files", action="store_true")
    p.add_argument("--frames",type=int)
    p.add_argument("--meta",type=Path)
    args=p.parse_args()
    try:
        fps=Fraction(args.fps)
        if fps<=0:
            raise ValueError("fps 必须为正")
        rows, marks, end=verify(args.plan,fps,args.require_files,args.frames)
        meta=[";FFMETADATA1"]
        for (a,title),(b,_) in zip(marks,marks[1:]+[(end,"")]):
            meta.extend(["[CHAPTER]",f"TIMEBASE={fps.denominator}/{fps.numerator}",
                        f"START={a}",f"END={b}","title="+escape(title)])
            print(f"{float(a/fps):9.3f}s  {title}")
        if args.meta:
            with args.meta.open("x",encoding="utf8",newline="\n") as f:
                f.write("\n".join(meta)+"\n")
        print(f"{len(rows)} shots, {end} frames, {float(end/fps):.3f}s. 源时长核对 {args.require_files}。跨端编号及画面需人工比对。")
    except (OSError, ValueError, KeyError, ZeroDivisionError,subprocess.CalledProcessError) as e:
        p.error(str(e))


if __name__=="__main__":
    sys.exit(main())
