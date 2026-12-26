# -*- coding: utf-8 -*-
"""Draw the page-flow / permission diagram used in the report."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "report" / "figs"
OUT.mkdir(parents=True, exist_ok=True)

BLUE = ("#e8f0fe", "#1d4ed8")
GREEN = ("#e6f4ea", "#137333")
RED = ("#fdecea", "#b91c1c")
AMBER = ("#fff7e0", "#b45309")
GREY = ("#f3f4f6", "#4b5563")

fig, ax = plt.subplots(figsize=(12.6, 7.4))
ax.set_xlim(0, 12.6)
ax.set_ylim(0, 7.5)
ax.axis("off")


def box(x, y, w, h, text, colors, fs=9.2, bold=False):
    fc, ec = colors
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.14",
        fc=fc, ec=ec, lw=1.3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color="#1f2937", linespacing=1.55,
            fontweight="bold" if bold else "normal")


def arrow(x1, y1, x2, y2, label="", color="#4b5563", dy=0.12):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12,
        color=color, lw=1.2, shrinkA=0, shrinkB=0))
    if label:
        ax.text((x1 + x2) / 2, max(y1, y2) + dy, label, ha="center", va="bottom",
                fontsize=7.6, color="#4b5563")


# ---------------- Row 1: guest reads ----------------
y1 = 5.85
box(0.15, y1 + 0.1, 1.55, 0.8, "访客\n（未登录）", GREY, bold=True)
box(2.0, y1, 4.4, 1.0,
    "首页  /\n博主自我介绍 + 全部文章\n（标题、日期、作者，按日期倒序）", BLUE)
box(7.1, y1, 5.0, 1.0,
    "文章详情  /post/<id>/\n阅读全文（访客可见）\n仅作者可见「编辑这篇文章」", BLUE)
arrow(6.4, y1 + 0.5, 7.1, y1 + 0.5, "点击标题")

# ---------------- Row 2: guest tries to write ----------------
y2 = 4.4
box(0.15, y2 + 0.1, 1.55, 0.8, "访客\n（未登录）", GREY, bold=True)
box(2.0, y2, 2.7, 1.0, "访问 /post/new/\n或编辑地址", BLUE)
box(5.3, y2, 2.9, 1.0, "登录页 /accounts/login/\n?next=…", AMBER)
box(8.8, y2, 3.3, 1.0, "登录成功\n跳回 /post/new/", AMBER)
arrow(4.7, y2 + 0.5, 5.3, y2 + 0.5, "未登录")
arrow(8.2, y2 + 0.5, 8.8, y2 + 0.5, "输入账号密码")

# ---------------- Row 3: author writes / edits ----------------
y3 = 2.95
box(0.15, y3 + 0.1, 1.55, 0.8, "作者\nzhouhouyu", GREEN, bold=True)
box(2.0, y3, 2.7, 1.0, "写新文章（空表单）\n标题 + 正文", GREEN)
box(5.3, y3, 2.9, 1.0, "保存：新增 1 篇\nowner = 当前登录用户", GREEN)
box(8.8, y3, 3.3, 1.0, "编辑自己的文章\n预填原值 → 原地更新同一篇", GREEN)
arrow(4.7, y3 + 0.5, 5.3, y3 + 0.5, "保存")
arrow(8.2, y3 + 0.5, 8.8, y3 + 0.5, "点「编辑」")

# ---------------- Row 4: another user is refused ----------------
y4 = 1.5
box(0.15, y4 + 0.1, 1.55, 0.8, "其他用户\nkai", RED, bold=True)
box(2.0, y4, 2.7, 1.0, "访问 /post/<id>/edit/\n（别人的文章）", RED)
box(5.3, y4, 2.9, 1.0, "校验 post.owner\n是否等于 request.user", AMBER)
box(8.8, y4, 3.3, 1.0, "不相等 → 403 Forbidden\n文章内容保持不变", RED)
arrow(4.7, y4 + 0.5, 5.3, y4 + 0.5, "")
arrow(8.2, y4 + 0.5, 8.8, y4 + 0.5, "拒绝")

# ---------------- footer note ----------------
ax.add_patch(FancyBboxPatch((1.0, 0.28), 10.6, 0.68,
                            boxstyle="round,pad=0.02,rounding_size=0.1",
                            fc="#ffffff", ec="#d1d5db", lw=1.0, zorder=1))
ax.text(6.3, 0.62,
        "数据模型 BlogPost：title · text · date_added · owner　｜　"
        "所有保存都写入 SQLite，刷新或重新登录后记录仍在",
        ha="center", va="center", fontsize=9.2, color="#374151", zorder=5)

plt.tight_layout()
plt.savefig(OUT / "page_flow.png", dpi=170, bbox_inches="tight")
plt.close()
print("saved", OUT / "page_flow.png")
