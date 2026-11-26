# -*- coding: utf-8 -*-
"""对单个 docx 套用单行材料规范格式"""
import os, re, shutil, sys
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = r"G:\办公\办公\20261118 算力项目窗口指导审核意见\1120项目单行材料"
RE_H1 = re.compile(r"^[一二三四五六七八九十]+、")
RE_H2 = re.compile(r"^（[一二三四五六七八九十]+）")
RE_H3 = re.compile(r"^\d+[、.．]")
SPACES = " \u3000\t\u00a0"


def set_font(run, name, size, bold=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    rf.set(qn("w:eastAsia"), name)
    rf.set(qn("w:ascii"), "Times New Roman")
    rf.set(qn("w:hAnsi"), "Times New Roman")


def add_pageno(sec):
    f = sec.footer
    f.is_linked_to_previous = False
    p = f.paragraphs[0]
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p.add_run("— "), "宋体", 14)
    r = p.add_run(); set_font(r, "宋体", 14)
    for tag, text in (("b", None), ("i", " PAGE "), ("s", None), ("t", "1"), ("e", None)):
        if tag == "b":
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "begin")
        elif tag == "i":
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = text
        elif tag == "s":
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "separate")
        elif tag == "t":
            e = OxmlElement("w:t"); e.text = text
        else:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
        r._element.append(e)
    set_font(p.add_run(" —"), "宋体", 14)


def rewrite(para, parts):
    for r in list(para.runs):
        r._element.getparent().remove(r._element)
    for text, font, size, bold in parts:
        if text:
            set_font(para.add_run(text), font, size, bold)


def looks_title(t):
    return len(t) <= 40 and "。" not in t and not RE_H1.match(t) and not RE_H2.match(t) and not RE_H3.match(t)


def style(src, dst):
    shutil.copyfile(src, dst)
    d = docx.Document(dst)
    sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = sec.bottom_margin = Cm(3.5)
    sec.left_margin = sec.right_margin = Cm(2.7)
    add_pageno(sec)

    ps = d.paragraphs
    texts = [p.text.lstrip(SPACES) for p in ps]
    title_end = -1
    for i, t in enumerate(texts):
        if not t.strip():
            continue
        if looks_title(t.strip()):
            title_end = i
        else:
            break
    title_end = min(title_end, 3)

    for i, p in enumerate(ps):
        t = texts[i]
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = Pt(28)
        # 去掉自动编号
        if p._p.pPr is not None:
            numPr = p._p.pPr.find(qn("w:numPr"))
            if numPr is not None:
                p._p.pPr.remove(numPr)
        if not t.strip():
            continue
        if i <= title_end:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.first_line_indent = Pt(0)
            rewrite(p, [(t.strip(), "方正小标宋简体", 22, False)])
            continue
        if t.rstrip().endswith("：") and len(t) <= 20 and not RE_H2.match(t):
            pf.first_line_indent = Pt(0)
            rewrite(p, [(t, "仿宋_GB2312", 16, False)])
            continue
        pf.first_line_indent = Pt(32)
        if RE_H1.match(t) and len(t) <= 30 and "。" not in t:
            rewrite(p, [(t, "黑体", 16, False)])
        elif RE_H2.match(t):
            m = re.match(r"^（[一二三四五六七八九十]+）[^。]{0,30}。", t)
            if m and len(m.group(0)) < len(t):
                rewrite(p, [(m.group(0), "楷体_GB2312", 16, True), (t[m.end():], "仿宋_GB2312", 16, False)])
            else:
                rewrite(p, [(t, "楷体_GB2312", 16, True)])
        elif RE_H3.match(t) and len(t) <= 30:
            rewrite(p, [(t, "楷体_GB2312", 16, True)])
        else:
            rewrite(p, [(t, "仿宋_GB2312", 16, False)])
    d.save(dst)


src = sys.argv[1]
dst = os.path.join(OUT, os.path.basename(src))
style(src, dst)
print("formatted", os.path.basename(dst))
