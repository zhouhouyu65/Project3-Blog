# -*- coding: utf-8 -*-
"""Capture evidence screenshots from the running Django site.

Prerequisite: the site is running at http://127.0.0.1:8000 with ``seed_demo``
data (two starter posts by zhouhouyu, users zhouhouyu / kai / admin).

Run:  python tools/capture_screenshots.py
Output: screenshots/*.png
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)

VIEWPORT = {"width": 1280, "height": 900}
SCALE = 1.5


def shot(page, name):
    page.wait_for_load_state("networkidle")
    page.screenshot(path=str(OUT / name), full_page=True)
    print("saved", name, "->", page.url)


def login(page, username, password):
    page.goto(f"{BASE}/accounts/login/")
    page.fill("#id_username", username)
    page.fill("#id_password", password)
    page.click(".form-actions button[type=submit]")
    page.wait_for_load_state("networkidle")
    print("logged in as", username, "->", page.url)


def main():
    with sync_playwright() as p:
        # Use the locally installed Microsoft Edge (no browser download needed).
        browser = p.chromium.launch(channel="msedge", headless=True)

        # ---------------- 1. Guest (signed out) ----------------
        guest = browser.new_context(viewport=VIEWPORT, device_scale_factor=SCALE)
        page = guest.new_page()

        page.goto(BASE + "/")
        shot(page, "01_guest_home.png")            # public homepage, 2 dated posts

        page.click("a:has-text('Django 入门笔记')")
        shot(page, "02_guest_post_detail.png")     # guest can read the full text

        page.goto(BASE + "/post/new/")
        shot(page, "03_guest_login_required.png")  # redirected to login?next=/post/new/
        guest.close()

        # ---------------- 2. Author publishes and edits ----------------
        author = browser.new_context(viewport=VIEWPORT, device_scale_factor=SCALE)
        ap = author.new_page()
        login(ap, "zhouhouyu", "blog123456")

        ap.click("a.nav-cta")                      # 写文章
        ap.fill("#id_title", "在深大图书馆写代码的一个下午")
        ap.fill("#id_text",
                "今天下午我在深圳大学图书馆四楼写 Django 项目。\n\n"
                "从模型、表单到权限判断，一点点把个人博客跑起来的感觉很踏实。"
                "写代码最好的状态，大概就是安静地坐下来，把一个问题解决掉。\n\n"
                "这篇先记在这里，作为 Project 3 的发布测试。")
        shot(ap, "04_author_new_post_form.png")    # filled new-post form

        ap.click(".form-actions button[type=submit]")   # 保存
        ap.wait_for_load_state("networkidle")
        post_url = ap.url
        print("new post url:", post_url)
        shot(ap, "05_author_new_post_saved.png")   # detail page shows the new post

        ap.click("a:has-text('编辑这篇文章')")
        shot(ap, "06_author_edit_form.png")        # edit form pre-filled with old title

        ap.fill("#id_title", "在深大图书馆写代码的一个下午（修订版）")
        ap.click(".form-actions button[type=submit]")
        ap.wait_for_load_state("networkidle")
        shot(ap, "07_author_edit_saved.png")       # same post shows the new title

        ap.goto(BASE + "/")
        shot(ap, "08_home_after_edit.png")         # homepage: 3 posts, edited title
        author.close()

        # ---------------- 3. Another account tries the same edit ----------------
        other = browser.new_context(viewport=VIEWPORT, device_scale_factor=SCALE)
        op = other.new_page()
        login(op, "kai", "kai123456")

        op.goto(post_url)
        shot(op, "09_other_user_post_detail.png")  # Kai can read, no edit button
        op.goto(post_url.rstrip("/") + "/edit/")
        shot(op, "10_other_user_forbidden.png")    # 403 refusal page
        other.close()

        # ---------------- 4. Admin site ----------------
        admin = browser.new_context(viewport=VIEWPORT, device_scale_factor=SCALE)
        mp = admin.new_page()
        mp.goto(BASE + "/admin/login/")
        mp.fill("#id_username", "admin")
        mp.fill("#id_password", "admin123456")
        mp.click("input[type=submit]")
        mp.wait_for_load_state("networkidle")
        mp.goto(BASE + "/admin/blogs/blogpost/")
        shot(mp, "11_admin_posts.png")             # admin list of BlogPost records
        admin.close()

        browser.close()


if __name__ == "__main__":
    main()
