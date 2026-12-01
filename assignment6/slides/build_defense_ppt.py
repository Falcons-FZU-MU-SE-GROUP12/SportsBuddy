"""Build the 14-slide Defense Presentation for Falcons (Group 12) SportsBuddy Beta Sprint.

Usage:
    python build_defense_ppt.py
    python build_defense_ppt.py --pytest 115 --verify 205 --e2e 9

Dynamically embeds real PNG charts from ``assignment6/charts/`` and real-backend
screenshots from ``assignment6/evidence/shots/`` with strict aspect-ratio
preservation so images never stretch or overlap text.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SLIDES_DIR = Path(__file__).resolve().parent
ASSIGNMENT6_DIR = SLIDES_DIR.parent
CHARTS_DIR = ASSIGNMENT6_DIR / "charts"
SHOTS_DIR = ASSIGNMENT6_DIR / "evidence" / "shots"
OUTPUT_PPTX = SLIDES_DIR / "Falcons-Beta-Sprint-Defense.pptx"

# ---------------------------------------------------------------------------
# Design Tokens (Sports-Tech Palette)
# ---------------------------------------------------------------------------
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

NAVY = RGBColor(0x0F, 0x29, 0x42)        # #0F2942 Deep Navy
NAVY_MID = RGBColor(0x17, 0x3A, 0x5E)    # #173A5E Card on Navy
NAVY_SOFT = RGBColor(0x21, 0x4B, 0x75)   # #214B75 Subtle border on Navy
BLUE = RGBColor(0x25, 0x63, 0xEB)        # #2563EB Electric Blue
BLUE_SOFT = RGBColor(0xEB, 0xF3, 0xFF)   # #EBF3FF Light Blue tint
ORANGE = RGBColor(0xF9, 0x73, 0x16)      # #F97316 Energetic Orange
ORANGE_SOFT = RGBColor(0xFF, 0xF4, 0xED) # #FFF4ED Light Orange tint
GREEN = RGBColor(0x10, 0xB9, 0x81)       # #10B981 Emerald
GREEN_SOFT = RGBColor(0xEC, 0xFD, 0xF5)  # #ECFDF5 Light Green tint
RED = RGBColor(0xEF, 0x44, 0x44)         # #EF4444 Alert Red
SLATE_BG = RGBColor(0xF8, 0xFA, 0xFC)    # #F8FAFC Soft Slate canvas
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xE2, 0xE8, 0xF0)      # #E2E8F0 Card border
INK = RGBColor(0x1E, 0x29, 0x3B)         # #1E293B Dark Ink
MUTED = RGBColor(0x64, 0x74, 0x8B)       # #64748B Muted Slate
LIGHT_TEXT = RGBColor(0xCB, 0xD5, 0xE1)  # #CBD5E1 Light text on dark bg

FONT_MAIN = "Microsoft YaHei"
FONT_NUM = "Calibri"

TOTAL_SLIDES = 14


# ---------------------------------------------------------------------------
# Low-level Drawing Helpers
# ---------------------------------------------------------------------------
def set_slide_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor,
    line_color: RGBColor | None = None,
    line_width_pt: float = 1.0,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if rounded:
        try:
            shape.adjustments[0] = 0.06
        except Exception:
            pass
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color is not None:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_width_pt)
    else:
        shape.line.fill.background()
    return shape


def add_pill(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    bg_color: RGBColor,
    fg_color: RGBColor = WHITE,
    font_size: float = 10.0,
    bold: bool = True,
):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    try:
        shape.adjustments[0] = 0.45
    except Exception:
        pass
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.fill.background()
    tf = shape.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    run.font.name = FONT_MAIN
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = fg_color
    return shape


def add_textbox(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str = "",
    font_size: float = 13.0,
    color: RGBColor = INK,
    bold: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    font_name: str = FONT_MAIN,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float | None = None,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    if line_spacing is not None:
        p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: Iterable[tuple[str, str] | str],
    font_size: float = 12.0,
    color: RGBColor = INK,
    accent: RGBColor = BLUE,
    space_after: float = 6.0,
    line_spacing: float = 1.2,
):
    """Render clean bullet list; each item is either str or (bold_prefix, body)."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing

        r_dot = p.add_run()
        r_dot.text = "▸ "
        r_dot.font.name = FONT_MAIN
        r_dot.font.size = Pt(font_size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = accent

        if isinstance(item, tuple):
            lead, body = item
            r_lead = p.add_run()
            r_lead.text = lead
            r_lead.font.name = FONT_MAIN
            r_lead.font.size = Pt(font_size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = color

            r_body = p.add_run()
            r_body.text = body
            r_body.font.name = FONT_MAIN
            r_body.font.size = Pt(font_size)
            r_body.font.bold = False
            r_body.font.color.rgb = color
        else:
            r_body = p.add_run()
            r_body.text = item
            r_body.font.name = FONT_MAIN
            r_body.font.size = Pt(font_size)
            r_body.font.color.rgb = color
    return tb


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor = WHITE,
    border_color: RGBColor = BORDER,
    top_bar_color: RGBColor | None = None,
    left_bar_color: RGBColor | None = None,
):
    card = add_rect(
        slide, left, top, width, height, fill_color, border_color, line_width_pt=1.0, rounded=True
    )
    if top_bar_color is not None:
        add_rect(slide, left + 0.08, top, width - 0.16, 0.06, top_bar_color)
    if left_bar_color is not None:
        add_rect(slide, left, top + 0.10, 0.07, height - 0.20, left_bar_color)
    return card


def add_chrome(
    slide,
    slide_num: int,
    section_tag: str,
    title: str,
    subtitle: str,
    tag_color: RGBColor = BLUE,
) -> None:
    """Standard header & footer chrome for content slides (slides 2..13)."""
    set_slide_bg(slide, SLATE_BG)
    # Top accent strip
    add_rect(slide, 0.0, 0.0, 3.2, 0.07, ORANGE)
    add_rect(slide, 3.2, 0.0, 10.133, 0.07, BLUE)

    # Section pill
    pill_w = max(1.9, min(3.8, 0.13 * len(section_tag) + 0.6))
    add_pill(slide, 0.55, 0.22, pill_w, 0.27, section_tag, tag_color, WHITE, font_size=9.5)

    # Title & subtitle
    add_textbox(slide, 0.55, 0.51, 12.2, 0.44, title, font_size=23.0, color=NAVY, bold=True)
    add_textbox(slide, 0.55, 0.95, 12.2, 0.28, subtitle, font_size=11.5, color=MUTED)

    # Footer divider + metadata
    add_rect(slide, 0.55, 7.04, 12.23, 0.015, BORDER)
    add_textbox(
        slide,
        0.55,
        7.09,
        9.5,
        0.28,
        "Falcons (Group 12) · SportsBuddy Beta Sprint Defense (v0.2.0-beta) · EE308FZ",
        font_size=9.5,
        color=MUTED,
    )
    add_textbox(
        slide,
        11.2,
        7.09,
        1.58,
        0.28,
        f"{slide_num:02d} / {TOTAL_SLIDES:02d}",
        font_size=9.5,
        color=BLUE,
        bold=True,
        align=PP_ALIGN.RIGHT,
        font_name=FONT_NUM,
    )


def add_image_fit(
    slide,
    img_path: Path,
    left: float,
    top: float,
    width: float,
    height: float,
    caption: str | None = None,
    embedded_log: list[tuple[str, bool, str]] | None = None,
) -> bool:
    """Place an image inside a styled card frame while preserving exact aspect ratio."""
    add_card(slide, left, top, width, height, WHITE, BORDER)

    caption_h = 0.42 if caption else 0.0
    pad = 0.10
    avail_w = width - 2 * pad
    avail_h = height - 2 * pad - caption_h

    if caption:
        add_rect(slide, left + 0.01, top + height - caption_h, width - 0.02, 0.012, BORDER)
        add_textbox(
            slide,
            left + 0.12,
            top + height - caption_h + 0.05,
            width - 0.24,
            caption_h - 0.08,
            caption,
            font_size=10.5,
            color=NAVY,
            bold=True,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

    if img_path.exists() and img_path.is_file() and img_path.stat().st_size > 0:
        with Image.open(img_path) as im:
            px_w, px_h = im.size
        scale = min(avail_w / px_w, avail_h / px_h)
        draw_w = px_w * scale
        draw_h = px_h * scale
        draw_left = left + pad + (avail_w - draw_w) / 2.0
        draw_top = top + pad + (avail_h - draw_h) / 2.0
        slide.shapes.add_picture(
            str(img_path),
            Inches(draw_left),
            Inches(draw_top),
            width=Inches(draw_w),
            height=Inches(draw_h),
        )
        if embedded_log is not None:
            embedded_log.append((img_path.name, True, f"{px_w}x{px_h}"))
        return True

    # Graceful placeholder when asset has not been generated yet
    add_rect(
        slide,
        left + pad,
        top + pad,
        avail_w,
        avail_h,
        BLUE_SOFT,
        BORDER,
        line_width_pt=1.0,
        rounded=True,
    )
    add_textbox(
        slide,
        left + pad + 0.15,
        top + pad + avail_h * 0.35,
        avail_w - 0.30,
        avail_h * 0.35,
        f"[待嵌入真实截图 / 图表]\n{img_path.name}",
        font_size=11.0,
        color=MUTED,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    if embedded_log is not None:
        embedded_log.append((img_path.name, False, "missing"))
    return False


def style_table_cell(
    cell,
    text: str,
    font_size: float = 10.5,
    bold: bool = False,
    color: RGBColor = INK,
    bg_color: RGBColor | None = None,
    align: PP_ALIGN = PP_ALIGN.LEFT,
) -> None:
    if bg_color is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg_color
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.04)
    cell.margin_bottom = Inches(0.04)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_MAIN
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color


# ---------------------------------------------------------------------------
# Slide Builders (1 .. 14)
# ---------------------------------------------------------------------------
def build_slide_01_cover(prs: Presentation, stats: dict) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY)

    # Geometric sports-tech backdrop accents on right
    add_rect(slide, 8.75, 0.0, 4.583, 7.5, NAVY_MID)
    add_rect(slide, 8.67, 0.0, 0.08, 7.5, ORANGE)
    add_rect(slide, 0.0, 0.0, 13.333, 0.08, BLUE)

    # Left hero zone
    add_pill(
        slide,
        0.75,
        0.85,
        4.95,
        0.36,
        "EE308FZ Software Engineering · Assignment 6",
        BLUE,
        WHITE,
        font_size=11.0,
    )
    add_textbox(
        slide, 0.75, 1.48, 4.30, 0.95, "SportsBuddy", font_size=48.0, color=WHITE, bold=True
    )
    add_pill(slide, 5.20, 1.66, 1.75, 0.42, "v0.2.0-beta", ORANGE, WHITE, font_size=13.0)

    add_textbox(
        slide,
        0.75,
        2.52,
        7.5,
        0.55,
        "高校运动约伴与防爽约平台 · Beta 冲刺答辩汇报",
        font_size=21.0,
        color=WHITE,
        bold=True,
    )
    add_textbox(
        slide,
        0.75,
        3.18,
        7.4,
        0.45,
        "约得到（秒级找局） · 约得好（信用防鸽） · 约得准（智能加权匹配）",
        font_size=14.0,
        color=ORANGE,
        bold=True,
    )

    add_rect(slide, 0.75, 3.92, 6.8, 0.02, NAVY_SOFT)

    meta_items = [
        ("团队名称：", "Falcons（Group 12 · 13 名成员 / 6 个职能组）"),
        ("冲刺周期：", "2026-11-30 ~ 2026-12-13（Beta Sprint）"),
        ("开源仓库：", "github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy"),
        ("团队博客：", "blog.csdn.net/2601_97187573（11 篇 Beta 规范博文）"),
    ]
    add_bullets(
        slide,
        0.75,
        4.18,
        7.5,
        2.4,
        meta_items,
        font_size=12.5,
        color=LIGHT_TEXT,
        accent=ORANGE,
        space_after=10.0,
    )

    # Right KPI showcase panel
    add_textbox(
        slide,
        9.15,
        0.85,
        3.7,
        0.40,
        "BETA SPRINT HIGHLIGHTS",
        font_size=12.0,
        color=ORANGE,
        bold=True,
        font_name=FONT_NUM,
    )

    kpis = [
        ("5 / 5", "Alpha 缺陷全部清零", "DEF-01 ~ DEF-05 闭环回归", GREEN),
        ("23 个", "RESTful 后端接口", "新增提醒 / 运动统计 / 信用流水 / 搜索", BLUE),
        (f"{stats['pytest']} + {stats['verify']}", "自动化测试断言", "后端 pytest + 前端 verify.mjs 全绿", ORANGE),
        ("CI + 1-Click", "工程化交付升级", "GitHub Actions 门禁 + start-beta.cmd", BLUE),
    ]
    y_cursor = 1.42
    for num, label, desc, accent in kpis:
        add_card(slide, 9.15, y_cursor, 3.65, 1.22, NAVY, NAVY_SOFT, left_bar_color=accent)
        add_textbox(
            slide, 9.38, y_cursor + 0.12, 3.25, 0.42, num, font_size=22.0, color=WHITE, bold=True
        )
        add_textbox(
            slide, 9.38, y_cursor + 0.56, 3.25, 0.28, label, font_size=12.0, color=accent, bold=True
        )
        add_textbox(
            slide, 9.38, y_cursor + 0.85, 3.25, 0.28, desc, font_size=10.0, color=LIGHT_TEXT
        )
        y_cursor += 1.40


def build_slide_02_background(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        2,
        "02 · PROJECT VALUE",
        "项目背景与核心价值：重构校园运动约伴体验",
        "瞄准高校学生在群聊约球中的三大高频痛点，以「约得到 / 约得好 / 约得准」构建全链路防爽约平台",
    )

    # Top pain points strip
    pains = [
        ("痛点 1 · 找人难", "微信/QQ 群消息刷屏，时间、校区、人数状态不实时，凑齐一场球耗时久"),
        ("痛点 2 · 易爽约", "口头报名零成本，临场放鸽子无人约束，往往缺一两人导致整局流产"),
        ("痛点 3 · 难匹配", "新手怕被嫌弃、老手怕强度不够，缺乏基于信用与偏好的透明筛选机制"),
    ]
    for i, (head, body) in enumerate(pains):
        x = 0.55 + i * 4.14
        add_card(slide, x, 1.38, 3.94, 1.16, ORANGE_SOFT, BORDER, left_bar_color=ORANGE)
        add_textbox(slide, x + 0.20, 1.48, 3.55, 0.30, head, font_size=13.0, color=NAVY, bold=True)
        add_textbox(slide, x + 0.20, 1.80, 3.55, 0.65, body, font_size=10.8, color=INK)

    # 3 Core Value Pillars
    pillars = [
        (
            "约得到 · 秒级找局",
            "Discover & Search",
            BLUE,
            [
                ("一句话自然语言找局：", "输入「今晚旗山校区篮球，新手友好」直接解析并排序推荐"),
                ("关键词搜索与筛选：", "Beta 新增 ?q= 跨标题/地点/描述/运动检索，修复仅看可报分页"),
                ("站内提醒不遗漏：", "发现页与管理页顶部实时倒计时，一键跳转详情或签到"),
            ],
        ),
        (
            "约得好 · 信用防鸽",
            "Anti-Flake Closed Loop",
            ORANGE,
            [
                ("明确奖惩信用体系：", "初始 80 分，签到 +2、临期取消 -2、爽约 -10，低于 60 分拦截报名"),
                ("全流程审计流水：", "Beta 新增 CreditLog 表，每一笔加减分原因与余额清晰可查"),
                ("双轨签到 + 互评：", "4 位签到码/300m 地理围栏 + 发起人考勤 + 到场者星级互评"),
            ],
        ),
        (
            "约得准 · 智能匹配",
            "Weighted Matching",
            GREEN,
            [
                ("中文时间词理解：", "自动识别今晚/明晚/周末/上下午等时段并换算 UTC 时间窗口"),
                ("靠谱度与偏好加权：", "高信用发起人（≥80 分）与常玩运动项目获得显式推荐加权"),
                ("可解释匹配理由：", "卡片直接标注「高信用发起人」「常玩项目」与中文解释文案"),
            ],
        ),
    ]
    for i, (title, sub, accent, bullets) in enumerate(pillars):
        x = 0.55 + i * 4.14
        add_card(slide, x, 2.74, 3.94, 3.30, WHITE, BORDER, top_bar_color=accent)
        add_textbox(slide, x + 0.20, 2.90, 3.55, 0.34, title, font_size=15.5, color=NAVY, bold=True)
        add_textbox(
            slide, x + 0.20, 3.24, 3.55, 0.26, sub, font_size=10.5, color=accent, bold=True
        )
        add_rect(slide, x + 0.20, 3.54, 3.54, 0.015, BORDER)
        add_bullets(
            slide,
            x + 0.18,
            3.66,
            3.58,
            2.25,
            bullets,
            font_size=11.0,
            color=INK,
            accent=accent,
            space_after=8.0,
            line_spacing=1.18,
        )

    # Bottom scope bar
    add_card(slide, 0.55, 6.22, 12.23, 0.64, NAVY, NAVY)
    add_textbox(
        slide,
        0.78,
        6.35,
        11.8,
        0.38,
        "覆盖场景：福州大学四大校区（旗山 / 铜盘 / 怡山 / 泉港） · 11 类校园热门运动 · 移动端优先（320px–1280px 零依赖响应式前端）",
        font_size=12.0,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )


def build_slide_03_retrospective(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        3,
        "03 · RETROSPECTIVE & LOOP",
        "Alpha 复盘与 Beta 改进闭环：5 项缺陷全部清零",
        "将 Alpha 阶段暴露的并发、规范、契约漂移与 UI 渲染问题逐一闭环，并沉淀为自动化门禁防止复发",
    )

    # Left: DEF-01..DEF-05 Table
    add_textbox(
        slide, 0.55, 1.32, 7.6, 0.32, "Alpha 阶段缺陷台账与 Beta 清零状态", font_size=14.0, color=NAVY, bold=True
    )
    rows_data = [
        ("DEF-01", "高并发报名超员（容量 2 入队 7 人）", "BEGIN IMMEDIATE 写锁 + 唯一约束，race_probe 12 并发 0 超员", "已关闭"),
        ("DEF-02", "ruff 代码规范报错（超长行 E501）", "拆分代码并接入 GitHub Actions CI 强制 ruff 0 错误门禁", "已关闭"),
        ("DEF-03", "登录未持久化 token（真后端阻断）", "login/register 落盘 tokenStore，UI E2E 9/9 验证通过", "已关闭"),
        ("DEF-04", "考勤误将发起人记为到场（人数 3/2）", "考勤逻辑排除发起人，补充回归用例锁定人数与信用分", "已关闭"),
        ("DEF-05", "活动卡片泄漏英文图标键 badminton", "Beta 新增 sportEmoji() 全站映射 + verify.mjs J 段锁定", "Beta 关闭"),
    ]
    tbl_shape = slide.shapes.add_table(6, 4, Inches(0.55), Inches(1.70), Inches(7.70), Inches(5.05))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(0.95)
    tbl.columns[1].width = Inches(2.40)
    tbl.columns[2].width = Inches(3.30)
    tbl.columns[3].width = Inches(1.05)

    headers = ["编号", "问题现象", "根因修复与回归验证", "状态"]
    for c, h in enumerate(headers):
        style_table_cell(
            tbl.cell(0, c), h, font_size=11.0, bold=True, color=WHITE, bg_color=NAVY, align=PP_ALIGN.CENTER
        )
    for r, row in enumerate(rows_data, start=1):
        bg = WHITE if r % 2 == 1 else BLUE_SOFT
        if r == 5:
            bg = ORANGE_SOFT
        style_table_cell(tbl.cell(r, 0), row[0], font_size=10.5, bold=True, color=NAVY, bg_color=bg, align=PP_ALIGN.CENTER)
        style_table_cell(tbl.cell(r, 1), row[1], font_size=10.2, color=INK, bg_color=bg)
        style_table_cell(tbl.cell(r, 2), row[2], font_size=10.2, color=INK, bg_color=bg)
        style_table_cell(
            tbl.cell(r, 3), row[3], font_size=10.2, bold=True, color=GREEN, bg_color=GREEN_SOFT, align=PP_ALIGN.CENTER
        )

    # Right: 3 Process Improvement Cards
    add_textbox(
        slide, 8.50, 1.32, 4.25, 0.32, "三大工程机制升级（防复发）", font_size=14.0, color=NAVY, bold=True
    )
    improvements = [
        (
            "1. 契约可执行化锁定",
            BLUE,
            "输出《SRS 信用分口径对齐说明》，将「初始 80 / 签到 +2 / 临期取消 -2 / 爽约 -10 / <60 拦截」同时写入后端 pytest 与前端 verify.mjs 断言，杜绝口头对齐导致的规则漂移。",
        ),
        (
            "2. CI 自动化质量门禁",
            ORANGE,
            "新增 .github/workflows/ci.yml，在每次 Push 与 PR 自动执行 Python 3.11（ruff + pytest + race_probe）与 Node 20（verify.mjs），把规范与回归前移至合并前。",
        ),
        (
            "3. 真后端优先验收与留证",
            GREEN,
            "消除 Mock 与真后端数据结构差异：所有 Beta 新页面均在 ?mock=0 下完成实测，配合 shot_beta.mjs 自动化产出 9 张高清运行截图与端到端验证报告。",
        ),
    ]
    for i, (head, accent, body) in enumerate(improvements):
        y = 1.70 + i * 1.72
        add_card(slide, 8.50, y, 4.28, 1.56, WHITE, BORDER, left_bar_color=accent)
        add_textbox(slide, 8.72, y + 0.14, 3.88, 0.30, head, font_size=13.0, color=NAVY, bold=True)
        add_textbox(slide, 8.72, y + 0.48, 3.88, 0.98, body, font_size=10.8, color=INK, line_spacing=1.22)


def build_slide_04_architecture(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        4,
        "04 · ARCHITECTURE & API",
        "Beta 系统架构与新增 API 接口总览（v0.2.0-beta）",
        "延续轻量零依赖前端 + FastAPI 分层后端，新增信用审计表与 5 项核心接口能力，共 23 个 REST 接口",
    )

    # Top 3-tier Architecture Flow
    tiers = [
        (
            "前端展示与交互层",
            "src/frontend · ES Modules",
            BLUE,
            [
                "零第三方依赖，320px–1280px 响应式",
                "统一 sportEmoji() 图标与本地时区转换",
                "verify.mjs 自检 + shot_beta.mjs 截图",
            ],
        ),
        (
            "FastAPI 业务与接口层",
            "src/backend · v0.2.0-beta",
            ORANGE,
            [
                "23 个 RESTful API + OpenAPI Swagger",
                "Bearer Token 鉴权 + Pydantic v2 校验",
                "NLP 解析引擎 + 信用分权威重算服务",
            ],
        ),
        (
            "持久化与并发控制层",
            "SQLAlchemy 2.x · SQLite / PG",
            GREEN,
            [
                "6 张核心表（Beta 新增 credit_logs 表）",
                "SQLite BEGIN IMMEDIATE / PG FOR UPDATE",
                "seed_demo.py 幂等演示与历史完赛数据",
            ],
        ),
    ]
    for i, (title, sub, accent, items) in enumerate(tiers):
        x = 0.55 + i * 4.22
        add_card(slide, x, 1.38, 3.80, 2.05, WHITE, BORDER, top_bar_color=accent)
        add_textbox(slide, x + 0.18, 1.50, 3.45, 0.30, title, font_size=14.0, color=NAVY, bold=True)
        add_textbox(slide, x + 0.18, 1.80, 3.45, 0.24, sub, font_size=10.0, color=accent, bold=True)
        add_bullets(
            slide, x + 0.16, 2.10, 3.48, 1.25, items, font_size=10.5, color=INK, accent=accent, space_after=5.0
        )
        if i < 2:
            add_textbox(
                slide,
                x + 3.82,
                2.15,
                0.38,
                0.45,
                "➔",
                font_size=22.0,
                color=NAVY,
                bold=True,
                align=PP_ALIGN.CENTER,
            )

    # Bottom API Table
    add_textbox(
        slide, 0.55, 3.60, 12.2, 0.30, "Beta v0.2.0 新增与核心增强接口清单", font_size=14.0, color=NAVY, bold=True
    )
    api_rows = [
        ("GET /me/credit-logs", "Beta 新增", "返回当前用户信用分变动流水（event_type / delta / score_after / reason / created_at）", "我的页信用流水"),
        ("GET /me/stats", "Beta 新增", "聚合发起数、参与数、完赛数、爽约数、到场率(%)、评价均分、项目分布与待办提醒数", "我的页运动统计"),
        ("GET /reminders", "前端接入", "返回当前用户即将开始的活动列表与实时倒计时文案，排除已取消活动", "发现页 / 管理页"),
        ("GET /activities?q=", "Beta 增强", "支持 title/location/description/sport 不区分大小写关键词搜索；修复 only_available 分页顺序", "活动列表页"),
        ("GET /match/parse", "Beta 增强", "新增中文时间词解析 (time_hint)、高信用发起人/常玩项目加权及中文匹配理由 (explanation)", "发现页一句话找局"),
    ]
    tbl_shape = slide.shapes.add_table(6, 4, Inches(0.55), Inches(3.96), Inches(12.23), Inches(2.88))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.25)
    tbl.columns[1].width = Inches(1.25)
    tbl.columns[2].width = Inches(6.88)
    tbl.columns[3].width = Inches(1.85)

    for c, h in enumerate(["接口端点", "变更类型", "核心能力与契约字段", "前端承载页面"]):
        style_table_cell(tbl.cell(0, c), h, font_size=11.0, bold=True, color=WHITE, bg_color=NAVY, align=PP_ALIGN.CENTER)

    for r, row in enumerate(api_rows, start=1):
        bg = WHITE if r % 2 == 1 else BLUE_SOFT
        tag_color = ORANGE if "新增" in row[1] else BLUE
        style_table_cell(tbl.cell(r, 0), row[0], font_size=10.5, bold=True, color=NAVY, bg_color=bg)
        style_table_cell(tbl.cell(r, 1), row[1], font_size=10.2, bold=True, color=tag_color, bg_color=bg, align=PP_ALIGN.CENTER)
        style_table_cell(tbl.cell(r, 2), row[2], font_size=10.2, color=INK, bg_color=bg)
        style_table_cell(tbl.cell(r, 3), row[3], font_size=10.2, color=MUTED, bg_color=bg, align=PP_ALIGN.CENTER)


def build_slide_05_upgrade_nlp(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        5,
        "05 · CORE UPGRADE 1",
        "核心升级一：一句话 NLP 时间匹配与靠谱度加权引擎",
        "从关键词初筛升级为「中文口语/时间词解析 + 发起人靠谱度与个人偏好加权 + 可解释推荐理由」",
    )

    # Top Pipeline Diagram
    stages = [
        ("STEP 1", "自然语言输入", "“今晚旗山羽球，萌新友好”", NAVY),
        ("STEP 2", "多维语义与时间解析", "项目/校区/水平 + UTC 时间窗", BLUE),
        ("STEP 3", "加权精排打分", "基础匹配 + 高信用 + 常玩偏好", ORANGE),
        ("STEP 4", "可解释卡片呈现", "标签 + 中文 explanation 理由", GREEN),
    ]
    for i, (step, head, sub, color) in enumerate(stages):
        x = 0.55 + i * 3.12
        add_card(slide, x, 1.38, 2.86, 1.05, WHITE, BORDER, left_bar_color=color)
        add_textbox(slide, x + 0.18, 1.44, 2.55, 0.22, step, font_size=9.5, color=color, bold=True, font_name=FONT_NUM)
        add_textbox(slide, x + 0.18, 1.66, 2.55, 0.30, head, font_size=13.0, color=NAVY, bold=True)
        add_textbox(slide, x + 0.18, 1.98, 2.55, 0.35, sub, font_size=10.0, color=MUTED)
        if i < 3:
            add_textbox(slide, x + 2.86, 1.72, 0.26, 0.35, "›", font_size=20.0, color=MUTED, bold=True, align=PP_ALIGN.CENTER)

    # Middle Concrete Parse Showcase Banner
    add_card(slide, 0.55, 2.60, 12.23, 0.88, BLUE_SOFT, BLUE)
    add_textbox(
        slide,
        0.78,
        2.68,
        11.8,
        0.30,
        "解析示例：输入「今晚旗山校区羽球，萌新友好」 → 自动提取结构化查询参数：",
        font_size=12.0,
        color=NAVY,
        bold=True,
    )
    chips = [
        ("sport: 羽毛球", BLUE),
        ("campus: 旗山校区", BLUE),
        ("skill: beginner", BLUE),
        ("time_hint: 今晚 (UTC窗口)", ORANGE),
        ("高信用发起人 +10", GREEN),
        ("常玩项目 +8", GREEN),
    ]
    cx = 0.78
    for text, color in chips:
        w = max(1.45, len(text) * 0.115 + 0.35)
        add_pill(slide, cx, 3.04, w, 0.30, text, color, WHITE, font_size=9.8)
        cx += w + 0.14

    # Left & Right Detail Cards
    add_card(slide, 0.55, 3.68, 5.96, 3.16, WHITE, BORDER, top_bar_color=BLUE)
    add_textbox(slide, 0.78, 3.84, 5.5, 0.32, "中文同义词与时间表达式解析升级", font_size=14.5, color=NAVY, bold=True)
    add_bullets(
        slide,
        0.78,
        4.26,
        5.50,
        2.45,
        [
            ("口语同义词扩充：", "羽球→羽毛球、乒球→乒乓球、健身房→健身；旗山/铜盘/怡山/泉港自动补全校区；小白/萌新→beginner，大神→advanced。"),
            ("中文时间词转 UTC 窗：", "支持「今晚 / 今天 / 明天 / 明晚 / 后天 / 周末 / 上午 / 下午 / 晚上」，自动计算 available_from / available_to 并回传 time_hint。"),
            ("无损兼容与兜底回退：", "句子不含时间词时不注入时间字段（兼容既有单测）；若严格时间窗命中为 0，则优雅降级放宽条件避免空屏。"),
        ],
        font_size=11.2,
        color=INK,
        accent=BLUE,
        space_after=9.0,
    )

    add_card(slide, 6.82, 3.68, 5.96, 3.16, WHITE, BORDER, top_bar_color=ORANGE)
    add_textbox(slide, 7.05, 3.84, 5.5, 0.32, "靠谱度加权与可解释推荐机制", font_size=14.5, color=NAVY, bold=True)
    add_bullets(
        slide,
        7.05,
        4.26,
        5.50,
        2.45,
        [
            ("高信用发起人加权：", "引入 WEIGHT_RELIABILITY = 10.0，对发起人信用分 ≥ 80 的活动按分值平滑加权，并输出 reason.organizer_reliable = true。"),
            ("常玩偏好冷启动增强：", "当用户未显式指定运动项目时，若活动命中用户 favorite_sports 自动加 +8.0 分，输出 reason.favorite_match = true。"),
            ("透明中文理由展示：", "后端自动拼接匹配依据生成 reason.explanation（以「 · 」分隔），前端活动卡片直接呈现标签与推荐理由，提升信任感。"),
        ],
        font_size=11.2,
        color=INK,
        accent=ORANGE,
        space_after=9.0,
    )


def build_slide_06_upgrade_user_loop(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        6,
        "06 · CORE UPGRADE 2",
        "核心升级二：站内提醒、信用分审计日志与个人运动统计",
        "围绕「行前防遗忘、分值可追溯、画像可视化」三大体验缺口，补全高频用户粘性闭环",
    )

    cols = [
        (
            "⏰ 站内提醒横幅",
            "GET /reminders",
            BLUE,
            BLUE_SOFT,
            "让用户不错过每一场已报名活动",
            [
                ("双入口触达：", "发现页（Discover）与管理页（Manage）顶部自动加载提醒卡片，展示最多 3 场即将开始的活动。"),
                ("精准倒计时文案：", "由后端统一计算 starts_in_minutes 与中文提示，自动过滤已取消活动避免误报。"),
                ("一键快捷行动：", "提醒卡片内置「查看详情」与「去签到」快捷按钮，缩短临场操作路径。"),
            ],
        ),
        (
            "📜 信用分审计流水",
            "CreditLog · GET /me/credit-logs",
            ORANGE,
            ORANGE_SOFT,
            "让每一次加减分有据可查、申诉有凭",
            [
                ("独立持久化表：", "新增 credit_logs 表记录 event_type、delta、score_after、reason 与 created_at。"),
                ("全事件自动落账：", "覆盖新用户初始(0)、按时签到(+2)、临期取消(-2)、撤销签到、活动爽约(-10)全链路。"),
                ("直观视觉反馈：", "「我的」页面以绿色/红色徽章清晰展示变动分值与变动后信用分，强化守信正向激励。"),
            ],
        ),
        (
            "📊 个人运动统计",
            "GET /me/stats",
            GREEN,
            GREEN_SOFT,
            "量化校园运动足迹与个人靠谱画像",
            [
                ("核心指标一览：", "实时统计发起数、报名数、完赛数、爽约数、到场率(%)、评价均分与待办提醒数。"),
                ("项目分布可视化：", "自动按参与频次降序汇总 sport_breakdown，在个人页展示最常参与运动分布条。"),
                ("真实历史数据验证：", "seed_demo.py 内置 demo_lisi 历史完赛与签到流水，开机演示即见完整统计卡片。"),
            ],
        ),
    ]

    for i, (title, api_tag, accent, tint, lead, items) in enumerate(cols):
        x = 0.55 + i * 4.14
        add_card(slide, x, 1.40, 3.94, 5.42, WHITE, BORDER, top_bar_color=accent)
        add_textbox(slide, x + 0.20, 1.58, 3.55, 0.36, title, font_size=16.0, color=NAVY, bold=True)
        add_pill(slide, x + 0.20, 2.00, 2.55, 0.28, api_tag, accent, WHITE, font_size=9.5)
        add_card(slide, x + 0.20, 2.40, 3.54, 0.56, tint, BORDER)
        add_textbox(
            slide,
            x + 0.32,
            2.46,
            3.30,
            0.44,
            lead,
            font_size=11.0,
            color=NAVY,
            bold=True,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_bullets(
            slide,
            x + 0.18,
            3.12,
            3.58,
            3.52,
            items,
            font_size=11.2,
            color=INK,
            accent=accent,
            space_after=11.0,
            line_spacing=1.22,
        )


def build_slide_07_antiflake_loop(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        7,
        "07 · CORE UPGRADE 3",
        "核心升级三：完整防爽约闭环与高并发边界保障",
        "打通「发起 → 报名 → 提醒 → 签到 → 考勤 → 互评 → 信用审计」全链路，统一 SRS 与前后端规则口径",
    )

    # Top 6-step horizontal closed loop
    steps = [
        ("01", "发起活动", "设容量/时间/地点\n自动生成 4 位签到码"),
        ("02", "并发安全报名", "BEGIN IMMEDIATE 锁\n满员 409 / <60分 403"),
        ("03", "行前站内提醒", "发现页与管理页提示\n减少遗忘与迟到"),
        ("04", "双轨现场签到", "4 位签到码或 300m\n定位围栏，签到 +2"),
        ("05", "发起人考勤", "标记实到/爽约(-10)\n排除发起人防虚增"),
        ("06", "互评与审计", "仅到场者可评防重复\n流水写入 credit_logs"),
    ]
    for i, (num, head, desc) in enumerate(steps):
        x = 0.55 + i * 2.06
        accent = ORANGE if i in (1, 3, 5) else BLUE
        add_card(slide, x, 1.38, 1.92, 1.48, WHITE, BORDER, top_bar_color=accent)
        add_pill(slide, x + 0.14, 1.52, 0.52, 0.25, num, accent, WHITE, font_size=9.5)
        add_textbox(slide, x + 0.14, 1.84, 1.66, 0.28, head, font_size=12.0, color=NAVY, bold=True)
        add_textbox(slide, x + 0.14, 2.15, 1.66, 0.62, desc, font_size=9.5, color=MUTED, line_spacing=1.15)
        if i < 5:
            add_textbox(slide, x + 1.90, 1.92, 0.18, 0.30, "→", font_size=13.0, color=NAVY, bold=True, align=PP_ALIGN.CENTER)

    # Bottom Left: SRS Credit Score Alignment Table
    add_textbox(
        slide, 0.55, 3.06, 6.2, 0.30, "SRS 与前后端信用分口径对齐规则（已写入自动化断言）", font_size=13.5, color=NAVY, bold=True
    )
    rules = [
        ("初始信用分", "80 分", "新用户注册即写入 initial 流水，基准清晰"),
        ("按时签到", "+2 分", "签到码或 300m 定位签到成功即时加分"),
        ("临期取消", "-2 分", "活动开始前 120 分钟内取消报名触发扣分"),
        ("活动爽约", "-10 分", "发起人考勤标记未到场扣 10 分，重罚放鸽子"),
        ("上下限与门槛", "[0, 100] / <60 拦截", "边界 clamp 钳位，低于 60 分禁止报名 (403)"),
    ]
    tbl_shape = slide.shapes.add_table(6, 3, Inches(0.55), Inches(3.42), Inches(6.45), Inches(3.40))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.45)
    tbl.columns[1].width = Inches(1.45)
    tbl.columns[2].width = Inches(3.55)
    for c, h in enumerate(["规则项", "标准口径", "业务约束与审计说明"]):
        style_table_cell(tbl.cell(0, c), h, font_size=10.8, bold=True, color=WHITE, bg_color=NAVY, align=PP_ALIGN.CENTER)
    for r, (k, v, desc) in enumerate(rules, start=1):
        bg = WHITE if r % 2 == 1 else BLUE_SOFT
        val_color = GREEN if "+" in v else (RED if "-" in v else NAVY)
        style_table_cell(tbl.cell(r, 0), k, font_size=10.5, bold=True, color=NAVY, bg_color=bg)
        style_table_cell(tbl.cell(r, 1), v, font_size=10.5, bold=True, color=val_color, bg_color=bg, align=PP_ALIGN.CENTER)
        style_table_cell(tbl.cell(r, 2), desc, font_size=10.2, color=INK, bg_color=bg)

    # Bottom Right: Concurrency & Security Safeguards
    add_textbox(
        slide, 7.25, 3.06, 5.5, 0.30, "高并发与权限边界安全防护", font_size=13.5, color=NAVY, bold=True
    )
    add_card(slide, 7.25, 3.42, 5.53, 3.40, WHITE, BORDER, left_bar_color=GREEN)
    add_bullets(
        slide,
        7.48,
        3.58,
        5.12,
        3.12,
        [
            ("防超员并发锁：", "SQLite 事务统一 BEGIN IMMEDIATE 抢写锁，PostgreSQL 采用 SELECT ... FOR UPDATE，配合 (activity_id, user_id) 唯一约束双重兜底。"),
            ("签到码与考勤鉴权：", "活动列表与参与者详情严格隐藏 checkin_code，仅发起人可见；考勤接口强制校验 organizer_id，非发起人返回 403。"),
            ("状态联动与可恢复性：", "满员自动切 full，临前取消自动释放名额并恢复 open；同一用户取消后允许重新报名，避免假满员死锁。"),
            ("真实边界测试覆盖：", "Beta 新增 test_beta_boundary_and_concurrency.py，覆盖满员竞态、信用分钳位、非法状态转换与跨角色越权拦截。"),
        ],
        font_size=10.8,
        color=INK,
        accent=GREEN,
        space_after=9.0,
        line_spacing=1.2,
    )


def build_slide_08_showcase_1(prs: Presentation, embedded_log: list) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        8,
        "08 · LIVE PRODUCT SHOWCASE I",
        "实机运行展示（一）：站内提醒、NLP 时间匹配与关键词搜索",
        "以下均为真实后端 (?mock=0) + 无头 Edge 实测截图，验证 Beta 新增功能与 DEF-05 图标修复落地效果",
    )

    shots = [
        (SHOTS_DIR / "01-beta-discover-reminders.png", "① 发现页：顶部站内提醒横幅 + Emoji 图标"),
        (SHOTS_DIR / "02-beta-nlp-match.png", "② 一句话找局：NLP 时间解析与匹配理由"),
        (SHOTS_DIR / "03-beta-activities-search.png", "③ 活动列表：关键词搜索 (?q=) 与筛选"),
    ]
    for i, (path, cap) in enumerate(shots):
        x = 0.55 + i * 4.14
        add_image_fit(slide, path, x, 1.38, 3.94, 5.48, caption=cap, embedded_log=embedded_log)


def build_slide_09_showcase_2(prs: Presentation, embedded_log: list) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        9,
        "09 · LIVE PRODUCT SHOWCASE II",
        "实机运行展示（二）：运动统计与信用流水、管理页与 Swagger",
        "覆盖「我的」信用分透明审计、「管理」活动提醒与考勤入口，以及 v0.2.0-beta 全量 OpenAPI 文档",
    )

    add_image_fit(
        slide,
        SHOTS_DIR / "05-beta-me-stats-credit.png",
        0.55,
        1.38,
        3.50,
        5.48,
        caption="④ 我的页：运动统计与信用分变动流水",
        embedded_log=embedded_log,
    )
    add_image_fit(
        slide,
        SHOTS_DIR / "06-beta-manage-reminders.png",
        4.23,
        1.38,
        3.50,
        5.48,
        caption="⑤ 管理页：活动提醒卡片与管理入口",
        embedded_log=embedded_log,
    )
    add_image_fit(
        slide,
        SHOTS_DIR / "09-beta-swagger-docs.png",
        7.91,
        1.38,
        4.87,
        5.48,
        caption="⑥ 后端 Swagger UI：v0.2.0-beta 接口文档",
        embedded_log=embedded_log,
    )


def build_slide_10_quality(prs: Presentation, stats: dict, embedded_log: list) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        10,
        "10 · ENGINEERING QUALITY",
        "工程质量与自动化测试成长（Alpha → Beta）",
        "以自动化测试与 CI 流水线护航高频迭代：测试规模、接口能力、缺陷收敛与工程规范全面跃升",
    )

    # Left: Chart
    add_image_fit(
        slide,
        CHARTS_DIR / "alpha_vs_beta_metrics.png",
        0.55,
        1.38,
        7.45,
        5.48,
        caption="Alpha vs Beta 核心工程质量指标对比图",
        embedded_log=embedded_log,
    )

    # Right: 4 Metric Growth Cards
    cards = [
        (
            "后端自动化测试 (pytest)",
            f"80 → {stats['pytest']} passed",
            "新增信用流水/统计、NLP与搜索、并发边界 3 大套件，0 失败；ruff 规范 0 错误。",
            BLUE,
        ),
        (
            "前端契约自检 (verify.mjs)",
            f"178 → {stats['verify']} passed",
            "新增 J 段 DEF-05 图标防泄漏与 K 段 Beta 页面断言，零浏览器依赖秒级回归。",
            ORANGE,
        ),
        (
            "并发探针 & 真后端 E2E",
            f"race_probe 0 超员 · E2E {stats['e2e']}/{stats['e2e']}",
            "12 并发抢 2 名额稳守容量 (exit 0)；真浏览器全链路登录→评价全绿 + 9 图留证。",
            GREEN,
        ),
        (
            "GitHub Actions 持续集成",
            "0 → 1 完整双栈 CI",
            "Push / PR 自动触发 Python 3.11 + Node 20 双 Job，不绿不合并，守住主干质量。",
            NAVY,
        ),
    ]
    for i, (label, metric, desc, accent) in enumerate(cards):
        y = 1.38 + i * 1.40
        add_card(slide, 8.22, y, 4.56, 1.28, WHITE, BORDER, left_bar_color=accent)
        add_textbox(slide, 8.42, y + 0.10, 4.20, 0.24, label, font_size=10.5, color=MUTED, bold=True)
        add_textbox(slide, 8.42, y + 0.34, 4.20, 0.34, metric, font_size=16.0, color=accent, bold=True)
        add_textbox(slide, 8.42, y + 0.70, 4.20, 0.50, desc, font_size=9.8, color=INK, line_spacing=1.15)


def build_slide_11_pm_burnup(prs: Presentation, embedded_log: list) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        11,
        "11 · PROJECT MANAGEMENT",
        "敏捷项目管理：Beta 燃尽图（Burn-up）与范围变更控制",
        "基于 5 个迭代里程碑持续追踪范围线、理想线与实际完成线，实现 52 / 52 故事点 100% 交付",
    )

    add_image_fit(
        slide,
        CHARTS_DIR / "burnup-day5.png",
        0.55,
        1.38,
        7.55,
        5.48,
        caption="Beta Sprint 燃尽图（Day 1 – Day 5 · 范围线 / 理想线 / 实际完成线）",
        embedded_log=embedded_log,
    )

    pm_cards = [
        (
            "任务拆解与交付闭环",
            BLUE,
            [
                ("B1–B12 完整规划：", "涵盖 DEF-05 修复、信用日志、运动统计、NLP 时间匹配、关键词搜索、CI、文档与测试。"),
                ("最终达成率 100%：", "Day 5 累计完成 52 / 52 故事点，零遗留阻断缺陷。"),
            ],
        ),
        (
            "Day 3 范围变更透明可控",
            ORANGE,
            [
                ("变更缘由：", "联调期发现活动检索缺失与 only_available 分页偏差，经团队评审增补 +4 故事点（48 → 52）。"),
                ("风险消化：", "通过前后端并行接口契约与自动化回归，未造成进度延期。"),
            ],
        ),
        (
            "透明协作与证据链",
            GREEN,
            [
                ("5 篇冲刺日志：", "覆盖 13 人每日工时/阻塞/计划 + 渐进燃尽图 Day1–Day5。"),
                ("WORKLOG + Git：", "每次功能提交均关联日志记录与验收测试文件。"),
            ],
        ),
    ]
    for i, (head, accent, items) in enumerate(pm_cards):
        y = 1.38 + i * 1.86
        add_card(slide, 8.32, y, 4.46, 1.72, WHITE, BORDER, top_bar_color=accent)
        add_textbox(slide, 8.52, y + 0.14, 4.10, 0.30, head, font_size=13.5, color=NAVY, bold=True)
        add_bullets(
            slide, 8.50, y + 0.50, 4.12, 1.12, items, font_size=10.3, color=INK, accent=accent, space_after=6.0
        )


def build_slide_12_survey(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        12,
        "12 · USER SURVEY & ROADMAP",
        "校园用户使用调查设计与后续迭代规划",
        "构建「标准化 12 题问卷 + SUS 可用性评估 + Python 自动化统计管线」，坚持真实数据驱动产品演进",
    )

    # Top 3 KPI badges
    badges = [
        ("12 道核心题目", "覆盖约伴痛点、Beta 新特性满意度、信用规则与开放反馈", BLUE),
        ("SUS 可用性量表", "引入标准 5 级李克特量表，量化易用性、学习成本与推荐意愿", ORANGE),
        ("自动化分析管线", "analyze_survey.py 一键读取回收 CSV，输出统计表与可视化图表", GREEN),
    ]
    for i, (head, desc, accent) in enumerate(badges):
        x = 0.55 + i * 4.14
        add_card(slide, x, 1.38, 3.94, 1.12, WHITE, BORDER, left_bar_color=accent)
        add_textbox(slide, x + 0.22, 1.50, 3.55, 0.32, head, font_size=14.0, color=accent, bold=True)
        add_textbox(slide, x + 0.22, 1.86, 3.55, 0.54, desc, font_size=10.5, color=INK)

    # Bottom Left: Survey Design Structure
    add_card(slide, 0.55, 2.72, 6.00, 4.12, WHITE, BORDER, top_bar_color=BLUE)
    add_textbox(
        slide, 0.78, 2.88, 5.55, 0.34, "问卷核心维度（assignment6/survey/questionnaire.md）", font_size=13.5, color=NAVY, bold=True
    )
    add_bullets(
        slide,
        0.78,
        3.32,
        5.55,
        3.35,
        [
            ("用户画像与运动习惯（Q1–Q3）：", "校区分布、常玩运动类型、每周运动频次与传统约伴痛点。"),
            ("Beta 核心特性体验（Q4–Q7）：", "一句话 NLP 时间匹配准确度、关键词搜索效率、站内提醒及时性、个人统计与信用流水的透明感。"),
            ("防爽约信用规则校准（Q8–Q9）：", "验证「初始 80 / 签到 +2 / 临期 -2 / 爽约 -10 / <60 拦截」是否公允，以及用户对申诉机制的诉求。"),
            ("SUS 综合评估与开放建议（Q10–Q12）：", "整体易用性评分、留存复用意愿与最希望下版本上线的功能。"),
        ],
        font_size=11.0,
        color=INK,
        accent=BLUE,
        space_after=9.0,
    )

    # Bottom Right: Honest Data Pipeline & v1.0 Roadmap
    add_card(slide, 6.78, 2.72, 6.00, 4.12, WHITE, BORDER, top_bar_color=ORANGE)
    add_textbox(
        slide, 7.01, 2.88, 5.55, 0.34, "真实数据闭环与 v1.0 迭代路线图", font_size=13.5, color=NAVY, bold=True
    )
    add_card(slide, 7.01, 3.30, 5.54, 0.88, ORANGE_SOFT, BORDER)
    add_textbox(
        slide,
        7.18,
        3.38,
        5.22,
        0.72,
        "科研诚信原则：当前仓库仅提供 schema 模板（sample_responses_template.csv）与已验证脚本，绝不编造虚假回收数；投放问卷星/腾讯问卷回收真实样本后一键回填报告。",
        font_size=10.3,
        color=NAVY,
        bold=True,
        line_spacing=1.18,
    )
    add_bullets(
        slide,
        7.01,
        4.34,
        5.54,
        2.35,
        [
            ("短期迭代（v0.3）：", "接入校园邮箱/学号实名认证与信用分申诉审核工作流，增强公信力。"),
            ("中期迭代（v1.0）：", "升级 PWA / 微信服务通知推送，解决关闭网页后的行前强提醒。"),
            ("长期演进：", "基于真实行为日志引入协同过滤 + LLM 语义重排，实现个性化运动搭子推荐。"),
        ],
        font_size=11.0,
        color=INK,
        accent=ORANGE,
        space_after=8.0,
    )


def build_slide_13_team(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(
        slide,
        13,
        "13 · TEAM & CONTRIBUTIONS",
        "团队分工与 13 名成员贡献汇总（Falcons · Group 12）",
        "6 个职能组并行协同，以接口契约、Issue/PR 与 WORKLOG 建立全流程透明贡献追溯机制",
    )

    team_rows = [
        ("项目管理组 (1)", "黄志远 (832401112 · 队长)", "Beta 冲刺排期、B1–B12 范围与燃尽图跟踪、博文汇总、集成评审", "7.7%"),
        ("产品需求组 (2)", "张子乐 (832401325)、叶一凡 (832401321)", "SRS 信用分口径对齐、12 题用户使用调查问卷设计、产品验收与演示叙事", "15.4%"),
        ("前端开发组 (4)", "林子均 (832401311)、李震浩 (832401310)\n李昊泽 (832401309)、何景浩 (832401307)", "修复 DEF-05 图标映射；实现提醒横幅、关键词搜索、运动统计与信用流水 UI；verify.mjs 扩至 234 项与 9 图实测脚本", "30.8%"),
        ("后端开发组 (4)", "张景天 (832401323)、余成浩 (832401322)\n张新宇 (832401324)、许博宇 (832401320)", "v0.2.0-beta API（CreditLog/统计/搜索分页）、CI 流水线、start-beta.cmd、Beta 后端测试套件与答辩 PPT", "30.8%"),
        ("算法组 (1)", "蔡耀华 (832401302)", "中文同义词与时间表达式 NLP 解析、高信用发起人与常玩项目加权打分及中文理由生成", "7.7%"),
        ("测试组 (1)", "王少杰 (832401219)", "全量回归验收（pytest/ruff/race_probe/verify）、真后端 UI E2E 与 Beta 测试验收报告", "7.7%"),
    ]

    tbl_shape = slide.shapes.add_table(7, 4, Inches(0.55), Inches(1.40), Inches(12.23), Inches(4.68))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.75)
    tbl.columns[1].width = Inches(3.45)
    tbl.columns[2].width = Inches(5.88)
    tbl.columns[3].width = Inches(1.15)

    for c, h in enumerate(["职能分组", "团队成员（学号）", "Beta 阶段核心职责与交付成果", "贡献占比"]):
        style_table_cell(tbl.cell(0, c), h, font_size=11.2, bold=True, color=WHITE, bg_color=NAVY, align=PP_ALIGN.CENTER)

    for r, row in enumerate(team_rows, start=1):
        bg = WHITE if r % 2 == 1 else BLUE_SOFT
        style_table_cell(tbl.cell(r, 0), row[0], font_size=10.5, bold=True, color=NAVY, bg_color=bg, align=PP_ALIGN.CENTER)
        style_table_cell(tbl.cell(r, 1), row[1], font_size=10.2, bold=True, color=INK, bg_color=bg)
        style_table_cell(tbl.cell(r, 2), row[2], font_size=10.2, color=INK, bg_color=bg)
        style_table_cell(tbl.cell(r, 3), row[3], font_size=11.0, bold=True, color=BLUE, bg_color=bg, align=PP_ALIGN.CENTER)

    # Bottom Collaboration Banner
    add_card(slide, 0.55, 6.24, 12.23, 0.62, NAVY, NAVY)
    add_textbox(
        slide,
        0.75,
        6.35,
        11.83,
        0.40,
        "13 名成员 6 个职能组总贡献 100% · 全链路代码提交、WORKLOG 工作日志、自动化测试与博客证据完整可追溯",
        font_size=12.0,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )


def build_slide_14_demo_qa(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY)
    add_rect(slide, 0.0, 0.0, 3.2, 0.08, ORANGE)
    add_rect(slide, 3.2, 0.0, 10.133, 0.08, BLUE)

    add_pill(slide, 0.65, 0.45, 2.8, 0.32, "14 · LIVE DEMO & Q&A", ORANGE, WHITE, font_size=10.5)
    add_textbox(
        slide, 0.65, 0.88, 12.0, 0.52, "现场演示路线与答辩 Q&A", font_size=30.0, color=WHITE, bold=True
    )
    add_textbox(
        slide,
        0.65,
        1.42,
        12.0,
        0.32,
        "真实前后端一键启动 · 3–5 分钟端到端体验 SportsBuddy v0.2.0-beta 核心闭环",
        font_size=13.0,
        color=LIGHT_TEXT,
    )

    # Left Card: Live Demo Route
    add_card(slide, 0.65, 1.98, 6.65, 4.35, NAVY_MID, NAVY_SOFT, top_bar_color=BLUE)
    add_textbox(slide, 0.90, 2.16, 6.2, 0.34, "🚀 现场演示步骤（Windows 一键启动 start-beta.cmd）", font_size=14.5, color=WHITE, bold=True)

    add_card(slide, 0.90, 2.58, 6.15, 0.68, NAVY, NAVY_SOFT)
    add_textbox(
        slide,
        1.08,
        2.65,
        5.80,
        0.55,
        "演示地址：http://127.0.0.1:5178/frontend/?mock=0   |   Swagger：:8000/docs\n演示账号：demo_lisi（参与者）/ demo_org（发起者）/ demo_wangwu · 密码统一 demo123456",
        font_size=10.2,
        color=ORANGE,
        bold=True,
        line_spacing=1.25,
    )

    demo_steps = [
        ("① 站内提醒横幅：", "以 demo_lisi 登录 → 发现页顶部查看即将开始活动倒计时与快捷签到入口。"),
        ("② NLP 一句话找局：", "输入「这周末羽毛球，水平一般」→ 展示时间词解析（周末）与高信用发起人/理由卡片。"),
        ("③ 关键词搜索与修复：", "活动列表输入关键词检索，验证 Emoji 图标清晰展示（DEF-05 关闭）。"),
        ("④ 运动统计与信用流水：", "进入「我的」页展示完赛统计、到场率与初始/签到信用分变动记录。"),
        ("⑤ 防鸽闭环与 Swagger：", "演示签到/切换 demo_org 查看管理页提醒与考勤，并速览 :8000/docs 接口。"),
    ]
    add_bullets(
        slide,
        0.90,
        3.40,
        6.15,
        2.80,
        demo_steps,
        font_size=11.0,
        color=LIGHT_TEXT,
        accent=ORANGE,
        space_after=8.0,
        line_spacing=1.18,
    )

    # Right Card: Fallback Plan & Q&A
    add_card(slide, 7.58, 1.98, 5.10, 4.35, NAVY_MID, NAVY_SOFT, top_bar_color=ORANGE)
    add_textbox(slide, 7.83, 2.16, 4.60, 0.34, "🛡️ 现场兜底预案 & 致谢", font_size=14.5, color=WHITE, bold=True)

    fallback_items = [
        ("真机截图兜底：", "assignment6/evidence/shots/ 内置 9 张真实后端全流程截图，网络或环境受限时无缝切图讲解。"),
        ("自动化证据包：", "包含 CI 工作流定义、pytest/verify/race_probe 实测日志与 E2E 全链路报告。"),
        ("离线文档完备：", "仓库内 11 篇 Beta 规范博客、燃尽图与问卷脚本均已归档在 assignment6/。"),
    ]
    add_bullets(
        slide,
        7.83,
        2.64,
        4.60,
        2.10,
        fallback_items,
        font_size=10.8,
        color=LIGHT_TEXT,
        accent=GREEN,
        space_after=9.0,
        line_spacing=1.2,
    )

    add_card(slide, 7.83, 4.92, 4.60, 1.18, NAVY, ORANGE)
    add_textbox(
        slide,
        7.98,
        5.04,
        4.30,
        0.45,
        "Thank You · 欢迎提问与指正！",
        font_size=18.0,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_textbox(
        slide,
        7.98,
        5.54,
        4.30,
        0.42,
        "Falcons (Group 12) · SportsBuddy v0.2.0-beta\nEE308FZ Software Engineering",
        font_size=10.5,
        color=ORANGE,
        align=PP_ALIGN.CENTER,
    )

    # Footer
    add_textbox(
        slide,
        0.65,
        6.95,
        9.0,
        0.30,
        "GitHub: Falcons-FZU-MU-SE-GROUP12/SportsBuddy · CSDN: 2601_97187573",
        font_size=9.5,
        color=LIGHT_TEXT,
    )
    add_textbox(
        slide,
        11.2,
        6.95,
        1.48,
        0.30,
        f"14 / {TOTAL_SLIDES:02d}",
        font_size=9.5,
        color=ORANGE,
        bold=True,
        align=PP_ALIGN.RIGHT,
        font_name=FONT_NUM,
    )


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_presentation(stats: dict, output_path: Path = OUTPUT_PPTX) -> tuple[int, list[tuple[str, bool, str]]]:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    embedded_log: list[tuple[str, bool, str]] = []

    build_slide_01_cover(prs, stats)
    build_slide_02_background(prs)
    build_slide_03_retrospective(prs)
    build_slide_04_architecture(prs)
    build_slide_05_upgrade_nlp(prs)
    build_slide_06_upgrade_user_loop(prs)
    build_slide_07_antiflake_loop(prs)
    build_slide_08_showcase_1(prs, embedded_log)
    build_slide_09_showcase_2(prs, embedded_log)
    build_slide_10_quality(prs, stats, embedded_log)
    build_slide_11_pm_burnup(prs, embedded_log)
    build_slide_12_survey(prs)
    build_slide_13_team(prs)
    build_slide_14_demo_qa(prs)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    return len(prs.slides), embedded_log


def main() -> int:
    parser = argparse.ArgumentParser(description="Build SportsBuddy Beta Defense PPTX.")
    parser.add_argument("--pytest", default="115", help="Backend pytest pass count label")
    parser.add_argument("--verify", default="234", help="Frontend verify.mjs pass count label")
    parser.add_argument("--e2e", default="9", help="UI E2E assertions passed")
    parser.add_argument("--out", default=str(OUTPUT_PPTX), help="Output .pptx file path")
    args = parser.parse_args()

    stats = {
        "pytest": str(args.pytest),
        "verify": str(args.verify),
        "e2e": str(args.e2e),
    }
    out_path = Path(args.out)
    slide_count, embedded_log = build_presentation(stats, out_path)

    print(f"Generated: {out_path}")
    print(f"Slide count: {slide_count}")
    embedded_ok = sum(1 for _, ok, _ in embedded_log if ok)
    print(f"Images embedded: {embedded_ok}/{len(embedded_log)}")
    for name, ok, info in embedded_log:
        status = "EMBEDDED" if ok else "PLACEHOLDER"
        print(f"  [{status}] {name} ({info})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
