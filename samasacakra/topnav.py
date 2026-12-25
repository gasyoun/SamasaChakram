"""Single source of truth for the compact unified Pages top navigation bar.

All links are sibling-relative (zero https:// origins) so offline pages such as
docs/didactics-proto/index.html stay self-contained and CSP-clean.
"""

from __future__ import annotations

ITEMS: tuple[tuple[str, str, str], ...] = (
    ("wheel", "./", "Колесо"),
    ("drumam", "drumam/", "Дерево"),
    ("trainer", "drumam/samasa_trainer.html", "Тренажёр"),
    ("didactics", "didactics-proto/", "Прототип Core 8"),
    ("konspekt", "konspekt/", "Конспект"),
    ("paragrafy", "paragrafy/", "Параграфы"),
    ("indexes", "samasa-indexes.html", "Индексы"),
    ("chastotnosti", "chastotnosti/", "Частоты"),
    ("ocenka", "ocenka/", "Оценка"),
)

TOPNAV_CSS = (
    ".topnav{max-width:1500px;margin:0 auto;padding:8px 16px;display:flex;flex-wrap:wrap;"
    "gap:6px 10px;align-items:center;font-size:.86rem;border-bottom:1px solid var(--line,#d4c9a8);}"
    ".topnav a{color:var(--ink2,var(--mut,#5d5c55));text-decoration:none;padding:2px 8px;"
    "border-radius:999px;border:1px solid transparent;white-space:nowrap;}"
    ".topnav a:hover{color:var(--ink,#20201d);border-color:var(--line,#d4c9a8);}"
    '.topnav a[aria-current="page"]{color:var(--ink,#20201d);border-color:var(--c-tatpurusa,var(--accent,#2a78d6));font-weight:600;}'
    "@media print{.topnav{display:none;}}"
)


def render_topnav(prefix: str = "", active: str = "") -> str:
    """Return <nav class="topnav"> HTML using sibling-relative prefix ('' or '../')."""
    links = []
    for key, rel, label in ITEMS:
        href = f"{prefix}{rel}" if not (prefix and rel == "./") else prefix
        cur = ' aria-current="page"' if key == active else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    return '<nav class="topnav" aria-label="Разделы SamasaChakram">' + "".join(links) + "</nav>"
