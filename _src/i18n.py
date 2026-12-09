"""Translation helpers for the Hoi Plofje site build.

Text is translated in "units": the inner HTML of the smallest blocks that hold text
(a paragraph, a heading, a card link), so whole sentences are translated together.
Inline tags inside a unit become numbered placeholders, like <0>bold</0> or <1/>,
which the translation keeps; the build puts the real tags back afterwards.

_src/i18n/en.json lists every unit (id -> English text). Each language file
_src/i18n/<lang>.json maps the same ids to translations. Missing ids fall back to English.
"""
import hashlib
import html
import json
import os
import re

LANGS = [
    # code, native name, og locale, direction
    ('en', 'English', 'en_US', 'ltr'),
    ('es', 'Español', 'es_ES', 'ltr'),
    ('tl', 'Tagalog', 'tl_PH', 'ltr'),
    ('zh', '中文（简体）', 'zh_CN', 'ltr'),
    ('id', 'Bahasa Indonesia', 'id_ID', 'ltr'),
    ('vi', 'Tiếng Việt', 'vi_VN', 'ltr'),
    ('ar', 'العربية', 'ar_AR', 'rtl'),
]
HREFLANG = {'zh': 'zh-Hans'}

BLOCK = {'div', 'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'li', 'ul', 'ol', 'section', 'article', 'main', 'nav', 'header',
         'footer', 'table', 'thead', 'tbody', 'tr', 'td', 'th', 'details', 'summary', 'figure', 'blockquote', 'dc-import',
         'html', 'body', 'x-dc'}
VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'source', 'path', 'circle', 'rect', 'line', 'polyline'}
ATTRS = ('alt', 'aria-label', 'title', 'placeholder', 'heading')
TAG = re.compile(r'<(/?)([a-zA-Z][\w-]*)((?:[^>"\']|"[^"]*"|\'[^\']*\')*?)(/?)>')

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, 'i18n')


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def uid(text):
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:10]


def has_letters(s):
    return bool(re.search(r'[A-Za-z]', html.unescape(re.sub(r'<[^>]+>', '', s))))


class Node:
    __slots__ = ('tag', 'start', 'inner_start', 'inner_end', 'end', 'children', 'parent', 'text')

    def __init__(self, tag, start, inner_start, parent):
        self.tag, self.start, self.inner_start, self.parent = tag, start, inner_start, parent
        self.inner_end = self.end = None
        self.children = []
        self.text = False


def parse(src):
    root = Node('#root', 0, 0, None)
    cur, pos = root, 0
    for m in TAG.finditer(src):
        if m.start() < pos:  # inside an svg we skipped
            continue
        if src[pos:m.start()].strip():
            cur.text = True
        closing, tag = m.group(1), m.group(2).lower()
        if tag == 'svg' and not closing:
            end = src.index('</svg>', m.end()) + 6
            n = Node('svg', m.start(), m.end(), cur)
            n.inner_end, n.end = end - 6, end
            cur.children.append(n)
            pos = end
            continue
        if closing:
            node = cur
            while node is not root and node.tag != tag:
                node = node.parent
            if node is not root:
                node.inner_end, node.end = m.start(), m.end()
                cur = node.parent
        elif tag in VOID or m.group(4):
            n = Node(tag, m.start(), m.end(), cur)
            n.inner_end = n.end = m.end()
            cur.children.append(n)
        else:
            n = Node(tag, m.start(), m.end(), cur)
            cur.children.append(n)
            cur = n
        pos = m.end()
    root.inner_end = root.end = len(src)
    return root


def _blocky(n):
    if n.tag in BLOCK:
        return True
    return any(_blocky(c) for c in n.children)


def _texty(n):
    return n.text or any(_texty(c) for c in n.children if c.tag != 'svg')


def units(src):
    """Yield (start, end) spans of src whose content is one translation unit."""
    out = []

    def walk(n):
        if n.tag == 'svg':
            return
        inline_only = not any(_blocky(c) for c in n.children)
        if n.tag != '#root' and inline_only and _texty(n):
            if n.tag in BLOCK:
                out.append((n.inner_start, n.inner_end))
                return
        mixed = any(_blocky(c) for c in n.children)
        if mixed or n.tag == '#root':
            # loose text and inline children between blocks: group each run
            run_start, run_has = None, False
            last = n.inner_start
            items = n.children + [None]
            for c in items:
                seg_end = c.start if c else n.inner_end
                gap = src[last:seg_end]
                if gap.strip():
                    if run_start is None:
                        run_start = last
                    run_has = True
                if c is None or _blocky(c):
                    if run_start is not None and run_has:
                        s, e = run_start, seg_end
                        out.append((s, e))
                    run_start, run_has = None, False
                    if c is not None:
                        walk(c)
                        last = c.end
                else:
                    if run_start is None:
                        run_start = c.start
                    if _texty(c):
                        run_has = True
                    last = c.end
        else:
            for c in n.children:
                walk(c)
    walk(parse(src))
    return out


def encode(fragment):
    """Inner HTML -> (key with placeholders, list of original tags)."""
    tags = []
    stack = []
    parts = []
    pos = 0
    for m in TAG.finditer(fragment):
        if m.start() < pos:
            continue
        parts.append(fragment[pos:m.start()])
        closing, tag = m.group(1), m.group(2).lower()
        if tag == 'svg' and not closing:
            end = fragment.index('</svg>', m.end()) + 6
            tags.append(fragment[m.start():end])
            parts.append(f'<{len(tags) - 1}/>')
            pos = end
            continue
        if closing:
            idx = stack.pop() if stack else None
            tags.append(m.group(0))
            parts.append(f'</{idx}>' if idx is not None else '')
        elif tag in VOID or m.group(4):
            tags.append(m.group(0))
            parts.append(f'<{len(tags) - 1}/>')
        else:
            tags.append(m.group(0))
            stack.append(len(tags) - 1)
            parts.append(f'<{len(tags) - 1}>')
        pos = m.end()
    parts.append(fragment[pos:])
    lead = re.match(r'\s*', fragment).group(0)
    trail = re.search(r'\s*$', fragment).group(0)
    return norm(''.join(parts)), tags, lead, trail


def decode(text, tags, lead, trail):
    # closing placeholders map to the closing tag that followed its opener
    opener_close = {}
    stack = []
    for i, t in enumerate(tags):
        if t.startswith('</'):
            if stack:
                opener_close[stack.pop()] = t
        elif not (t.startswith('<svg') or t.endswith('/>') or re.match(r'<(br|img|input|hr|source)\b', t)):
            stack.append(i)

    def rep(m):
        slash_close, n, self_close = m.group(1), int(m.group(2)), m.group(3)
        if n >= len(tags):
            return ''
        if slash_close:
            return opener_close.get(n, '')
        return tags[n]
    return lead + re.sub(r'<(/?)(\d+)(/?)>', rep, text) + trail


class Catalog:
    def __init__(self):
        self.en = {}
        self.tr = {}
        for code, *_ in LANGS[1:]:
            p = os.path.join(DIR, code + '.json')
            self.tr[code] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
        self.missing = {code: set() for code, *_ in LANGS[1:]}

    def t(self, text, lang):
        key = norm(text)
        if not has_letters(key):
            return text
        i = uid(key)
        self.en[i] = key
        if lang == 'en':
            return text
        got = self.tr[lang].get(i)
        if got is None:
            self.missing[lang].add(i)
            return text
        return got

    def fragment(self, frag, lang):
        key, tags, lead, trail = encode(frag)
        if not has_letters(key):
            return frag
        i = uid(key)
        self.en[i] = key
        if lang == 'en':
            return frag
        got = self.tr[lang].get(i)
        if got is None:
            self.missing[lang].add(i)
            return frag
        return decode(got, tags, lead, trail)

    def page(self, src, lang):
        """Translate every unit and translatable attribute in a page's markup."""
        spans = units(src)
        out, pos = [], 0
        for s, e in sorted(spans):
            if s < pos:
                continue
            out.append(src[pos:s])
            out.append(self.fragment(src[s:e], lang))
            pos = e
        out.append(src[pos:])
        res = ''.join(out)

        def attr(m):
            val = html.unescape(m.group(2))
            if not has_letters(val):
                return m.group(0)
            return f'{m.group(1)}="{html.escape(self.t(val, lang), quote=True)}"'
        return re.sub(r'\b(%s)="([^"]*)"' % '|'.join(ATTRS), attr, res)

    def save_english(self):
        os.makedirs(DIR, exist_ok=True)
        json.dump(dict(sorted(self.en.items())), open(os.path.join(DIR, 'en.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=0)
