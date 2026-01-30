"""
Scan repository for Django templates and modernize them to extend templates/base.html.
Backs up original files with a .bak before modifying.
Skip partials, emails, errors directories to avoid non-page templates.

Run: python3 scripts/modernize_templates.py
"""
import sys
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_GLOBS = ['**/*.html']
EXCLUDE_DIRS = ['partials', 'emails', 'errors', 'admin', 'components']
BACKUP_SUFFIX = '.bak_modernize'

def should_skip(path: Path):
    parts = [p.lower() for p in path.parts]
    for ex in EXCLUDE_DIRS:
        if ex in parts:
            return True
    # don't touch base
    if path.name == 'base.html':
        return True
    return False

TITLE_RE = re.compile(r'<title>(.*?)</title>', re.I|re.S)

def modernize_file(p: Path):
    txt = p.read_text(encoding='utf-8')
    if "{% extends 'base.html' %}" in txt or '{% extends "base.html" %}' in txt:
        return False

    m = TITLE_RE.search(txt)
    title = (m.group(1).strip() if m else p.stem.replace('_',' ').title())

    # backup
    bak = p.with_suffix(p.suffix + BACKUP_SUFFIX)
    bak.write_text(txt, encoding='utf-8')

    # strip existing outer html/head/body tags if present
    body = txt
    # try to extract body content
    body_match = re.search(r'<body[^>]*>(.*?)</body>', txt, re.I|re.S)
    if body_match:
        body = body_match.group(1).strip()
    else:
        # remove doctype and head/title if present
        body = re.sub(r'<!doctype html.*?>', '', body, flags=re.I|re.S)
        body = re.sub(r'<head.*?>.*?</head>', '', body, flags=re.I|re.S)

    # compact indentation
    body = body.strip()

    new = []
    new.append("{% extends 'base.html' %}")
    new.append("{% load static %}")
    new.append("{% block title %}" + title + " | University eVoting{% endblock %}")
    new.append('{% block extra_head %}')
    new.append('  <style>')
    new.append('    /* Page-level micro-animations and responsive helpers injected automatically */')
    new.append('    .reveal-fade{opacity:0; transform:translateY(8px); animation:revealFade .6s ease forwards;}')
    new.append('    @keyframes revealFade{to{opacity:1; transform:translateY(0);}}')
    new.append('    @media (max-width:720px){ .wrap{padding:12px} }')
    new.append('  </style>')
    new.append('{% endblock %}')
    new.append('{% block content %}')
    new.append('  <div class="wrap reveal-fade">')
    new.append('    <!-- original content below (auto-wrapped) -->')
    new.append(body)
    new.append('  </div>')
    new.append('{% endblock %}')
    new.append('{% block extra_js %}')
    new.append('  <script>')
    new.append('    // small enhancement: stagger reveal for elements with .reveal-fade')
    new.append("    document.addEventListener('DOMContentLoaded', ()=>{ const els = document.querySelectorAll('.reveal-fade'); els.forEach((el,i)=> el.style.animationDelay = (i*60)+'ms'); });")
    new.append('  </script>')
    new.append('{% endblock %}')

    p.write_text('\n'.join(new), encoding='utf-8')
    return True


def main():
    modified = []
    for pattern in TEMPLATE_GLOBS:
        for p in ROOT.glob(pattern):
            if p.is_file() and p.suffix == '.html':
                # consider only files inside 'templates' folders
                if 'templates' not in [pp.name for pp in p.parents]:
                    continue
                if should_skip(p):
                    continue
                try:
                    changed = modernize_file(p)
                    if changed:
                        modified.append(str(p.relative_to(ROOT)))
                except Exception as e:
                    print(f'Error processing {p}: {e}', file=sys.stderr)
    print('\nModified files:')
    for m in modified:
        print(' -', m)
    print(f'Backups created with suffix "{BACKUP_SUFFIX}" alongside originals.')

if __name__ == '__main__':
    main()
