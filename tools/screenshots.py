#!/usr/bin/env python
"""يلتقط لقطات موثقة لموقع المكتبة العلمية.
التشغيل (من جذر المستودع): python -m http.server 8812 --bind 127.0.0.1 ثم python tools/screenshots.py
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get('ALMAKTABA_URL', 'http://127.0.0.1:8812/')
OUT = Path(__file__).resolve().parent.parent / 'docs' / 'screenshots'
OUT.mkdir(parents=True, exist_ok=True)


def shot_browse(page, cat, name):
    page.click('.chip[data-cat="%s"]' % cat)
    page.wait_for_timeout(250)
    page.evaluate("window.scrollTo(0, document.getElementById('browse').offsetTop - 84)")
    page.wait_for_timeout(300)
    page.screenshot(path=str(OUT / name))


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, channel='msedge')
    ctx = browser.new_context(viewport={'width': 1440, 'height': 1000}, locale='ar')
    page = ctx.new_page()
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_selector('.project-card')
    page.wait_for_timeout(300)
    page.screenshot(path=str(OUT / '01-home.png'))

    page.click('.chip[data-cat="all"]')
    page.wait_for_timeout(200)
    page.evaluate("window.scrollTo(0, document.getElementById('browse').offsetTop - 84)")
    page.wait_for_timeout(300)
    page.screenshot(path=str(OUT / '02-browse.png'))

    shot_browse(page, 'cyber', '03-cyber.png')
    shot_browse(page, 'arabic', '04-arabic.png')
    shot_browse(page, 'usb', '05-usb.png')
    shot_browse(page, 'books', '06-books.png')
    shot_browse(page, 'os', '07-os.png')
    shot_browse(page, 'mine', '08-mine.png')

    # الوضع الليلي
    page.click('#themeToggle')
    page.wait_for_timeout(300)
    shot_browse(page, 'all', '09-dark.png')
    page.click('#themeToggle')

    # البحث
    page.fill('#searchInput', 'وراقة')
    page.wait_for_timeout(250)
    page.evaluate("window.scrollTo(0, document.getElementById('browse').offsetTop - 84)")
    page.wait_for_timeout(250)
    page.screenshot(path=str(OUT / '10-search.png'))
    ctx.close()

    # الجوال
    mctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ar')
    mp = mctx.new_page()
    mp.goto(BASE, wait_until='networkidle')
    mp.wait_for_selector('.project-card')
    mp.wait_for_timeout(300)
    mp.screenshot(path=str(OUT / '11-mobile-home.png'))
    mp.evaluate("window.scrollTo(0, document.getElementById('browse').offsetTop - 70)")
    mp.wait_for_timeout(300)
    mp.screenshot(path=str(OUT / '12-mobile-browse.png'))
    mp.fill('#searchInput', 'وراقة')
    mp.wait_for_timeout(250)
    mp.evaluate("window.scrollTo(0, document.getElementById('browse').offsetTop - 70)")
    mp.wait_for_timeout(250)
    mp.screenshot(path=str(OUT / '13-mobile-search.png'))
    mctx.close()
    browser.close()
print('screenshots saved to', OUT)
