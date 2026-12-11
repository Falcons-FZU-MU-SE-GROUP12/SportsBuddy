#!/usr/bin/env python3
"""把抓到的原始截图合成演示素材：GIF、标注对比图、总览图、PPT 宽屏图。

用法（在 work 目录）：
    python tools/build-assets.py

输入：out/live-flow、out/def10、out/def10-before、out/mock-flow
输出：package/（可直接拷进仓库 docs/demo/）
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# 默认：脚本在 docs/demo/tools/ 下 → 产物写回 docs/demo/，原始截图读 docs/demo/_out/
DEMO_DIR = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("DEMO_OUT") or (DEMO_DIR / "_out")).resolve()
PKG = Path(os.environ.get("DEMO_PKG") or DEMO_DIR).resolve()

FONT_R = r"C:\Windows\Fonts\msyh.ttc"
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"

BG = (23, 26, 32)
CARD = (33, 37, 45)
LINE = (52, 58, 70)
FG = (236, 239, 244)
MUTED = (148, 157, 170)
ACCENT = (255, 106, 61)
OK = (56, 193, 114)
BAD = (238, 74, 74)
INFO = (86, 156, 255)

_font_cache: dict[tuple[int, bool], ImageFont.FreeTypeFont] = {}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(FONT_B if bold else FONT_R, size, index=0)
    return _font_cache[key]


def text_w(draw: ImageDraw.ImageDraw, s: str, f: ImageFont.FreeTypeFont) -> int:
    return int(draw.textlength(s, font=f))


def rounded(draw: ImageDraw.ImageDraw, box, radius: int, fill=None, outline=None, width: int = 1) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def pill(draw: ImageDraw.ImageDraw, xy, label: str, fg, bg=None, size: int = 22) -> tuple[int, int, int, int]:
    """画一个圆角标签，返回它的 bbox。xy 是左上角。"""
    f = font(size, bold=True)
    pad_x, pad_y = 14, 7
    w = text_w(draw, label, f) + pad_x * 2
    h = size + pad_y * 2
    x, y = xy
    bg = bg or (fg[0] // 5, fg[1] // 5, fg[2] // 5)
    rounded(draw, (x, y, x + w, y + h), h // 2, fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), label, font=f, fill=fg)
    return (x, y, x + w, y + h)


def framed(img: Image.Image, caption: str, badge: str | None = None, badge_color=ACCENT) -> Image.Image:
    """给截图加一条底部说明栏，宽度与截图一致。"""
    bar = 62 if img.width >= 600 else 34
    out = Image.new("RGB", (img.width, img.height + bar), BG)
    out.paste(img, (0, 0))
    d = ImageDraw.Draw(out)
    d.line([(0, img.height), (img.width, img.height)], fill=LINE, width=1)
    size = 26 if img.width >= 600 else 15
    f = font(size, bold=True)
    d.text((14, img.height + (bar - size) // 2 - 2), caption, font=f, fill=FG)
    if badge:
        f2 = font(int(size * 0.82), bold=True)
        bw = text_w(d, badge, f2) + 20
        bx = img.width - bw - 12
        by = img.height + (bar - int(size * 0.82) - 12) // 2
        rounded(d, (bx, by, bx + bw, by + int(size * 0.82) + 12), 10, fill=badge_color)
        d.text((bx + 10, by + 3), badge, font=f2, fill=(15, 18, 22))
    return out


def half(img: Image.Image) -> Image.Image:
    return img.resize((img.width // 2, img.height // 2), Image.LANCZOS)


def annotate_box(img: Image.Image, rect: dict, color, label: str, scale: float, above: bool = True,
                 inside: bool = False) -> None:
    """在截图上画一个高亮框 + 说明文字（rect 是 CSS 像素坐标）。"""
    d = ImageDraw.Draw(img)
    x, y = rect["x"] * scale, rect["y"] * scale
    w, h = rect["w"] * scale, rect["h"] * scale
    pad = 6 * scale
    box = (x - pad, y - pad, x + w + pad, y + h + pad)
    rounded(d, box, 12, outline=color, width=max(2, int(3 * scale)))
    if not label:
        return
    f = font(int(15 * scale), bold=True)
    tw = text_w(d, label, f)
    lh = int(24 * scale)
    lw = tw + int(16 * scale)
    lx = max(6, min(x - pad, img.width - lw - 6))
    if inside:
        ly = box[3] - lh - int(10 * scale)
    elif above:
        ly = box[1] - lh - int(8 * scale)
    else:
        ly = box[3] + int(8 * scale)
    if ly < 0:
        ly = box[3] + int(8 * scale)
    if ly + lh > img.height:
        ly = box[1] - lh - int(8 * scale)
    rounded(d, (lx, ly, lx + lw, ly + lh), int(8 * scale), fill=color)
    d.text((lx + int(8 * scale), ly + int(3 * scale)), label, font=f, fill=(15, 18, 22))


def load(p: Path) -> Image.Image:
    return Image.open(p).convert("RGB")


def copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


# ---------------------------------------------------------------- 流程总览/GIF
FLOW_STEPS = [
    ("live-flow/01-discover.png", "① 找局首页：一句话输入 + 最新活动流", "找局"),
    ("live-flow/02-sentence-match.png", "② 一句话找局：识别项目/时间并给出匹配结果", "AI 匹配"),
    ("live-flow/03-activities.png", "③ 活动列表：筛选 / 余位 / 状态标签", "列表"),
    ("live-flow/04-detail.png", "④ 活动详情：时间地点人数费用一屏看完", "详情"),
    ("live-flow/05-join-sheet.png", "⑤ 报名弹层：给发起人留一句话", "报名"),
    ("live-flow/06-joined.png", "⑥ 报名成功：名额与参与状态实时更新", "状态"),
    ("live-flow/07-finished-detail.png", "⑦ 已结束活动：正确显示「已结束」，不再有取消入口", "DEF-10"),
    ("mock-flow/26-review.png", "⑧ 评价同场伙伴：星级 + 标签（离线示意数据）", "评价"),
    ("live-flow/09-my-activities.png", "⑨ 我的局：已报名 / 我发起的分类", "我的局"),
    ("live-flow/10-notifications.png", "⑩ 通知中心：开始提醒一站式", "通知"),
    ("live-flow/11-me.png", "⑪ 我的：信用分、完赛数、常打项目", "我的"),
    ("live-flow/12-user-page.png", "⑫ 个人主页：可信度一目了然", "主页"),
]


def build_flow() -> None:
    dst = PKG / "flow"
    dst.mkdir(parents=True, exist_ok=True)
    frames: list[Image.Image] = []
    for i, (rel, caption, badge) in enumerate(FLOW_STEPS, start=1):
        p = OUT / rel
        if not p.exists():
            raise SystemExit(f"缺少截图 {p}")
        img = load(p)
        copy(p, dst / f"flow-{i:02d}.png")
        badge_color = MUTED if badge in ("评价",) else ACCENT
        f = framed(img, caption, badge, badge_color)
        frames.append(half(f))

    # GIF：每帧 1.4 秒，最后一帧多停 1 秒
    dur = [1400] * (len(frames) - 1) + [2400]
    gif = dst / "flow-full-journey.gif"
    frames[0].save(
        gif,
        save_all=True,
        append_images=frames[1:],
        duration=dur,
        loop=0,
        optimize=True,
        disposal=2,
    )

    # 总览图 4×3
    cols, rows = 4, 3
    cw, ch = frames[0].width, frames[0].height
    gap, margin, header = 18, 28, 150
    sheet = Image.new("RGB", (margin * 2 + cols * cw + (cols - 1) * gap,
                               header + rows * ch + (rows - 1) * gap + margin), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, 34), "SportsBuddy 功能演示总览", font=font(46, bold=True), fill=FG)
    d.text((margin, 96),
           "公网可运行 · 2026-12-11 抓图 · 账号 demo_lisi · 后端 sportmate-backend.fastapicloud.dev",
           font=font(22), fill=MUTED)
    for i, f in enumerate(frames):
        r, c = divmod(i, cols)
        x = margin + c * (cw + gap)
        y = header + r * (ch + gap)
        sheet.paste(f, (x, y))
        d.rectangle((x, y, x + cw - 1, y + ch - 1), outline=LINE)
    sheet.save(dst / "flow-contact-sheet.png")

    print(f"[flow] {len(frames)} 帧 → {gif.name}, flow-contact-sheet.png")


# ---------------------------------------------------------------- DEF-10
def rects(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def build_def10() -> None:
    src_after, src_before = OUT / "def10", OUT / "def10-before"
    dst = PKG / "def10"
    dst.mkdir(parents=True, exist_ok=True)

    before_fin = load(src_before / "before-def10-finished-no-cancel.png")
    after_fin = load(src_after / "def10-finished-no-cancel.png")
    after_up = load(src_after / "def10-upcoming-has-cancel.png")
    sheet = load(src_after / "def10-leave-sheet.png")

    r_before = rects(src_before / "before-def10-finished-no-cancel.rects.json")
    r_after_fin = rects(src_after / "def10-finished-no-cancel.rects.json")
    r_after_up = rects(src_after / "def10-upcoming-has-cancel.rects.json")

    annotated_before = before_fin.copy()
    if r_before.get("leave"):
        annotate_box(annotated_before, r_before["leave"], BAD, "× 已结束还能取消报名", 2.0, above=False)

    annotated_after = after_fin.copy()
    if r_after_fin.get("card"):
        annotate_box(annotated_after, r_after_fin["card"], OK,
                     "√ 已结束：整块没有「取消报名」", 2.0, inside=True)

    annotated_up = after_up.copy()
    if r_after_up.get("leave"):
        annotate_box(annotated_up, r_after_up["leave"], INFO, "√ 未开始仍可取消（未被误伤）", 2.0, above=False)

    # 单张交付（带说明栏）
    framed(annotated_before, "修复前：已结束活动仍渲染「取消报名」", "BEFORE", BAD).save(
        dst / "01-before-finished-has-cancel.png")
    framed(annotated_after, "修复后：已结束活动不再出现取消入口", "AFTER", OK).save(
        dst / "02-after-finished-no-cancel.png")
    framed(annotated_up, "对照：未开始且已报名，仍保留「取消报名」", "CONTROL", INFO).save(
        dst / "03-after-upcoming-has-cancel.png")
    framed(sheet, "取消报名确认弹层（临期会提示扣 2 分）", "SHEET", ACCENT).save(
        dst / "04-leave-confirm-sheet.png")

    # 三联对比图
    pad, gap = 26, 20
    items = [
        (framed(annotated_before, "修复前 · 已结束活动仍有「取消报名」", "1", BAD), BAD),
        (framed(annotated_after, "修复后 · 已结束活动没有入口", "2", OK), OK),
        (framed(annotated_up, "对照 · 未开始仍可取消", "3", INFO), INFO),
    ]
    w = pad * 2 + sum(i[0].width for i in items) + gap * (len(items) - 1)
    h = 132 + max(i[0].height for i in items) + pad
    canvas = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(canvas)
    d.text((pad, 30), "DEF-10 修复前后对比（Issue #39 · 已结束活动仍可取消报名并扣分）",
           font=font(34, bold=True), fill=FG)
    d.text((pad, 82),
           "同一账号 demo_lisi、同一公网后端；修复前为本地回退 guard 复现，修复后为当前 main + 时区补丁",
           font=font(19), fill=MUTED)
    x = pad
    for img, _color in items:
        canvas.paste(img, (x, 132))
        d.rectangle((x, 132, x + img.width - 1, 132 + img.height - 1), outline=LINE)
        x += img.width + gap
    canvas.save(dst / "05-before-after-compare.png")

    # GIF：修复前 → 修复后 → 对照
    frames = [half(i[0]) for i in items]
    frames[0].save(dst / "def10-demo.gif", save_all=True, append_images=frames[1:],
                   duration=[1800, 1800, 2200], loop=0, optimize=True, disposal=2)

    # 断言记录
    for tag, src in (("after", src_after), ("before", src_before)):
        f = src / ("def10-check.json" if tag == "after" else "before-def10-check.json")
        if f.exists():
            copy(f, dst / f"def10-check-{tag}.json")

    print("[def10] 4 张单图 + 对比图 + GIF")


# ---------------------------------------------------------------- PPT 宽屏
def wrap(d: ImageDraw.ImageDraw, text: str, f, width: int) -> list[str]:
    """按像素宽度断行（中文按字断）。"""
    out, line = [], ""
    for ch in text:
        if ch == "\n":
            out.append(line)
            line = ""
            continue
        if text_w(d, line + ch, f) > width and line:
            out.append(line)
            line = ch
        else:
            line += ch
    if line:
        out.append(line)
    return out


def build_slides() -> None:
    dst = PKG / "ppt"
    dst.mkdir(parents=True, exist_ok=True)

    # ---------------- Slide 1：DEF-10 ----------------
    slide = Image.new("RGB", (1600, 900), BG)
    d = ImageDraw.Draw(slide)
    d.rectangle((0, 0, 1600, 6), fill=ACCENT)
    d.text((64, 40), "DEF-10 修复：已结束活动不再出现「取消报名」", font=font(44, bold=True), fill=FG)
    sub = ("Issue #39　前端按状态隐藏入口（activity.js）+ 后端 leave_activity 状态校验（services.py）"
           "+ 4 类回归测试；同一账号、同一公网后端对拍")
    d.text((64, 104), sub, font=font(20), fill=MUTED)

    tw = 300
    th = int(tw * 1688 / 780)
    y = 196
    k = tw / 390.0  # CSS 像素 → 图片像素
    before = load(OUT / "def10-before" / "before-def10-finished-no-cancel.png").resize((tw, th), Image.LANCZOS)
    after = load(OUT / "def10" / "def10-finished-no-cancel.png").resize((tw, th), Image.LANCZOS)
    rb = rects(OUT / "def10-before" / "before-def10-finished-no-cancel.rects.json")
    ra = rects(OUT / "def10" / "def10-finished-no-cancel.rects.json")
    if rb.get("leave"):
        annotate_box(before, rb["leave"], BAD, "× 仍可取消", k, above=False)
    if ra.get("card"):
        annotate_box(after, ra["card"], OK, "√ 无入口", k, inside=True)

    for img, label, color, x in ((before, "修复前", BAD, 64), (after, "修复后", OK, 64 + tw + 36)):
        slide.paste(img, (x, y))
        d.rectangle((x, y, x + tw - 1, y + th - 1), outline=LINE, width=2)
        pill(d, (x, y - 42), label, (15, 18, 22), bg=color, size=22)

    bx = 64 + tw * 2 + 36 + 62
    bw = 1600 - bx - 64
    d.text((bx, y - 4), "验收断言", font=font(26, bold=True), fill=FG)
    items = [
        ("√", "已结束 finished → 不渲染「取消报名」", OK),
        ("√", "已开始 / 进行中 → 不渲染", OK),
        ("√", "未开始且已报名 → 保留入口（对照，没误伤）", OK),
        ("√", "后端 leave_activity 对 finished / 已开始直接拒绝", OK),
    ]
    ly = y + 56
    for mark, text, color in items:
        pill(d, (bx, ly), mark, (15, 18, 22), bg=color, size=18)
        rows = wrap(d, text, font(19), bw - 50)
        d.multiline_text((bx + 44, ly + 1), "\n".join(rows), font=font(19), fill=FG, spacing=6)
        ly += 24 + 26 * len(rows)

    # 高亮：修复过程中发现的时区回归
    ly += 10
    box_h = 190
    rounded(d, (bx - 16, ly - 10, 1600 - 48, ly + box_h), 14, fill=(44, 34, 30), outline=ACCENT, width=1)
    d.text((bx, ly + 4), "! 顺带发现的回归", font=font(20, bold=True), fill=ACCENT)
    note = ("canLeave 里用 new Date(naive UTC) 判断是否已开始，浏览器按本地时区解析，"
            "整整早 8 小时 → 未开始的活动也判成已开始，「取消报名」对所有人都消失。"
            "已改用 hasStarted()，补丁见 docs/demo/patches/。")
    rows = wrap(d, note, font(18), bw - 20)
    d.multiline_text((bx, ly + 40), "\n".join(rows), font=font(18), fill=FG, spacing=7)

    d.text((64, 858), "抓图：2026-12-11 · 390×844 @2x · 公网后端 sportmate-backend.fastapicloud.dev · 账号 demo_lisi",
           font=font(17), fill=MUTED)
    slide.save(dst / "slide-def10.png")

    # ---------------- Slide 2：功能全景 ----------------
    slide = Image.new("RGB", (1600, 900), BG)
    d = ImageDraw.Draw(slide)
    d.rectangle((0, 0, 1600, 6), fill=ACCENT)
    d.text((64, 40), "SportsBuddy Beta：从找局到评价的完整闭环", font=font(44, bold=True), fill=FG)
    d.text((64, 104), "公网可运行 · 手机端 390×844 真机比例抓图（部分界面为离线示意数据）",
           font=font(20), fill=MUTED)

    picks = [
        ("live-flow/02-sentence-match.png", "一句话找局"),
        ("live-flow/03-activities.png", "活动列表"),
        ("live-flow/04-detail.png", "活动详情"),
        ("live-flow/06-joined.png", "报名成功"),
        ("mock-flow/26-review.png", "评价同场伙伴"),
        ("live-flow/10-notifications.png", "通知中心"),
    ]
    cw, gap = 200, 34
    ch = int(cw * 1688 / 780)
    x = (1600 - (len(picks) * cw + (len(picks) - 1) * gap)) // 2
    y = 196
    for rel, label in picks:
        img = load(OUT / rel).resize((cw, ch), Image.LANCZOS)
        slide.paste(img, (x, y))
        d.rectangle((x, y, x + cw - 1, y + ch - 1), outline=LINE)
        f = font(21, bold=True)
        d.text((x + (cw - text_w(d, label, f)) // 2, y + ch + 16), label, font=f, fill=FG)
        x += cw + gap

    d.text((64, 858), "截图来源：out/live-flow（公网后端 + demo_lisi）与 out/mock-flow（离线示意数据），详见 docs/demo/README.md",
           font=font(17), fill=MUTED)
    slide.save(dst / "slide-feature-overview.png")
    print("[ppt] slide-def10.png, slide-feature-overview.png")

# ---------------------------------------------------------------- 离线补拍
def build_mock_extra() -> None:
    src = OUT / "mock-flow"
    dst = PKG / "extra-mock"
    dst.mkdir(parents=True, exist_ok=True)
    captions = {
        "20-checkin": "签到页：4 位签到码 / 定位签到二选一",
        "21-checkin-filled": "输入签到码 5521",
        "22-checked-in": "签到成功：状态与信用分同步更新",
        "23-manage-attendance": "管理活动：记录考勤（勾选实际到场）",
        "24-activity-new": "发起活动：项目、时间、地点、人数",
        "25-ongoing-no-cancel": "进行中活动：同样没有「取消报名」",
    }
    n = 0
    for name, cap in captions.items():
        p = src / f"{name}.png"
        if not p.exists():
            continue
        n += 1
        framed(load(p), cap, "MOCK", MUTED).save(dst / f"mock-{n:02d}-{name[3:]}.png")
    print(f"[extra-mock] {n} 张（离线示意数据，顶部有「离线演示模式」提示条）")


def main() -> None:
    PKG.mkdir(parents=True, exist_ok=True)
    build_flow()
    build_def10()
    build_slides()
    build_mock_extra()
    print(f"\n素材包已生成：{PKG}")


if __name__ == "__main__":
    main()
