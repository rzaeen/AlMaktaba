#!/usr/bin/env python3
"""يجلب بيانات المشاريع من GitHub API ويولّد بيانات الموقع وملف الفهرس.

المتطلبات: Python 3.9+، وGitHub CLI مسجّل الدخول (gh auth login) أو متغير GITHUB_TOKEN.
التشغيل:
    python tools/fetch_catalog.py
المخرجات:
    data/catalog.js · data/catalog.json · CATALOG.md
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / 'tools' / 'catalog_sources.json'
GH_BIN = os.environ.get('GH_BIN') or shutil.which('gh') or r'C:\Users\kai-rz\OpenBot\Agents\agent-fabdde34-76d9-4c22-8da4-33ce89fd55af\_tmp\gh\bin\gh.exe'
ACCOUNT = 'rzaeen'


def token():
    t = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    if t:
        return t.strip()
    try:
        return subprocess.check_output([GH_BIN, 'auth', 'token'], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        sys.exit('لم أجد رمز وصول لـGitHub. سجّل الدخول عبر gh auth login أو اضبط GITHUB_TOKEN.')


def gql(query, variables, tok):
    req = urllib.request.Request(
        'https://api.github.com/graphql',
        data=json.dumps({'query': query, 'variables': variables}).encode('utf-8'),
        headers={'Authorization': 'Bearer ' + tok, 'User-Agent': 'al-maktaba-catalog-builder', 'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(req, timeout=45) as res:
        return json.loads(res.read().decode('utf-8'))


def ar_num(n):
    return str(n).replace('1', '١').replace('2', '٢').replace('3', '٣').replace('4', '٤').replace('5', '٥').replace('6', '٦').replace('7', '٧').replace('8', '٨').replace('9', '٩').replace('0', '٠')


def md(s):
    return str(s or '').replace('|', '\\|').replace('\n', ' ').strip()


def main():
    sources = json.loads(SOURCES.read_text(encoding='utf-8'))
    categories = sources['categories']
    items = sources['items']
    names = [it['full_name'] for it in items]
    if len(names) != len(set(names)):
        sys.exit('يوجد مشروع مكرر في catalog_sources.json')
    tok = token()
    meta = {}
    # جلب بيانات المستودعات الأصلية على دفعات
    for i in range(0, len(items), 12):
        batch = items[i:i + 12]
        parts = []
        for j, it in enumerate(batch):
            owner, name = it['full_name'].split('/', 1)
            parts.append(
                'r%d: repository(owner: %s, name: %s) { nameWithOwner description url stargazerCount forkCount '
                'diskUsage isArchived isFork homepageUrl pushedAt licenseInfo { spdxId name } primaryLanguage { name } '
                'repositoryTopics(first: 8) { nodes { topic { name } } } }'
                % (j, json.dumps(owner), json.dumps(name))
            )
        res = gql('query { ' + ' '.join(parts) + ' }', {}, tok)
        if res.get('errors'):
            print('WARN:', '; '.join(e.get('message', '') for e in res['errors']), file=sys.stderr)
        data = res.get('data') or {}
        for j, it in enumerate(batch):
            r = data.get('r%d' % j)
            if not r:
                sys.exit('المستودع غير موجود: ' + it['full_name'])
            meta[it['full_name']] = r
    # التحقق من وجود النسخ في حساب المستخدم (للمشاريع المختارة للنسخ والمشاريع الخاصة)
    account = {}
    targets = [it for it in items if it.get('own') or it.get('fork')]
    for i in range(0, len(targets), 20):
        batch = targets[i:i + 20]
        parts = []
        for j, it in enumerate(batch):
            name = it['full_name'].split('/', 1)[1]
            parts.append('a%d: repository(owner: %s, name: %s) { nameWithOwner url isFork }' % (j, json.dumps(ACCOUNT), json.dumps(name)))
        res = gql('query { ' + ' '.join(parts) + ' }', {}, tok)
        data = res.get('data') or {}
        for j, it in enumerate(batch):
            account[it['full_name']] = data.get('a%d' % j)

    merged = []
    for it in items:
        r = meta[it['full_name']]
        lic = it.get('license_override') or (r.get('licenseInfo') or {}).get('spdxId') or 'غير محدد'
        if lic == 'NOASSERTION':
            lic = 'غير محدد'
        own = bool(it.get('own'))
        acc = account.get(it['full_name'])
        in_account = bool(own or (it.get('fork') and acc))
        site = it.get('site_url') or r.get('homepageUrl') or ''
        merged.append({
            'full_name': r['nameWithOwner'],
            'name': r['nameWithOwner'].split('/', 1)[1],
            'category': it['category'],
            'title': it['title'],
            'desc': it['desc'],
            'tags': it.get('tags', []),
            'own': own,
            'selected_for_fork': bool(it.get('fork')),
            'in_account': in_account,
            'account_url': (acc or {}).get('url') or ('https://github.com/' + ACCOUNT + '/' + r['nameWithOwner'].split('/', 1)[1] if in_account else ''),
            'repo_url': r['url'],
            'site_url': site,
            'stars': r['stargazerCount'],
            'forks': r['forkCount'],
            'language': (r.get('primaryLanguage') or {}).get('name') or '',
            'license': lic,
            'archived': bool(r['isArchived']),
            'featured': bool(it.get('featured')),
            'ethics': bool(it.get('ethics')),
            'pushed_at': (r.get('pushedAt') or '')[:10],
            'description_en': r.get('description') or '',
        })

    generated = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    payload = {
        'generated_at': generated,
        'account': ACCOUNT,
        'source_note': 'بيانات المشاريع من GitHub GraphQL API، والوصف العربي محرر يدويًا.',
        'categories': categories,
        'items': merged,
    }
    data_dir = ROOT / 'data'
    data_dir.mkdir(exist_ok=True)
    (data_dir / 'catalog.js').write_text('window.ALMAKTABA = ' + json.dumps(payload, ensure_ascii=False, indent=1) + ';\n', encoding='utf-8')
    (data_dir / 'catalog.json').write_text(json.dumps(payload, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    # توليد الفهرس النصي CATALOG.md
    lines = []
    lines.append('# فهرس المكتبة العلمية')
    lines.append('')
    lines.append('فهرس محدّث آليًا بتاريخ ' + generated + ' من GitHub، مع وصف عربي مختار لكل مشروع. الموقع الحي: <https://rzaeen.github.io/AlMaktaba/>')
    lines.append('')
    lines.append('> المشاريع المنسوخة إلى حسابك تحمل وسم **نسخة في حسابك**، والبقية روابط للأصل تحترم ترخيصه. لا تُنسخ الشيفرات أو الكتب غير المصرح بها.')
    lines.append('')
    total = len(merged)
    in_acc = sum(1 for x in merged if x['in_account'])
    lines.append('**الإجمالي:** ' + ar_num(total) + ' مشروعًا موثقًا، منها ' + ar_num(in_acc) + ' في حسابك. عدد الأقسام: ' + ar_num(len(categories) - 1) + '.')
    lines.append('')
    for cat in categories:
        if cat['id'] == 'all':
            continue
        rows = [x for x in merged if x['category'] == cat['id']]
        if not rows:
            continue
        rows.sort(key=lambda x: (not x['featured'], -x['stars'], x['title']))
        lines.append('## ' + cat['title'] + ' (' + ar_num(len(rows)) + ')')
        lines.append('')
        lines.append(cat.get('subtitle', ''))
        lines.append('')
        lines.append('| المشروع | الوصف | النجوم | الترخيص | في حسابك |')
        lines.append('| --- | --- | ---: | --- | :---: |')
        for x in rows:
            title = '[' + md(x['title']) + '](' + x['repo_url'] + ')'
            if x['site_url']:
                title += ' · [موقع](' + x['site_url'] + ')'
            acc_cell = ('[نسخة في حسابك](' + x['account_url'] + ')') if x['in_account'] else 'رابط الأصل'
            lic = md(x['license'])
            if x['ethics']:
                lic += ' · للاستخدام المصرح به'
            lines.append('| ' + title + ' | ' + md(x['desc']) + ' | ' + ar_num(x['stars']) + ' | ' + lic + ' | ' + acc_cell + ' |')
        lines.append('')
    lines.append('---')
    lines.append('')
    lines.append('أُعدّ هذا الفهرس آليًا عبر `tools/fetch_catalog.py`. جميع الحقوق محفوظة لأصحاب المشاريع الأصلية، والتراخيص مذكورة لكل مشروع.')
    (ROOT / 'CATALOG.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')

    missing = [it['full_name'] for it in items if it.get('fork') and not account.get(it['full_name'])]
    print('OK — projects:', total, '| in account:', in_acc, '| categories:', len(categories) - 1, '| generated:', generated)
    print('forks pending:', len(missing), missing if missing else '')
    for x in merged:
        if x['own'] and x['license'] == 'غير محدد':
            pass
    by_cat = {}
    for x in merged:
        by_cat[x['category']] = by_cat.get(x['category'], 0) + 1
    print('by category:', by_cat)


if __name__ == '__main__':
    main()
