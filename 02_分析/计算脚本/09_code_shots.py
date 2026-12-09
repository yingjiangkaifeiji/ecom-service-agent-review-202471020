# 202471020 冉啟璇
"""把关键代码片段排成深色卡片图，供报告附录使用。

不依赖浏览器：直接用 Pillow 画圆角卡片、行号与等宽字体。
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "04_报告" / "图表"
OUT.mkdir(parents=True, exist_ok=True)

MONO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
CJK_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def load_lines(path: Path, first: int, last: int) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()[first - 1:last]


def canvas_for(lines: list[str], width: int = 1600) -> tuple[Image.Image, ImageDraw.ImageDraw, ImageFont.FreeTypeFont]:
    code_font = ImageFont.truetype(MONO, 21)
    line_h = 27
    top, bottom = 88, 26
    height = top + len(lines) * line_h + bottom
    image = Image.new("RGB", (width, height), (246, 248, 245))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((26, 20, width - 26, height - 18), radius=22, fill=(16, 42, 35))
    return image, draw, code_font


def draw_header(draw: ImageDraw.ImageDraw, width: int, title: str) -> None:
    draw.text((56, 40), title, font=ImageFont.truetype(CJK_BOLD, 20), fill=(231, 242, 236))
    right = "202471020 冉啟璇 · 题目 H"
    f = ImageFont.truetype(CJK, 17)
    tw = draw.textlength(right, font=f)
    draw.text((width - 56 - tw, 43), right, font=f, fill=(169, 200, 186))
    draw.line((56, 78, width - 56, 78), fill=(45, 82, 70), width=1)


def render(path: Path, first: int, last: int, title: str, filename: str) -> None:
    lines = load_lines(path, first, last)
    image, draw, font = canvas_for(lines)
    width = image.width
    draw_header(draw, width, title)
    y = 92
    for no, line in enumerate(lines, start=first):
        draw.text((56, y), f"{no:>3}", font=font, fill=(94, 133, 117))
        draw.text((132, y), line.replace("\t", "    "), font=font, fill=(231, 242, 236))
        y += 27
    image.save(OUT / filename, optimize=True)
    print("saved", filename, image.size)


if __name__ == "__main__":
    render(ROOT / "01_数据" / "清洗脚本" / "01_build_datasets.py", 91, 133,
           "01_build_datasets.py · 去重与双口径 SLA", "代码节选_清洗.png")
    render(ROOT / "03_应用" / "engine_template.js", 165, 213,
           "engine_template.js · 拒答 / 定版 / 检索", "代码节选_引擎.png")
    render(ROOT / "02_分析" / "计算脚本" / "03_build_kb.py", 83, 112,
           "03_build_kb.py · 政策差异与版本裁定卡", "代码节选_知识库.png")
