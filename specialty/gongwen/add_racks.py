# -*- coding: utf-8 -*-
"""把汇总表里的标准机架数、IT容量补进"建设方案"段（正文未写到的才补）"""
import os, glob, re
import docx, xlrd
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

D = r"G:\办公\办公\20261118 算力项目窗口指导审核意见\按模板改"
XLS = r"G:\微信\xwechat_files\wxid_u14y20nncr5g22_5251\msg\file\2026-11\26.11.19 第四批（大型、超大型）(1).xls"
MAP = {"01": 16, "02": 3, "03": 4, "04": 5, "05": 6, "06": 7, "07": 12, "08": 15,
       "09": 17, "10": 8, "11": 22, "12": 2, "13": 1, "14": 14, "15": 9, "16": 10,
       "17": 11, "18": 13, "19": 19, "20": 20, "21": 21, "22": 18}
sh = xlrd.open_workbook(XLS).sheets()[0]

for k, r in MAP.items():
    raw = str(sh.cell(r, 4).value).strip()
    m = re.search(r"(\d+)\D*?(\d+(?:\.\d+)?)\s*MW", raw)
    if not m:
        continue
    racks, mw = m.group(1), m.group(2)
    f = glob.glob(os.path.join(D, k + "-*.docx"))[0]
    d = docx.Document(f)
    txt = "\n".join(p.text for p in d.paragraphs)
    if racks in txt:
        continue
    target = None
    ps = d.paragraphs
    for i, p in enumerate(ps):
        if p.text.strip() == "八、建设方案":
            for q in ps[i + 1:]:
                if q.text.strip():
                    target = q
                    break
            break
    if target is None:
        print(k, "未找到建设方案段")
        continue
    add = "；项目规划标准机架%s个，IT总容量%s兆瓦" % (racks, mw)
    new = target.text.rstrip("。") + add + "。"
    for run in list(target.runs):
        run._element.getparent().remove(run._element)
    run = target.add_run(new)
    run.font.name = "仿宋_GB2312"
    run.font.size = Pt(16)
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    rf.set(qn("w:eastAsia"), "仿宋_GB2312")
    rf.set(qn("w:ascii"), "Times New Roman")
    d.save(f)
    print(k, "补入标准机架%s个/%sMW" % (racks, mw))
