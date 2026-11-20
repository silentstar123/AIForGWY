# -*- coding: utf-8 -*-
"""内容核对：审核意见中的数字与原始材料逐一比对（含漏项检查）"""
import os, re, glob
import docx, xlrd

BASE = r"G:\办公\办公\20261118 算力项目窗口指导审核意见"
D = os.path.join(BASE, "按模板改")
MAT = os.path.join(BASE, "廊坊市窗口指导报送材料（16个项目）", "项目材料")
NEW = os.path.join(os.environ["TEMP"], "new5")
WX = r"G:\微信\xwechat_files\wxid_u14y20nncr5g22_5251\msg\file\2026-11"
XLS = os.path.join(WX, "26.11.19 第四批（大型、超大型）(1).xls")

SRC = {
 "01": os.path.join(NEW, "算力基地项目窗口指导1116v3.docx"),
 "04": os.path.join(NEW, "廊坊云风三期窗口指导提报word版（26.11.18最终版）盖章版 - 审核意见版(3).docx"),
 "05": os.path.join(NEW, "新模板-廊坊禹琨窗口指导申请书1118.docx"),
 "06": os.path.join(MAT, "06-科泰智算中心-科泰CKZD11.17.docx"),
 "07": os.path.join(MAT, "07-伊信医疗健康-廊坊伊信医疗健康智算中心项目算力窗口指导书2次.docx"),
 "08": os.path.join(MAT, "08-鹏博士二期-鹏博士廊坊云计算数据中心项目二期-算力基础设施项目窗口指导申请书0722V9.docx"),
 "09": os.path.join(MAT, "09-鸿云数港-2026.11.16-窗口指导申请书-鸿云数港云计算数据中心项目(1).docx"),
 "10": os.path.join(MAT, "10-固安新媒体-固安CKZD11.18(1).docx"),
 "11": os.path.join(MAT, "11-火山引擎--火山引擎河北廊坊数据中心项目(1).docx"),
 "12": os.path.join(MAT, "12-百信信创-百信信创生态创新基地项目窗口指导申请书1027.doc"),
 "13": os.path.join(MAT, "13-海中信-海中信（廊坊）科技服务有限公司-算力基础设施项目窗口指导申请书-2026.11.8.docx"),
 "14": os.path.join(MAT, "14-合盈数据-V2-1020合盈数据（廊坊）临空经济区大数据产业园一区项目.docx"),
 "15": os.path.join(MAT, "15-富恒一期-11.18富恒云数据中心项目一期窗口指导书-报送版.docx"),
 "16": os.path.join(MAT, "16-富恒二期-11.18富恒云数据中心项目二期窗口指导书-报送版.docx"),
 "17": os.path.join(MAT, "申请书（恒远创达 光环三河云计算基地项目）1118(1).docx"),
 "18": os.path.join(MAT, "廊坊《算力基础设施项目窗口指导申请书》（五期）-20261118(1).docx"),
 "20": os.path.join(WX, "区域数据共享测试模型与智能算力中心项目申报书新提纲1119.docx"),
 "22": os.path.join(WX, "大厂工业互联网智能数据中心项目CKZD申请书（廊坊齐初数据科技有限公司）-20261119(1).docx"),
}
PDF = {
 "02": os.path.join(WX, "算力窗口申请书-中利之星数据中心项目11.17(8)(1).pdf"),
 "03": os.path.join(WX, "悠联智慧产业融合与云联服务创新产业园-算力基础设施项目窗口指导申请书0722V10(1).pdf"),
 "19": os.path.join(WX, "信安项目申请书新提纲1117（a1）.pdf"),
 "21": os.path.join(WX, "云港申报材料新提纲1118.pdf"),
}

NUM = re.compile(r"\d+(?:\.\d+)?")


def text_of_docx(p):
    d = docx.Document(p)
    parts = [x.text for x in d.paragraphs]
    for t in d.tables:
        for r in t.rows:
            for c in r.cells:
                parts.append(c.text)
    return "\n".join(parts).replace(",", "")


def text_of_pdf(p):
    import fitz
    return "".join(pg.get_text() for pg in fitz.open(p)).replace(",", "")


sh = xlrd.open_workbook(XLS).sheets()[0]
MAP = {"01": 16, "02": 3, "03": 4, "04": 5, "05": 6, "06": 7, "07": 12, "08": 15,
       "09": 17, "10": 8, "11": 22, "12": 2, "13": 1, "14": 14, "15": 9, "16": 10,
       "17": 11, "18": 13, "19": 19, "20": 20, "21": 21, "22": 18}

out = []
for k in sorted(MAP):
    f = glob.glob(os.path.join(D, k + "-*.docx"))
    if not f:
        out.append("%s 审核意见缺失" % k)
        continue
    mine = text_of_docx(f[0])
    src = ""
    if k in SRC and os.path.exists(SRC[k]):
        try:
            src = text_of_docx(SRC[k])
        except Exception:
            alt = os.path.join(os.environ["TEMP"], "doc2docx", "baixin.docx")
            src = text_of_docx(alt) if os.path.exists(alt) else ""
    elif k in PDF and os.path.exists(PDF[k]):
        try:
            src = text_of_pdf(PDF[k])
        except Exception as e:
            src = ""
            out.append("%s PDF读取失败 %s" % (k, e))
    if not src:
        out.append("%s 无原始材料可比" % k)
        continue
    nums = {n for n in NUM.findall(mine) if len(n) >= 4}
    miss = sorted(n for n in nums if n not in src)
    # 漏项：表中关键字段是否都在正文出现
    r = MAP[k]
    fields = {
        "投资": str(sh.cell(r, 3).value).strip(),
        "机柜": str(sh.cell(r, 4).value).strip(),
        "PUE": str(sh.cell(r, 11).value).strip(),
        "WUE": str(sh.cell(r, 13).value).strip(),
        "回收期": str(sh.cell(r, 15).value).strip(),
    }
    lack = []
    for name, v in fields.items():
        vn = NUM.findall(v.replace(",", ""))
        if vn and vn[0] not in mine:
            lack.append("%s(表:%s)" % (name, v[:12]))
    out.append("%s 待核数字%d 未在原件找到%d%s%s" % (
        k, len(nums), len(miss),
        ("  " + " ".join(miss[:8])) if miss else "",
        ("  【漏】" + "；".join(lack)) if lack else ""))

p = os.path.join(os.environ["TEMP"], "verify.txt")
open(p, "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
