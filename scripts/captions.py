"""Audit a plain UTF-8 SRT and optionally create a separate styled ASS. No automatic rewording."""
import argparse
import re
from pathlib import Path


def ms(t):
    h,m,s,f=map(int,re.split(r"[:,.]",t))
    if m>59 or s>59:
        raise ValueError("非法时间 "+t)
    return (((h*60)+m)*60+s)*1000+f


def ass_time(n):
    h,r=divmod((n+5)//10,360000)
    m,r=divmod(r,6000)
    s,f=divmod(r,100)
    return f"{h}:{m:02}:{s:02}.{f:02}"


def parse(src):
    text=src.read_text(encoding="utf-8-sig").strip()
    tc=r"(\d+:\d{2}:\d{2}[,.]\d{3})"
    for n,block in enumerate(re.split(r"\n[ \t]*\n+",text),1):
        lines=block.splitlines()
        if lines and lines[0].strip().isdigit():
            lines.pop(0)
        times=re.fullmatch(tc+r"\s*-->\s*"+tc,lines[0].strip()) if lines else None
        if not times or len(lines)<2:
            raise ValueError(f"第 {n} 条格式错误")
        start,end=map(ms,times.groups())
        body="\n".join(lines[1:]).strip()
        if end<=start or ass_time(start)==ass_time(end) or not body:
            raise ValueError(f"第 {n} 条空或时长无效")
        yield n,start,end,body


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("srt",type=Path)
    p.add_argument("--out",type=Path)
    p.add_argument("--theme",choices=("arena","light"),default="arena")
    p.add_argument("--keywords",type=Path,help="one literal phrase per line")
    p.add_argument("--max-line",type=int,default=18)
    p.add_argument("--cps",type=float,default=8)
    p.add_argument("--duration",type=float)
    p.add_argument("--margin",type=int,default=42,help="bottom margin in 1080p units")
    p.add_argument("--font",default="Microsoft YaHei")
    p.add_argument("--size",type=int,default=43)
    a=p.parse_args()
    if not (0 <= a.margin < 1000 and 8<=a.size<=180) or re.search(r"[,\r\n]",a.font):
        p.error("字体或边距无效")
    try:
        phrases=a.keywords.read_text(encoding="utf-8-sig").splitlines() if a.keywords else []
        keys=sorted({s.strip() for s in phrases if s.strip()},key=lambda s:(-len(s),s))
        match=re.compile("|".join(map(re.escape,keys))) if keys else None
        cues=list(parse(a.srt))
    except (OSError,ValueError) as e:
        p.error(str(e))
    accent="24ABFF" if a.theme=="arena" else "D4FF94"
    outline="130B04" if a.theme=="arena" else "292115"
    border=2 if a.theme=="arena" else 2.4
    header=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,{a.font},{a.size},&H00FFFFFF,&H000000FF,&H00{outline},&H8C000000,-1,0,0,0,100,100,0,0,1,{border},1,2,90,90,{a.margin},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""
    lines=[header]
    prev=0
    flags=0
    errors=0
    for n,start,end,body in cues:
        notes=[]
        if start<prev or (a.duration is not None and end>round(a.duration*1000)):
            notes.append("重叠、乱序或越界")
            errors+=1
        prev=max(prev,end)
        if re.search(r"[{}\\]|</?[A-Za-z][^>]*>",body):
            notes.append("含标签或转义符，请先处理为纯文本")
            errors+=1
        if len(body.splitlines())>2 or max(map(len,body.splitlines()))>a.max_line:
            notes.append("行长或行数")
        cps=len(re.sub(r"\s","",body))*1000/(end-start)
        if cps>a.cps or end-start<800 or end-start>6500:
            notes.append(f"时长 {(end-start)/1000:.2f}s / {cps:.1f} 字每秒")
        if notes:
            flags+=1
            print(f"#{n} {start/1000:.3f}s "+", ".join(notes))
        if match:
            body=match.sub(lambda m:r"{\1c&H"+accent+"&}"+m[0]+r"{\1c&HFFFFFF&}",body,count=1)
        body=body.replace("\n",r"\N")
        lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Main,,0,0,0,,{body}")
    print(f"{len(cues)} 条，建议复核 {flags} 条，阻断项 {errors}。")
    if errors:
        p.error("请在副本中修复阻断项。")
    if a.out:
        with a.out.open("x",encoding="utf-8-sig",newline="\n") as f:
            f.write("\n".join(lines)+"\n")


if __name__=="__main__":
    main()
