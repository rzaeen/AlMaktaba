#!/usr/bin/env python
"""اختبار شامل لموقع المكتبة العلمية عبر Playwright (Edge headless).

التشغيل:
    python -m http.server 8812 --bind 127.0.0.1   # في طرفية أخرى من داخل المستودع
    python tests/e2e.py
يمكن تغيير العنوان عبر ALMAKTABA_URL.
"""
import os
from playwright.sync_api import sync_playwright

BASE = os.environ.get('ALMAKTABA_URL', 'http://127.0.0.1:8812/')
errors, failed = [], []


def watch(page, tag=''):
    page.on('pageerror', lambda e: errors.append(tag + 'PAGE: ' + str(e)))
    page.on('console', lambda m: errors.append(tag + 'CONSOLE: ' + m.text) if m.type == 'error' else None)
    page.on('requestfailed', lambda r: failed.append(tag + r.url))


def reset(page):
    page.fill('#searchInput', '')
    page.wait_for_timeout(120)
    page.click('.chip[data-cat="all"]')
    page.wait_for_timeout(150)


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, channel='msedge')
    ctx = browser.new_context(viewport={'width': 1440, 'height': 1000}, locale='ar')
    page = ctx.new_page()
    watch(page)

    # الرئيسية والبيانات
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_selector('.project-card')
    data = page.evaluate('window.ALMAKTABA')
    total = len(data['items'])
    in_account = sum(1 for x in data['items'] if x['in_account'])
    assert total == 86, total
    assert len(data['categories']) == 8  # الكل + 7 أقسام
    stats = page.locator('.hero-stat strong').all_inner_texts()
    assert stats[0] and stats[1] and stats[2], stats
    assert page.locator('.chip').count() == 8
    assert page.locator('#resultsInfo').inner_text().startswith('عرض ٢٤ من ٨٦')
    assert page.locator('.project-card').count() == 24
    assert page.locator('#featuredShelf .shelf-item').count() == 3
    # كل الروابط الخارجية تفتح بأمان
    bad_links = page.evaluate("Array.from(document.querySelectorAll('a[target=_blank]')).filter(a => !/noopener/.test(a.rel)).map(a => a.href)")
    assert not bad_links, bad_links

    # عرض المزيد
    page.click('#loadMoreBtn')
    page.wait_for_timeout(150)
    assert page.locator('.project-card').count() == 48
    assert 'عرض ٤٨ من ٨٦' in page.locator('#resultsInfo').inner_text()

    # البحث العربي المرن (ة/ه والهمزات)
    page.fill('#searchInput', 'وراقه')
    page.wait_for_timeout(180)
    assert page.locator('.project-card').count() == 1
    assert 'ورّاقة' in page.locator('.card-title').first.inner_text()
    page.fill('#searchInput', 'waraqa')
    page.wait_for_timeout(180)
    assert page.locator('.project-card').count() == 1
    page.click('#clearSearch')
    page.wait_for_timeout(150)
    assert page.input_value('#searchInput') == ''

    # الأقسام
    page.click('.chip[data-cat="cyber"]')
    page.wait_for_timeout(180)
    assert page.locator('.project-card').count() == 20
    assert page.locator('.ethics-line').count() >= 3
    page.click('.chip[data-cat="usb"]')
    page.wait_for_timeout(180)
    assert page.locator('.project-card').count() == 10
    usb_titles = page.locator('.card-title').all_inner_texts()
    assert any('Ollama' in t for t in usb_titles) and any('llamafile' in t for t in usb_titles)
    page.click('.chip[data-cat="arabic"]')
    page.wait_for_timeout(180)
    assert page.locator('.project-card').count() == 12
    page.click('.chip[data-cat="books"]')
    page.wait_for_timeout(180)
    assert page.locator('.project-card').count() == 9
    page.click('.chip[data-cat="os"]')
    page.wait_for_timeout(180)
    assert page.locator('.project-card').count() == 12
    page.click('.chip[data-cat="mine"]')
    page.wait_for_timeout(180)
    assert page.locator('.project-card').count() == 15
    assert page.locator('.account-badge.own').count() == 15

    # مسار سريع
    page.click('.qp-btn[data-path="usb"]')
    page.wait_for_timeout(350)
    assert page.locator('.project-card').count() == 10
    assert page.locator('.chip[data-cat="usb"]').get_attribute('aria-pressed') == 'true'

    # حالة عدم وجود نتائج ثم إعادة الضبط
    page.fill('#searchInput', 'zzzz-not-found')
    page.wait_for_timeout(200)
    assert page.locator('#emptyState').is_visible()
    assert page.locator('#cardsGrid').is_hidden()
    assert page.locator('#loadMoreBtn').is_hidden()
    page.click('#resetFilters')
    page.wait_for_timeout(200)
    assert page.locator('.project-card').count() == 24
    assert page.locator('#emptyState').is_hidden()
    assert page.locator('.chip[data-cat="all"]').get_attribute('aria-pressed') == 'true'

    # البحث الشامل بكلمة «أمن» أو «امن»
    page.fill('#searchInput', 'امن')
    page.wait_for_timeout(200)
    n1 = page.locator('.project-card').count()
    page.fill('#searchInput', 'أمن')
    page.wait_for_timeout(200)
    n2 = page.locator('.project-card').count()
    assert n1 > 0 and n1 == n2, (n1, n2)
    page.click('#clearSearch')
    page.wait_for_timeout(150)

    # ترتيب حسب النجوم: البطاقة الأولى الأعلى نجومًا
    page.select_option('#sortSelect', 'stars')
    page.wait_for_timeout(200)
    top_title = page.locator('.card-title').first.inner_text()
    max_item = max(data['items'], key=lambda x: x['stars'])
    assert top_title == max_item['title'], (top_title, max_item['title'])
    page.select_option('#sortSelect', 'curated')
    page.wait_for_timeout(150)

    # البطاقات: كل بطاقة فيها عنوان ورابط GitHub وترخيص
    for i in range(page.locator('.project-card').count()):
        card = page.locator('.project-card').nth(i)
        assert card.locator('.card-title').inner_text().strip()
        assert card.locator('.card-desc').inner_text().strip()
        assert card.locator('.meta-license').inner_text().strip()
        assert '/github.com/' in card.locator('a.btn-repo').get_attribute('href')

    # الوضع الليلي
    page.click('#themeToggle')
    page.wait_for_timeout(220)
    assert page.evaluate("document.documentElement.getAttribute('data-theme')") == 'dark'
    page.click('#themeToggle')
    page.wait_for_timeout(150)
    assert page.evaluate("document.documentElement.getAttribute('data-theme')") == 'light'

    # اختصار / لتركيز البحث
    page.locator('body').click(position={'x': 5, 'y': 5})
    page.keyboard.press('/')
    page.wait_for_timeout(120)
    assert page.evaluate("document.activeElement.id") == 'searchInput'
    ctx.close()

    # الجوال: لا تمرير أفقي
    mctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ar')
    mp = mctx.new_page()
    watch(mp, 'MOBILE ')
    mp.goto(BASE, wait_until='networkidle')
    mp.wait_for_selector('.project-card')
    assert mp.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    assert mp.locator('.project-card').count() == 24
    mp.click('.chip[data-cat="arabic"]')
    mp.wait_for_timeout(200)
    assert mp.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    assert mp.locator('.project-card').count() == 12
    mp.fill('#searchInput', 'وراقة')
    mp.wait_for_timeout(200)
    assert mp.locator('.project-card').count() == 1
    mctx.close()
    ctx.close()
    browser.close()

assert not errors, errors
assert not failed, failed
print('PASS — اختبار المكتبة العلمية ناجح: ' + str(total) + ' مشروعًا، ' + str(in_account) + ' في الحساب، البحث والأقسام والترتيب والجوال بلا أخطاء')
