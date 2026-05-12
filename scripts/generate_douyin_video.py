from __future__ import annotations

import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "assets" / "generated"
OUTPUT_DIR = ROOT / "output"
FONT_PATH = Path("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc")
WIDTH = 1080
HEIGHT = 1920
FPS = 30


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_PATH), size=size)


def gradient_background(image: Image.Image, top: tuple[int, int, int], bottom: tuple[int, int, int]) -> None:
    draw = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        ratio = y / max(HEIGHT - 1, 1)
        color = tuple(int(top[i] * (1 - ratio) + bottom[i] * ratio) for i in range(3))
        draw.line((0, y, WIDTH, y), fill=color)


def add_glow(image: Image.Image, center: tuple[int, int], radius: int, color: tuple[int, int, int], alpha: int) -> None:
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)
    x, y = center
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=(*color, alpha))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=40))
    image.alpha_composite(glow)


def rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int, fill, outline=None, width: int = 1) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text_block(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    font_obj: ImageFont.FreeTypeFont,
    fill,
    max_width: int,
    line_spacing: int = 12,
) -> int:
    x, y = xy
    lines: list[str] = []
    current = ""
    for ch in text:
        candidate = current + ch
        if draw.textlength(candidate, font=font_obj) <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = ch
    if current:
        lines.append(current)

    current_y = y
    for line in lines:
        draw.text((x, current_y), line, font=font_obj, fill=fill)
        bbox = draw.textbbox((x, current_y), line, font=font_obj)
        current_y = bbox[3] + line_spacing
    return current_y


def centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    y: int,
    font_obj: ImageFont.FreeTypeFont,
    fill,
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font_obj)
    x = (WIDTH - (bbox[2] - bbox[0])) // 2
    draw.text((x, y), text, font=font_obj, fill=fill)


def chip(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, bg, fg, size: int = 38) -> None:
    pad_x = 26
    pad_y = 14
    f = font(size)
    bbox = draw.textbbox((0, 0), text, font=f)
    w = bbox[2] - bbox[0] + pad_x * 2
    h = bbox[3] - bbox[1] + pad_y * 2
    rounded(draw, (x, y, x + w, y + h), 24, fill=bg)
    draw.text((x + pad_x, y + pad_y - 4), text, font=f, fill=fg)


def arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], fill, width: int = 8) -> None:
    draw.line((start, end), fill=fill, width=width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    head = 22
    left = (
        end[0] - head * math.cos(angle - math.pi / 6),
        end[1] - head * math.sin(angle - math.pi / 6),
    )
    right = (
        end[0] - head * math.cos(angle + math.pi / 6),
        end[1] - head * math.sin(angle + math.pi / 6),
    )
    draw.polygon([end, left, right], fill=fill)


def make_scene_1(path: Path) -> None:
    image = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    gradient_background(image, (20, 24, 47), (10, 11, 23))
    add_glow(image, (170, 260), 180, (255, 150, 80), 65)
    add_glow(image, (900, 420), 200, (88, 134, 255), 80)
    draw = ImageDraw.Draw(image)

    rounded(draw, (120, 980, 940, 1480), 42, fill=(28, 32, 54, 255), outline=(80, 86, 122, 255), width=4)
    rounded(draw, (220, 870, 760, 1200), 28, fill=(40, 46, 78, 255), outline=(116, 130, 202, 255), width=4)
    rounded(draw, (260, 910, 720, 1160), 20, fill=(14, 18, 34, 255))
    draw.rectangle((320, 1200, 640, 1260), fill=(65, 69, 110, 255))
    draw.rectangle((438, 1260, 522, 1485), fill=(65, 69, 110, 255))
    draw.ellipse((760, 820, 880, 940), fill=(255, 207, 170, 255))
    draw.rectangle((785, 930, 854, 1120), fill=(55, 59, 91, 255))
    draw.polygon([(742, 1080), (890, 1080), (950, 1330), (700, 1330)], fill=(44, 49, 80, 255))
    draw.line((740, 1000, 670, 1090), fill=(255, 207, 170, 255), width=24)
    draw.line((875, 1000, 935, 1088), fill=(255, 207, 170, 255), width=24)
    draw.line((730, 1330, 680, 1540), fill=(44, 49, 80, 255), width=28)
    draw.line((910, 1330, 990, 1540), fill=(44, 49, 80, 255), width=28)

    note_positions = [(110, 760), (170, 660), (845, 1020)]
    note_colors = [(251, 224, 126, 255), (255, 239, 190, 255), (255, 226, 147, 255)]
    for (x, y), color in zip(note_positions, note_colors):
        rounded(draw, (x, y, x + 220, y + 135), 18, fill=color)
        draw.line((x + 26, y + 40, x + 180, y + 40), fill=(120, 92, 30, 255), width=5)
        draw.line((x + 26, y + 72, x + 188, y + 72), fill=(120, 92, 30, 255), width=5)
        draw.line((x + 26, y + 102, x + 148, y + 102), fill=(120, 92, 30, 255), width=5)

    chip(draw, 110, 160, "落地前最担心什么？", (255, 255, 255, 32), (255, 255, 255, 255))
    centered_text(draw, "做小程序 / 网站 / APP", 290, font(74), (255, 255, 255, 255))
    centered_text(draw, "最怕做不完、出错、后续没人接", 395, font(62), (255, 212, 94, 255))
    text_block(
        draw,
        "很多老板不是不想做，而是怕流程一乱，需求越聊越多，最后上线时间一直往后拖。",
        (110, 520),
        font(42),
        (228, 234, 255, 255),
        max_width=860,
        line_spacing=14,
    )

    chip(draw, 136, 1540, "需求反复", (239, 91, 91, 255), (255, 255, 255, 255))
    chip(draw, 380, 1540, "交付拖延", (255, 152, 61, 255), (255, 255, 255, 255))
    chip(draw, 655, 1540, "沟通掉链子", (95, 125, 255, 255), (255, 255, 255, 255))
    centered_text(draw, "前 3 秒先讲痛点，更容易让目标客户停下来", 1760, font(34), (170, 180, 220, 255))
    image.convert("RGB").save(path)


def phone_shell(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int) -> tuple[int, int, int, int]:
    rounded(draw, (x, y, x + w, y + h), 42, fill=(20, 24, 39, 255), outline=(245, 246, 255, 120), width=4)
    rounded(draw, (x + 18, y + 18, x + w - 18, y + h - 18), 32, fill=(248, 250, 255, 255))
    rounded(draw, (x + w // 2 - 85, y + 30, x + w // 2 + 85, y + 55), 10, fill=(24, 28, 40, 255))
    return x + 18, y + 18, x + w - 18, y + h - 18


def make_scene_2(path: Path) -> None:
    image = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    gradient_background(image, (34, 39, 89), (111, 78, 177))
    add_glow(image, (850, 200), 220, (123, 217, 255), 75)
    add_glow(image, (180, 1640), 240, (255, 132, 158), 60)
    draw = ImageDraw.Draw(image)

    chip(draw, 92, 140, "解决方案展示", (255, 255, 255, 34), (255, 255, 255, 255))
    text_block(
        draw,
        "从需求梳理到上线交付，流程尽量走直线。",
        (92, 250),
        font(64),
        (255, 255, 255, 255),
        max_width=880,
        line_spacing=10,
    )
    text_block(
        draw,
        "常见模块：客户点单、后台管理、数据统计、活动配置。",
        (92, 430),
        font(40),
        (222, 229, 255, 255),
        max_width=880,
        line_spacing=12,
    )

    left, top, right, bottom = phone_shell(draw, 88, 650, 360, 920)
    inner_w = right - left
    rounded(draw, (left + 26, top + 54, right - 26, top + 168), 24, fill=(87, 111, 255, 255))
    draw.text((left + 46, top + 82), "茶饮预约点单", font=font(42), fill=(255, 255, 255, 255))
    draw.text((left + 46, top + 126), "下单 / 到店 / 取单更清晰", font=font(28), fill=(236, 240, 255, 255))
    chip(draw, left + 34, top + 214, "热销", (255, 103, 131, 255), (255, 255, 255, 255), size=26)
    chip(draw, left + 152, top + 214, "到店自取", (83, 183, 144, 255), (255, 255, 255, 255), size=26)
    card_y = top + 286
    for idx, title in enumerate(["杨枝甘露", "柠檬轻乳茶", "招牌鲜果茶"]):
        rounded(draw, (left + 24, card_y, right - 24, card_y + 154), 24, fill=(255, 255, 255, 255), outline=(222, 228, 244, 255), width=3)
        rounded(draw, (left + 42, card_y + 24, left + 132, card_y + 114), 18, fill=((255 - idx * 16), (197 + idx * 14), (125 + idx * 25), 255))
        draw.text((left + 154, card_y + 30), title, font=font(34), fill=(31, 37, 60, 255))
        draw.text((left + 154, card_y + 78), "支持规格选择 / 备注", font=font(24), fill=(117, 126, 154, 255))
        draw.text((right - 120, card_y + 54), f"¥{18 + idx * 4}", font=font(34), fill=(31, 37, 60, 255))
        card_y += 176
    rounded(draw, (left + 24, bottom - 138, right - 24, bottom - 44), 28, fill=(33, 40, 78, 255))
    centered_x = left + inner_w // 2 - 80
    draw.text((centered_x, bottom - 115), "立即下单", font=font(40), fill=(255, 255, 255, 255))

    rounded(draw, (500, 744, 982, 1390), 36, fill=(245, 248, 255, 255), outline=(255, 255, 255, 100), width=4)
    rounded(draw, (540, 790, 944, 874), 22, fill=(226, 233, 250, 255))
    draw.text((568, 815), "后台概览", font=font(44), fill=(33, 39, 70, 255))
    draw.text((810, 816), "今日订单 128", font=font(30), fill=(109, 118, 150, 255))
    stat_titles = [("待处理", "12"), ("已完成", "96"), ("复购", "31%"), ("活动中", "4")]
    sx = 538
    sy = 910
    for i, (title, value) in enumerate(stat_titles):
        col = i % 2
        row = i // 2
        x = sx + col * 206
        y = sy + row * 158
        rounded(draw, (x, y, x + 176, y + 126), 24, fill=(255, 255, 255, 255))
        draw.text((x + 22, y + 20), title, font=font(28), fill=(117, 126, 154, 255))
        draw.text((x + 22, y + 58), value, font=font(42), fill=(34, 42, 77, 255))
    chart_base = 1210
    draw.line((560, chart_base, 930, chart_base), fill=(205, 213, 232, 255), width=4)
    bars = [110, 160, 210, 170, 260, 230]
    for idx, val in enumerate(bars):
        x = 582 + idx * 56
        rounded(draw, (x, chart_base - val, x + 34, chart_base), 14, fill=(100, 125 + idx * 8, 255, 255))
    draw.line((560, 1260, 930, 1170), fill=(255, 108, 131, 255), width=8)
    chip(draw, 555, 1318, "订单流转", (99, 127, 255, 255), (255, 255, 255, 255), size=26)
    chip(draw, 706, 1318, "数据统计", (63, 180, 150, 255), (255, 255, 255, 255), size=26)
    chip(draw, 856, 1318, "活动管理", (255, 148, 75, 255), (255, 255, 255, 255), size=26)

    arrow(draw, (458, 998), (500, 998), (255, 230, 119, 255), width=8)
    arrow(draw, (458, 1180), (500, 1106), (255, 230, 119, 255), width=8)
    draw.text((485, 930), "后台处理", font=font(30), fill=(255, 240, 177, 255))
    draw.text((420, 1118), "订单同步", font=font(30), fill=(255, 240, 177, 255))
    centered_text(draw, "画面尽量直观：截图感界面 + 箭头标注 + 大字说明", 1756, font(34), (227, 231, 255, 255))
    image.convert("RGB").save(path)


def make_scene_3(path: Path) -> None:
    image = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    gradient_background(image, (16, 80, 92), (20, 29, 50))
    add_glow(image, (860, 240), 220, (92, 214, 181), 70)
    add_glow(image, (180, 1450), 260, (59, 147, 255), 65)
    draw = ImageDraw.Draw(image)

    chip(draw, 92, 140, "案例演示", (255, 255, 255, 34), (255, 255, 255, 255))
    text_block(
        draw,
        "演示案例：茶饮店预约点单系统",
        (92, 250),
        font(64),
        (255, 255, 255, 255),
        max_width=860,
    )
    text_block(
        draw,
        "用虚构案例展示实际可交付的页面结构，避免夸大和虚假背书。",
        (92, 420),
        font(38),
        (212, 240, 236, 255),
        max_width=870,
        line_spacing=12,
    )

    rounded(draw, (84, 620, 996, 1555), 42, fill=(242, 248, 247, 255))
    rounded(draw, (120, 660, 520, 1475), 34, fill=(255, 255, 255, 255))
    draw.text((150, 706), "用户端页面", font=font(46), fill=(28, 41, 55, 255))
    rounded(draw, (150, 782, 490, 924), 30, fill=(57, 196, 173, 255))
    draw.text((178, 818), "扫码 / 预约 / 到店取单", font=font(34), fill=(255, 255, 255, 255))
    draw.text((178, 868), "减少高峰期重复确认", font=font(28), fill=(230, 255, 249, 255))
    item_y = 970
    for title, desc, accent in [
        ("门店信息", "营业时间、地址、联系电话", (107, 154, 255, 255)),
        ("商品列表", "分类展示、规格选择、备注", (92, 196, 181, 255)),
        ("订单页", "制作中 / 待取单 / 已完成", (255, 167, 80, 255)),
    ]:
        rounded(draw, (148, item_y, 488, item_y + 132), 24, fill=(245, 248, 255, 255))
        rounded(draw, (168, item_y + 26, 188, item_y + 106), 10, fill=accent)
        draw.text((208, item_y + 24), title, font=font(34), fill=(28, 41, 55, 255))
        draw.text((208, item_y + 72), desc, font=font(24), fill=(118, 129, 148, 255))
        item_y += 152

    rounded(draw, (558, 660, 958, 1475), 34, fill=(249, 251, 255, 255))
    draw.text((588, 706), "管理后台", font=font(46), fill=(28, 41, 55, 255))
    metric_positions = [(588, 804), (774, 804), (588, 988), (774, 988)]
    metrics = [("今日订单", "128"), ("待处理", "12"), ("复购提醒", "36"), ("活动配置", "4")]
    for (mx, my), (title, value) in zip(metric_positions, metrics):
        rounded(draw, (mx, my, mx + 154, my + 140), 24, fill=(255, 255, 255, 255))
        draw.text((mx + 18, my + 24), title, font=font(26), fill=(112, 123, 146, 255))
        draw.text((mx + 18, my + 66), value, font=font(42), fill=(29, 41, 60, 255))
    draw.line((592, 1228, 930, 1228), fill=(220, 228, 238, 255), width=4)
    curve_points = [(606, 1188), (676, 1128), (736, 1152), (806, 1082), (872, 1118), (926, 1048)]
    draw.line(curve_points, fill=(64, 141, 255, 255), width=8)
    for px, py in curve_points:
        draw.ellipse((px - 8, py - 8, px + 8, py + 8), fill=(64, 141, 255, 255))
    draw.text((592, 1260), "活动配置、订单状态、数据汇总一屏可看", font=font(28), fill=(101, 113, 136, 255))

    chip(draw, 118, 1608, "更清晰", (56, 176, 150, 255), (255, 255, 255, 255))
    chip(draw, 314, 1608, "少重复确认", (82, 130, 255, 255), (255, 255, 255, 255))
    chip(draw, 606, 1608, "方便看汇总", (255, 151, 79, 255), (255, 255, 255, 255))
    centered_text(draw, "如果你后面有真实作品，把这里替换成录屏会更强", 1756, font(34), (204, 231, 225, 255))
    image.convert("RGB").save(path)


def make_scene_4(path: Path) -> None:
    image = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 255))
    gradient_background(image, (31, 40, 84), (9, 17, 35))
    add_glow(image, (842, 332), 240, (255, 169, 103), 62)
    add_glow(image, (178, 1500), 280, (88, 137, 255), 70)
    draw = ImageDraw.Draw(image)

    rounded(draw, (94, 128, 986, 1788), 52, fill=(255, 255, 255, 18), outline=(255, 255, 255, 56), width=3)
    chip(draw, 136, 198, "结尾弱引导", (255, 255, 255, 34), (255, 255, 255, 255))
    text_block(
        draw,
        "如果你也在考虑把业务流程线上化，",
        (136, 340),
        font(58),
        (255, 255, 255, 255),
        max_width=800,
        line_spacing=6,
    )
    text_block(
        draw,
        "可以把你的场景发我，先帮你判断值不值得做。",
        (136, 500),
        font(58),
        (255, 223, 132, 255),
        max_width=800,
        line_spacing=6,
    )
    text_block(
        draw,
        "先聊流程，再决定开发，不用一上来就做复杂系统。",
        (136, 690),
        font(38),
        (220, 230, 255, 255),
        max_width=800,
        line_spacing=12,
    )

    draw.ellipse((706, 896, 916, 1106), fill=(255, 214, 182, 255))
    rounded(draw, (654, 1080, 964, 1520), 84, fill=(44, 52, 91, 255))
    rounded(draw, (622, 1232, 998, 1680), 100, fill=(36, 42, 72, 255))
    rounded(draw, (702, 1462, 900, 1596), 26, fill=(20, 24, 39, 255))
    rounded(draw, (594, 1250, 740, 1452), 40, fill=(36, 42, 72, 255))
    rounded(draw, (880, 1250, 1024, 1452), 40, fill=(36, 42, 72, 255))
    rounded(draw, (576, 1418, 700, 1604), 40, fill=(20, 24, 39, 255))
    rounded(draw, (932, 1418, 1054, 1604), 40, fill=(20, 24, 39, 255))
    rounded(draw, (600, 1500, 980, 1728), 28, fill=(27, 32, 55, 255), outline=(95, 111, 172, 255), width=3)
    draw.text((642, 1556), "需求梳理  -  原型确认  -  开发上线", font=font(28), fill=(208, 216, 255, 255))

    chip(draw, 142, 1252, "可先沟通需求", (82, 128, 255, 255), (255, 255, 255, 255))
    chip(draw, 142, 1348, "不夸收益", (57, 183, 150, 255), (255, 255, 255, 255))
    chip(draw, 142, 1444, "不留硬广痕迹", (255, 151, 79, 255), (255, 255, 255, 255))
    centered_text(draw, "抖音发布建议：封面简洁、别堆联系方式、口播像交流别像广告", 1756, font(32), (203, 212, 247, 255))
    image.convert("RGB").save(path)


def build_video(scene_paths: list[Path], output_path: Path) -> None:
    durations = [3, 12, 10, 5]
    cmd = ["ffmpeg", "-y"]
    for duration, scene in zip(durations, scene_paths):
        cmd.extend(["-loop", "1", "-t", str(duration), "-i", str(scene)])
    cmd.extend(["-f", "lavfi", "-t", str(sum(durations)), "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"])

    video_filters = []
    for index, duration in enumerate(durations):
        fade_out = max(duration - 0.35, 0)
        video_filters.append(
            f"[{index}:v]fps={FPS},scale={WIDTH}:{HEIGHT},setsar=1,"
            f"fade=t=in:st=0:d=0.35,fade=t=out:st={fade_out}:d=0.35[v{index}]"
        )
    video_filters.append("[v0][v1][v2][v3]concat=n=4:v=1:a=0[vout]")
    video_filters.append(f"[4:a]atrim=duration={sum(durations)},asetpts=N/SR/TB[aout]")
    cmd.extend(
        [
            "-filter_complex",
            ";".join(video_filters),
            "-map",
            "[vout]",
            "-map",
            "[aout]",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-r",
            str(FPS),
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-movflags",
            "+faststart",
            str(output_path),
        ]
    )
    subprocess.run(cmd, check=True)


def write_notes(path: Path) -> None:
    content = """# 抖音短视频成片说明

## 导出文件
- 成片：`output/douyin_project_pitch.mp4`
- 场景图：`assets/generated/scene1.png` ~ `scene4.png`

## 本次做法
为了尽量降低“营销味”和虚假背书风险，成片里把原文案中容易被理解成真实客户证明的部分，改成了：
- `案例演示`
- `虚构案例展示页面结构`
- `先聊流程，再决定要不要做`

这样更适合冷启动阶段发内容，也更方便你后面把演示案例替换成自己的真实录屏。

## 当前视频口播/字幕版本
1. 做小程序、网站、APP，很多老板最怕的，不是开始做，而是做不完、出错、后续没人接。
2. 我现在做项目，通常会先把流程梳理清楚，再决定页面和功能怎么拆。
3. 常见能做的模块，包括客户点单、后台管理、数据统计、活动配置。
4. 这里放的是一个演示案例：茶饮店预约点单系统，主要给你看页面结构和交付思路。
5. 如果你也在考虑把业务流程线上化，可以把场景发我，我先帮你判断值不值得做。

## 发布时的避坑建议
- 不要在画面里堆满微信号、手机号、二维码。
- 不要写“保证涨单”“稳赚”“全网最低价”这类绝对化表达。
- 如果后面有真实案例，优先替换第 15-25 秒的演示画面。
- 首条文案建议写得像聊天，不要像硬广。
"""
    path.write_text(content, encoding="utf-8")


def main() -> None:
    if not FONT_PATH.exists():
        raise FileNotFoundError(f"Missing Chinese font at {FONT_PATH}")

    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    scene_paths = [
        ASSET_DIR / "scene1.png",
        ASSET_DIR / "scene2.png",
        ASSET_DIR / "scene3.png",
        ASSET_DIR / "scene4.png",
    ]

    make_scene_1(scene_paths[0])
    make_scene_2(scene_paths[1])
    make_scene_3(scene_paths[2])
    make_scene_4(scene_paths[3])
    build_video(scene_paths, OUTPUT_DIR / "douyin_project_pitch.mp4")
    write_notes(OUTPUT_DIR / "douyin_video_notes.md")


if __name__ == "__main__":
    main()
