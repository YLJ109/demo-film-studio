"""Render a silent timeline bridge from 2–5 local clips. Requires Playwright, Chrome and FFmpeg."""
import argparse
import base64
import json
import math
from pathlib import Path
import subprocess as sp
import sys


def grab(file, seconds):
    if not math.isfinite(seconds) or seconds<0:
        raise ValueError("取帧时间无效")
    result=sp.check_output(["ffmpeg","-v","error","-nostdin","-ss",str(seconds),"-i",str(file),
         "-frames:v","1","-vf","scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,setsar=1",
         "-f","image2pipe","-c:v","png","pipe:1"])
    if not result:
        raise ValueError(f"{file.name} 在 {seconds}s 无画面")
    return "data:image/png;base64,"+base64.b64encode(result).decode()


def main():
    from playwright.sync_api import sync_playwright
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--channel",default="chrome",help="chrome, msedge, chromium (bundled)")
    p.add_argument("--fps",type=int,default=60,choices=[24,25,30,50,60])
    p.add_argument("--frames",type=int,help="default 2.8 seconds")
    args=p.parse_args()
    cfg=json.loads(args.config.read_text(encoding="utf-8-sig"))
    steps=cfg["steps"]
    n=round(2.8*args.fps) if args.frames is None else args.frames
    if not (2<=len(steps)<=5 and 0<=cfg["from"]<len(steps)-1 and cfg["theme"] in ("light","arena")):
        p.error("需要 2–5 个节点、有效的起始索引和 light 或 arena 主题")
    if n<args.fps or args.out.exists() or args.out.suffix.lower()!=".mp4":
        p.error("需至少一秒及不存在的 MP4 路径")
    for key in ("title","next","brand"):
        if not cfg[key].strip() or len(cfg[key])>32:
            p.error("标题不应为空或超过32字符")
    for step in steps:
        if not step["label"].strip() or len(step["label"])>14:
            p.error("节点名不应为空或超过14字符")
        file=(args.config.parent/step["file"]).resolve(strict=True)
        step["img"]=grab(file,float(step["second"]))
    page_file=Path(__file__).resolve().parents[1]/"assets"/"nodes.html"
    with sync_playwright() as engine:
        kw={} if args.channel=="chromium" else {"channel":args.channel}
        browser=engine.chromium.launch(headless=True,**kw)
        try:
            tab=browser.new_page(viewport={"width":1920,"height":1080})
            tab.set_content(page_file.read_text("utf8"))
            tab.evaluate("cfg=>setup(cfg)",cfg)
            cmd=["ffmpeg","-nostdin","-v","error","-n","-f","image2pipe","-framerate",str(args.fps),
                 "-vcodec","mjpeg","-i","pipe:0","-an","-vf","scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
                 "-c:v","libx264","-crf","15","-preset","veryfast","-colorspace","bt709","-color_trc","bt709",
                 "-color_primaries","bt709","-movflags","+faststart",str(args.out)]
            with sp.Popen(cmd,stdin=sp.PIPE) as enc:
                for i in range(n):
                    frame=tab.evaluate("t=>paint(t)",i/(n-1))
                    enc.stdin.write(base64.b64decode(frame))
                enc.stdin.close()
                if enc.wait():
                    raise RuntimeError("编码失败，保留不完整文件以便定位")
        finally:
            browser.close()
    count=sp.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=nb_frames",
                          "-of","json",str(args.out)],text=True)
    if int(json.loads(count)["streams"][0]["nb_frames"])!=n:
        sys.exit("输出帧数不相符")
    print(f"{n} frames, {n/args.fps:.3f}s, no audio. 请核对第一帧、落点和下一段首帧。")


if __name__=="__main__":
    main()
