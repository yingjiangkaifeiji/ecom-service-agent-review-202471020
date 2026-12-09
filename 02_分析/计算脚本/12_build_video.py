# 202471020 冉啟璇
"""生成 3—5 分钟演示视频：6 张幻灯片 + 3 段旁白。"""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "05_演示"
SLIDES = OUT / "幻灯片"
AUDIO = OUT / "音频"
VIDEO = OUT / "视频"
for d in (SLIDES, VIDEO):
    d.mkdir(parents=True, exist_ok=True)

W, H = 1600, 900
CREAM = (247, 248, 244)
GREEN = (18, 63, 53)
DARK = (25, 40, 35)
MUTED = (95, 110, 102)
WHITE = (255, 255, 255)
ORANGE = (217, 154, 78)
CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
CJK_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def f(size: int, bold: bool = False):
    return ImageFont.truetype(CJK_B if bold else CJK, size)


def wrap(draw, text, font, max_width):
    lines, line = [], ""
    for ch in text:
        trial = line + ch
        if draw.textlength(trial, font=font) <= max_width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = ch
    if line:
        lines.append(line)
    return lines


def base(title: str, kicker: str = "题目 H｜电商客服智能体与差评归因助手"):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 12), fill=ORANGE)
    d.text((70, 42), title, font=f(44, True), fill=GREEN)
    d.text((72, 104), kicker, font=f(22), fill=MUTED)
    d.line((70, 140, W - 70, 140), fill=(210, 222, 214), width=2)
    d.text((70, H - 48), "202471020 冉啟璇｜24 级电商（商务智能方向）班", font=f(18), fill=MUTED)
    d.text((W - 220, H - 48), "课程作业演示", font=f(18), fill=MUTED)
    return img, d


def fit(path: Path, box_w: int, box_h: int) -> Image.Image:
    im = Image.open(path).convert("RGB")
    im.thumbnail((box_w, box_h), Image.LANCZOS)
    return im


def paste_card(img, im, x, y, pad=12):
    w, h = im.size
    card = Image.new("RGB", (w + pad * 2, h + pad * 2), WHITE)
    card.paste(im, (pad, pad))
    img.paste(card, (x, y))


def slide1():
    img = Image.new("RGB", (W, H), GREEN)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 12), fill=ORANGE)
    d.text((86, 100), "题目 H", font=f(34, True), fill=(169, 200, 186))
    title = "电商客服智能体与差评归因助手"
    for i, line in enumerate(["电商客服智能体", "与差评归因助手"]):
        d.text((86, 165 + i * 92), line, font=f(78, True), fill=WHITE)
    d.text((90, 370), "差评主矛盾不是质量，而是服务与履约。", font=f(34), fill=(214, 232, 221))
    d.text((90, 425), "助手首先要会定版、会拒答、会引用原文。", font=f(34), fill=(214, 232, 221))
    d.rounded_rectangle((90, 540, 1510, 740), radius=24, fill=(31, 79, 67))
    d.text((130, 575), "48.09%", font=f(82, True), fill=(232, 183, 110))
    d.text((440, 590), "服务响应 + 履约时效", font=f(38, True), fill=WHITE)
    d.text((440, 650), "705 / 1,466 条差评；质量与破损仅 19.24%", font=f(28), fill=(200, 222, 210))
    d.text((88, 790), "冉啟璇｜202471020｜24 级电商（商务智能方向）班｜指导教师：孙智广", font=f(24), fill=(190, 214, 201))
    img.save(SLIDES / "slide1.png")


def slide2():
    img, d = base("数据体检：先把脏的地方说清楚")
    tiles = [
        ("2,731", "清洗后工单", "原 2,734 行，3 个重复 ID"),
        ("1,466", "主表差评", "3,590 条评价，差评率 40.84%"),
        ("287", "空文本", "其中 118 条是差评"),
        ("624", "反讽", "1—2 星里 505 条"),
    ]
    for i, (num, label, note) in enumerate(tiles):
        x = 70 + (i % 2) * 740
        y = 190 + (i // 2) * 230
        d.rounded_rectangle((x, y, x + 690, y + 185), radius=18, fill=WHITE, outline=(213, 225, 216), width=2)
        d.text((x + 28, y + 22), num, font=f(58, True), fill=GREEN)
        d.text((x + 28, y + 100), label, font=f(28, True), fill=DARK)
        d.text((x + 28, y + 140), note, font=f(20), fill=MUTED)
    d.rounded_rectangle((70, 690, 1530, 790), radius=16, fill=(235, 243, 237))
    d.text((98, 716), "13.37%", font=f(40, True), fill=GREEN)
    d.text((250, 724), "首响超时", font=f(26, True), fill=DARK)
    d.text((470, 724), "71.48%", font=f(40, True), fill=(180, 90, 55))
    d.text((650, 724), "解决超时", font=f(26, True), fill=DARK)
    d.text((860, 728), "两个口径相差 58.11 个百分点，不能混写。", font=f(24), fill=MUTED)
    img.save(SLIDES / "slide2.png")


def slide3():
    img, d = base("差评归因：服务与履约接近一半")
    im = fit(ROOT / "04_报告" / "图表" / "图2_归因对比.png", 1260, 520)
    paste_card(img, im, 160, 175)
    d.rounded_rectangle((70, 735, 1530, 825), radius=16, fill=(235, 243, 237))
    d.text((95, 756), "服务 24.69% + 履约 23.40% = 48.09%", font=f(30, True), fill=GREEN)
    d.text((760, 762), "质量与破损 19.24%，只排第三；12 月质量 36.00% 仅作单月描述。", font=f(21), fill=MUTED)
    img.save(SLIDES / "slide3.png")


def slide4():
    img, d = base("政策版本：先定版，再回答")
    im = fit(ROOT / "04_报告" / "图表" / "图4_政策版本时间轴.png", 1280, 440)
    paste_card(img, im, 150, 175)
    d.text((72, 660), "v1 → v2：9 处实质差异", font=f(30, True), fill=GREEN)
    d.text((72, 708), "退货 7→15 天｜换货 15→30 天｜首响 12→4 小时", font=f(24), fill=DARK)
    d.text((72, 748), "物流门槛 72→48 小时｜赔付 5%→8%｜金卡运费改为单笔≤20 元", font=f(24), fill=DARK)
    d.text((72, 805), "4 张真实工单卡：T01410 / T01408 / T01679 / T01682", font=f(22), fill=MUTED)
    img.save(SLIDES / "slide4.png")


def slide5():
    img, d = base("离线客服助手：拒答 → 定版 → 检索 → 引用")
    im = fit(ROOT / "04_报告" / "图表" / "图6_助手界面.png", 1220, 560)
    paste_card(img, im, 180, 170)
    d.rounded_rectangle((70, 755, 1530, 825), radius=14, fill=(235, 243, 237))
    d.text((95, 774), "回答固定包含【结论】【依据】【版本】【提示】；隐私问题在检索前直接拒答。", font=f(21), fill=GREEN)
    img.save(SLIDES / "slide5.png")


def slide6():
    img, d = base("评测与边界：100% 不是泛化能力")
    im = fit(ROOT / "04_报告" / "图表" / "图5_评测通过率.png", 760, 500)
    paste_card(img, im, 70, 175)
    x = 900
    d.text((x, 195), "设计集 28/28", font=f(34, True), fill=GREEN)
    d.text((x, 242), "与知识库同源，是上限值", font=f(21), fill=MUTED)
    d.text((x, 300), "压力集 6/10 → 10/10", font=f(34, True), fill=(180, 90, 55))
    d.text((x, 347), "首跑失败记录保留", font=f(21), fill=MUTED)
    d.text((x, 405), "盲测 8/8", font=f(34, True), fill=GREEN)
    d.text((x, 452), "只跑最终版，不用盲测调参", font=f(21), fill=MUTED)
    d.rounded_rectangle((880, 535, 1520, 780), radius=16, fill=(235, 243, 237))
    d.text((905, 558), "边界", font=f(26, True), fill=GREEN)
    for i, line in enumerate(["课程模拟数据，文本约 15 种模板", "30 条基准是分层样本，不是随机总体", "12 月只有一个月的增量", "工单没有直播带货渠道，不计算超时率"]):
        d.text((905, 602 + i * 40), "• " + line, font=f(19), fill=DARK)
    img.save(SLIDES / "slide6.png")


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def make_segment(name: str, slides, audio: Path):
    durations = []
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(audio)], text=True).strip())
    # 两张幻灯片按 45%/55% 分配，最后一张吸收全部剩余
    first = round(total * 0.45, 3)
    durations = [first, round(total - first, 3)]
    files = []
    for i, (slide, dur) in enumerate(zip(slides, durations), start=1):
        p = VIDEO / f"{name}_{i}.mp4"
        run(["ffmpeg", "-y", "-loop", "1", "-i", str(slide), "-t", str(dur),
             "-vf", "scale=1600:900,format=yuv420p", "-r", "25", "-an",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", str(p)])
        files.append(p)
    concat = VIDEO / f"{name}_video.txt"
    concat.write_text("\n".join(f"file '{p}'" for p in files), encoding="utf-8")
    silent = VIDEO / f"{name}_silent.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(silent)])
    out = VIDEO / f"{name}.mp4"
    run(["ffmpeg", "-y", "-i", str(silent), "-i", str(audio), "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)])
    return out


if __name__ == "__main__":
    slide1(); slide2(); slide3(); slide4(); slide5(); slide6()
    s1 = make_segment("part1", [SLIDES / "slide1.png", SLIDES / "slide2.png"], AUDIO / "part1.wav")
    s2 = make_segment("part2", [SLIDES / "slide3.png", SLIDES / "slide4.png"], AUDIO / "part2.wav")
    s3 = make_segment("part3", [SLIDES / "slide5.png", SLIDES / "slide6.png"], AUDIO / "part3.wav")
    concat = VIDEO / "all.txt"
    concat.write_text("\n".join(f"file '{p}'" for p in (s1, s2, s3)), encoding="utf-8")
    final = OUT / "202471020-冉啟璇-题目H-演示视频.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(final)])
    print("saved", final)
