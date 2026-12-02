#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Intelligence Mastery Course PDF (Persian, RTL)."""

from __future__ import annotations

import os
from pathlib import Path

from reportlab.lib.colors import Color, HexColor, white, black
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
    HRFlowable,
    ListFlowable,
    ListItem,
)

import arabic_reshaper
from bidi.algorithm import get_display

# ---------------------------------------------------------------------------
# Fonts & colors
# ---------------------------------------------------------------------------
FONT_REG = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
FONT_LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_LATIN_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

pdfmetrics.registerFont(TTFont("Naskh", FONT_REG))
pdfmetrics.registerFont(TTFont("Naskh-Bold", FONT_BOLD))
pdfmetrics.registerFont(TTFont("SansAr", FONT_SANS))
pdfmetrics.registerFont(TTFont("SansAr-Bold", FONT_SANS_B))
pdfmetrics.registerFont(TTFont("Latin", FONT_LATIN))
pdfmetrics.registerFont(TTFont("Latin-Bold", FONT_LATIN_B))

NAVY = HexColor("#0B1F33")
STEEL = HexColor("#1E3A5F")
ACCENT = HexColor("#C45C26")
CREAM = HexColor("#F7F3EC")
INK = HexColor("#1A1A1A")
MUTED = HexColor("#4A5568")
LINE = HexColor("#D4C8B8")
SOFT = HexColor("#EEF2F6")
GREEN = HexColor("#1F6B4A")
BOX_BG = HexColor("#F3EDE3")


def rtl(text: str) -> str:
    """Shape and bidirectionally reorder Persian/Arabic text for ReportLab."""
    if not text:
        return ""
    # Pure Latin / digits / punctuation: do not reshape (Naskh may lack glyphs;
    # also avoids bidi reversing English titles and numbers).
    if not any("\u0600" <= ch <= "\u06FF" or "\u0750" <= ch <= "\u077F" for ch in text):
        return text
    # Protect runs of Latin letters+digits so they stay LTR inside RTL paragraphs
    import re

    def protect(m: re.Match) -> str:
        # Unicode LRE/PDF isolates the Latin/number run
        return "\u202A" + m.group(0) + "\u202C"

    protected = re.sub(r"[A-Za-z0-9][A-Za-z0-9 ._/%:+#\-]*[A-Za-z0-9]|[A-Za-z0-9]", protect, text)
    # Also protect Persian/Arabic-Indic digits sequences as LTR numeric runs
    protected = re.sub(r"[۰-۹]+(?:[./][۰-۹]+)*", protect, protected)
    reshaped = arabic_reshaper.reshape(protected)
    return get_display(reshaped)


def P(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(rtl(text), style)


def P_latin(text: str, style: ParagraphStyle) -> Paragraph:
    """Latin-only paragraph without Arabic reshaper."""
    return Paragraph(text, style)


# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
def build_styles():
    base = getSampleStyleSheet()
    styles = {
        "cover_title": ParagraphStyle(
            "cover_title",
            fontName="Latin-Bold",
            fontSize=26,
            leading=34,
            alignment=TA_CENTER,
            textColor=white,
            spaceAfter=12,
        ),
        "cover_title_fa": ParagraphStyle(
            "cover_title_fa",
            fontName="Naskh-Bold",
            fontSize=20,
            leading=32,
            alignment=TA_CENTER,
            textColor=white,
            spaceAfter=12,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            fontName="Naskh",
            fontSize=13,
            leading=22,
            alignment=TA_CENTER,
            textColor=HexColor("#E8DFD0"),
            spaceAfter=8,
        ),
        "cover_meta": ParagraphStyle(
            "cover_meta",
            fontName="SansAr",
            fontSize=11,
            leading=18,
            alignment=TA_CENTER,
            textColor=HexColor("#C9D6E5"),
        ),
        "h1": ParagraphStyle(
            "h1",
            fontName="Naskh-Bold",
            fontSize=18,
            leading=30,
            alignment=TA_RIGHT,
            textColor=NAVY,
            spaceBefore=10,
            spaceAfter=10,
        ),
        "h2": ParagraphStyle(
            "h2",
            fontName="Naskh-Bold",
            fontSize=14,
            leading=24,
            alignment=TA_RIGHT,
            textColor=STEEL,
            spaceBefore=14,
            spaceAfter=6,
        ),
        "h3": ParagraphStyle(
            "h3",
            fontName="Naskh-Bold",
            fontSize=12,
            leading=20,
            alignment=TA_RIGHT,
            textColor=ACCENT,
            spaceBefore=10,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "body",
            fontName="Naskh",
            fontSize=10.5,
            leading=19,
            alignment=TA_RIGHT,
            textColor=INK,
            spaceAfter=6,
        ),
        "tip": ParagraphStyle(
            "tip",
            fontName="Naskh",
            fontSize=10,
            leading=17,
            alignment=TA_RIGHT,
            textColor=HexColor("#2C3E50"),
            spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            fontName="Naskh",
            fontSize=10.2,
            leading=17.5,
            alignment=TA_RIGHT,
            textColor=INK,
            rightIndent=8,
            spaceAfter=3,
        ),
        "toc": ParagraphStyle(
            "toc",
            fontName="Naskh",
            fontSize=11,
            leading=20,
            alignment=TA_RIGHT,
            textColor=INK,
            spaceAfter=4,
        ),
        "footer": ParagraphStyle(
            "footer",
            fontName="SansAr",
            fontSize=8,
            leading=11,
            alignment=TA_CENTER,
            textColor=MUTED,
        ),
        "table_cell": ParagraphStyle(
            "table_cell",
            fontName="Naskh",
            fontSize=9,
            leading=14,
            alignment=TA_RIGHT,
            textColor=INK,
        ),
        "table_head": ParagraphStyle(
            "table_head",
            fontName="Naskh-Bold",
            fontSize=9.5,
            leading=14,
            alignment=TA_CENTER,
            textColor=white,
        ),
        "caption": ParagraphStyle(
            "caption",
            fontName="SansAr-Bold",
            fontSize=9,
            leading=14,
            alignment=TA_RIGHT,
            textColor=GREEN,
            spaceBefore=2,
            spaceAfter=6,
        ),
        "example_cap": ParagraphStyle(
            "example_cap",
            fontName="SansAr-Bold",
            fontSize=9,
            leading=14,
            alignment=TA_RIGHT,
            textColor=STEEL,
            spaceBefore=2,
            spaceAfter=4,
        ),
        "example_body": ParagraphStyle(
            "example_body",
            fontName="Naskh",
            fontSize=10,
            leading=17,
            alignment=TA_RIGHT,
            textColor=HexColor("#243447"),
            spaceAfter=3,
        ),
    }
    return styles


# ---------------------------------------------------------------------------
# Page templates
# ---------------------------------------------------------------------------
class CourseDoc(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        self.page_count_tracker = 0

    def afterPage(self):
        self.page_count_tracker += 1


def add_page_number(canvas, doc):
    canvas.saveState()
    page = doc.page
    if page == 1:
        canvas.restoreState()
        return
    # header line
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.6)
    w, h = A4
    canvas.line(2 * cm, h - 1.4 * cm, w - 2 * cm, h - 1.4 * cm)
    canvas.setFillColor(MUTED)
    canvas.setFont("SansAr", 8)
    header = rtl("دوره جامع هوش اطلاعاتی")
    canvas.drawCentredString(w / 2, h - 1.15 * cm, header)
    # footer
    canvas.line(2 * cm, 1.5 * cm, w - 2 * cm, 1.5 * cm)
    canvas.drawCentredString(w / 2, 0.9 * cm, rtl(f"صفحه {page}"))
    canvas.restoreState()


def add_cover_bg(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, w, h, fill=1, stroke=0)
    # accent band
    canvas.setFillColor(ACCENT)
    canvas.rect(0, h * 0.28, w, 8, fill=1, stroke=0)
    # subtle top band
    canvas.setFillColor(STEEL)
    canvas.rect(0, h - 2.2 * cm, w, 2.2 * cm, fill=1, stroke=0)
    canvas.restoreState()


# ---------------------------------------------------------------------------
# Content helpers
# ---------------------------------------------------------------------------
def section_box(styles, title: str, items: list[str], border=ACCENT, bg=BOX_BG, cap_style="caption"):
    """Callout box for example / practical tip."""
    story = []
    data = [[P(title, styles[cap_style])]]
    for it in items:
        prefix = "" if it.startswith("مثال") or it.startswith("•") else "• "
        data.append([P(prefix + it, styles["tip"] if cap_style == "caption" else styles["example_body"])])
    t = Table(data, colWidths=[16.5 * cm])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg),
                ("BOX", (0, 0), (-1, -1), 0.8, border),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.append(t)
    story.append(Spacer(1, 8))
    return story


def topic(
    styles,
    num: str,
    title: str,
    body,
    example: str | None = None,
    how: list[str] | None = None,
):
    """Render one lesson: title + ~5 teaching sentences + example + practice."""
    elems = [P(f"{num}. {title}", styles["h3"])]
    if isinstance(body, (list, tuple)):
        # Join into continuous prose so short lesson lines read like a book paragraph.
        prose = " ".join(s.strip() for s in body if s and s.strip())
        elems.append(P(prose, styles["body"]))
    else:
        elems.append(P(body, styles["body"]))
    if example:
        elems.extend(
            section_box(
                styles,
                "مثال کاربردی",
                [example],
                border=STEEL,
                bg=SOFT,
                cap_style="example_cap",
            )
        )
    if how:
        elems.extend(section_box(styles, "کاربرد عملی", how))
    return elems


def add_topics(story, styles, topics):
    """topics items: (num, title, sentences|str, example, how_list)."""
    for t in topics:
        story.extend(topic(styles, *t))


def make_table(styles, headers: list[str], rows: list[list[str]], widths=None):
    # RTL: reverse columns so first logical header appears on the right
    headers_r = list(reversed(headers))
    rows_r = [list(reversed(r)) for r in rows]
    head = [P(h, styles["table_head"]) for h in headers_r]
    body = [[P(c, styles["table_cell"]) for c in row] for row in rows_r]
    data = [head] + body
    if widths is None:
        widths = [16.5 * cm / len(headers)] * len(headers)
    else:
        widths = list(reversed(widths))
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), STEEL),
                ("BACKGROUND", (0, 1), (-1, -1), SOFT),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [SOFT, white]),
                ("GRID", (0, 0), (-1, -1), 0.4, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return t


# ---------------------------------------------------------------------------
# COURSE CONTENT (loaded from expanded lesson modules)
# ---------------------------------------------------------------------------
def _load_chapters():
    from lessons_part1 import CHAPTERS as C1
    from lessons_part2 import CHAPTERS as C2
    from lessons_part3 import CHAPTERS as C3
    from lessons_part3 import (
        PLAN,
        EVAL,
        EVAL_RULES,
        FINAL_TASKS,
        GRAD_STANDARDS,
        ORGS,
        BOOKS,
        ETHICS,
    )
    return C1 + C2 + C3, {
        "PLAN": PLAN,
        "EVAL": EVAL,
        "EVAL_RULES": EVAL_RULES,
        "FINAL_TASKS": FINAL_TASKS,
        "GRAD_STANDARDS": GRAD_STANDARDS,
        "ORGS": ORGS,
        "BOOKS": BOOKS,
        "ETHICS": ETHICS,
    }


def build_story(styles):
    S = styles
    story = []
    chapters, meta = _load_chapters()

    # ===================== COVER =====================
    story.append(Spacer(1, 3.8 * cm))
    story.append(P_latin("INTELLIGENCE MASTERY", S["cover_title"]))
    story.append(P("تسلط بر هوش اطلاعاتی", S["cover_title_fa"]))
    story.append(Spacer(1, 0.3 * cm))
    story.append(
        P(
            "مرجع جامع آموزش هوش اطلاعاتی، تفکر استراتژیک، امنیت و تحلیل پیشرفته",
            S["cover_sub"],
        )
    )
    story.append(Spacer(1, 1.0 * cm))
    story.append(P("سطح: مقدماتی تا پیشرفته", S["cover_meta"]))
    story.append(P("مدت پیشنهادی: ۱۲ ماه", S["cover_meta"]))
    story.append(
        P(
            "روش: نظری، مطالعه موردی، تمرین عملی، شبیه‌سازی و ارزیابی",
            S["cover_meta"],
        )
    )
    story.append(
        P(
            "رویکرد: منابع عمومی، دانش دانشگاهی و استانداردهای امنیتی معتبر",
            S["cover_meta"],
        )
    )
    story.append(Spacer(1, 2.6 * cm))
    story.append(
        P(
            "نسخه آموزشی تکمیلی — هر موضوع در حدود پنج جمله به‌همراه مثال و تمرین",
            S["cover_meta"],
        )
    )
    story.append(PageBreak())

    # ===================== INTRO =====================
    story.append(P("مقدمه و راهنمای استفاده از دوره", S["h1"]))
    story.append(
        P(
            "این سند فهرست سرفصل نیست؛ یک کتابچهٔ آموزشی فشرده است. برای هر موضوع حدود پنج جملهٔ آموزشی، یک مثال ملموس و یک مسیر کاربرد عملی آمده تا پس از مطالعه بتوانید همان مهارت را روی مسئلهٔ واقعی پیاده کنید.",
            S["body"],
        )
    )
    story.append(P("چگونه بخوانید و تمرین کنید", S["h2"]))
    for b in [
        "هر موضوع را مثل یک درس کوتاه بخوانید: ابتدا پنج جمله، بعد مثال، بعد تمرین همان موضوع.",
        "همیشه بین واقعیت، فرضیه، استنباط و نظر خط بکشید؛ این عادت پایهٔ تمام فصل‌هاست.",
        "برای هر تحلیل، منابع را ثبت کنید و سطح اطمینان خود را اعلام کنید.",
        "هیچ تمرینی خارج از چارچوب قانونی و اخلاقی انجام نشود؛ فقط منابع عمومی و محیط‌های آزمایشگاهی مجاز.",
        "در پایان هر ماه، خروجی تعریف‌شده در برنامهٔ ۱۲ماهه را تکمیل و با خودارزیابی پنج‌شاخصی بسنجید.",
    ]:
        story.append(P("• " + b, S["bullet"]))

    story.append(P("فهرست بخش‌ها", S["h2"]))
    seen = []
    for ch in chapters:
        part = ch.get("part")
        if part and part not in seen:
            seen.append(part)
            story.append(P(part, S["toc"]))
    story.append(PageBreak())

    # ===================== CHAPTERS =====================
    prev_part = None
    for ch in chapters:
        part = ch.get("part")
        if part and part != prev_part:
            story.append(P(part, S["h1"]))
            prev_part = part
        story.append(P(ch["chapter"], S["h2"]))
        if ch.get("intro"):
            story.append(P(ch["intro"], S["body"]))
        add_topics(story, S, ch["topics"])

        if ch.get("tools_table"):
            story.append(P(ch.get("tools_title") or "ابزارهای تحلیلی", S["h2"]))
            tbl = ch["tools_table"]
            story.append(make_table(S, tbl[0], tbl[1:], widths=[5 * cm, 11.5 * cm]))
            story.append(Spacer(1, 10))
        if ch.get("tools"):
            story.append(P(ch.get("tools_title") or "ابزارها", S["h2"]))
            for tool in ch["tools"]:
                story.append(P("• " + tool, S["bullet"]))
        if ch.get("extra_items"):
            story.append(P(ch.get("extra_title") or "منابع تکمیلی", S["h2"]))
            for item in ch["extra_items"]:
                story.append(P("• " + item, S["bullet"]))
        if ch.get("report_template"):
            story.append(P("قالب گزارش نهایی استاندارد", S["h2"]))
            for i, item in enumerate(ch["report_template"], 1):
                story.append(P(f"{i}. {item}", S["bullet"]))
        if ch.get("exercise"):
            story.append(P(ch.get("exercise_title") or "تمرین عملی", S["h2"]))
            story.append(P(ch["exercise"], S["body"]))
        story.append(PageBreak())

    # ===================== 12-MONTH PLAN =====================
    story.append(P("برنامه اجرایی ۱۲ ماهه", S["h1"]))
    story.append(
        P(
            "هر ماه یک موضوع محوری، یک خروجی مشخص، و خودارزیابی پنج‌شاخصی دارد. بدون خروجی ماهانه، مطالعه انباشته می‌شود اما مهارت ساخته نمی‌شود.",
            S["body"],
        )
    )
    plan = meta["PLAN"]
    story.append(make_table(S, plan[0], plan[1:], widths=[2 * cm, 6 * cm, 8.5 * cm]))
    story.append(Spacer(1, 12))

    story.append(P("سیستم ارزیابی پیشرفت", S["h2"]))
    story.append(
        P(
            "در پایان هر ماه در پنج حوزه ارزیابی شوید. حد نصاب پیشنهادی قبولی: ۸۰ از ۱۰۰.",
            S["body"],
        )
    )
    ev = meta["EVAL"]
    story.append(make_table(S, ev[0], ev[1:], widths=[10 * cm, 6.5 * cm]))
    story.append(Spacer(1, 8))
    story.append(P("برای هر فصل باید:", S["h3"]))
    for x in meta["EVAL_RULES"]:
        story.append(P("• " + x, S["bullet"]))
    story.append(PageBreak())

    # ===================== FINAL PROJECT =====================
    story.append(P("پروژه نهایی: Intelligence Analyst Simulation", S["h1"]))
    story.append(
        P(
            "سناریو: یک کشور فرضی با بحران اقتصادی، تنش سیاسی، حملات سایبری و تغییرات سریع فناوری روبه‌رو است.",
            S["body"],
        )
    )
    story.append(P("وظایف الزامی", S["h2"]))
    for i, t in enumerate(meta["FINAL_TASKS"], 1):
        story.append(P(f"{i}. {t}", S["bullet"]))

    story.append(P("استاندارد نهایی فارغ‌التحصیلی", S["h2"]))
    story.append(P("در پایان برنامه باید بتوانید:", S["body"]))
    for i, t in enumerate(meta["GRAD_STANDARDS"], 1):
        story.append(P(f"{i}. {t}", S["bullet"]))
    story.append(PageBreak())

    # ===================== RESOURCES & ETHICS =====================
    story.append(P("منابع اصلی و معتبر", S["h1"]))
    story.append(P("منابع سازمانی", S["h2"]))
    for o in meta["ORGS"]:
        story.append(P("• " + o, S["bullet"]))
    story.append(P("کتاب‌های پیشنهادی", S["h2"]))
    for b in meta["BOOKS"]:
        story.append(P("• " + b, S["bullet"]))
    story.append(P("اصول اخلاقی و محدودیت‌های حرفه‌ای", S["h2"]))
    story.append(
        P(
            "تمام آموزش‌ها فقط در چارچوب قانون و اخلاق اجرا می‌شوند:",
            S["body"],
        )
    )
    for e in meta["ETHICS"]:
        story.append(P("• " + e, S["bullet"]))
    story.append(Spacer(1, 16))
    story.append(
        P(
            "این دوره برای توسعه مهارت‌های تحلیل اطلاعات، امنیت دفاعی، پژوهش، مدیریت ریسک و تصمیم‌گیری طراحی شده است.",
            S["body"],
        )
    )
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT))
    story.append(Spacer(1, 8))
    story.append(
        P(
            "پایان سند — Intelligence Mastery Curriculum (نسخه آموزشی تکمیلی با مثال)",
            S["h2"],
        )
    )
    story.append(
        P(
            "پس از اتمام ۱۲ ماه و پروژه نهایی، مهارت شما باید قابل نمایش در قالب گزارش‌های مستند، مدل‌های تهدید، و تصمیم‌های قابل دفاع در عدم قطعیت باشد.",
            S["body"],
        )
    )
    return story


def main():
    out_dir = Path(__file__).resolve().parent
    artifacts = Path("/opt/cursor/artifacts")
    artifacts.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "Intelligence_Mastery_Course.pdf"
    artifact_path = artifacts / "Intelligence_Mastery_Course.pdf"

    styles = build_styles()
    doc = CourseDoc(
        str(out_path),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="Intelligence Mastery Course",
        author="Intelligence Mastery Curriculum",
    )

    frame = Frame(
        doc.leftMargin,
        doc.bottomMargin,
        doc.width,
        doc.height,
        id="normal",
    )
    cover_frame = Frame(
        doc.leftMargin,
        doc.bottomMargin,
        doc.width,
        doc.height,
        id="cover",
    )

    doc.addPageTemplates(
        [
            PageTemplate(id="Cover", frames=[cover_frame], onPage=add_cover_bg),
            PageTemplate(id="Body", frames=[frame], onPage=add_page_number),
        ]
    )

    story = build_story(styles)
    from reportlab.platypus import NextPageTemplate

    final_story = [NextPageTemplate("Body")] + story
    doc.build(final_story)

    import shutil

    shutil.copy2(out_path, artifact_path)
    print(f"Wrote: {out_path}")
    print(f"Artifact: {artifact_path}")
    print(f"Size: {out_path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
