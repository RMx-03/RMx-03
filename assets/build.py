"""Generates the profile SVGs in this folder.

python assets/build.py         everything (needs network for icons; GITHUB_TOKEN for stats)
python assets/build.py stats   only stats.svg (what the daily GitHub Action runs)
"""
import json
import os
import re
import sys
import urllib.request
import xml.dom.minidom
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent
LOGIN = "RMx-03"
ICONS = "https://cdn.jsdelivr.net/npm/simple-icons@16.40.0/icons/{}.svg"

# palette: neutral black base (no blue tint), high-contrast accents
BG, SURF, LINE = "#000000", "#0a0a0a", "#262626"
TEXT, MUTED, DIM = "#f5f5f5", "#a3a3a3", "#525252"
GREEN, GREEN_HI = "#22c55e", "#4ade80"
ORANGE, VIOLET, PINK, GRAY, YELLOW = "#f97316", "#a855f7", "#ec4899", "#3f3f3f", "#facc15"

SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'Cascadia Code',Consolas,Menlo,monospace"
CW = 0.62  # monospace advance per px of font size, rounded up so chips never clip

EASE = "cubic-bezier(.2,.7,.2,1)"
STYLE = f"""<style>
.s{{font-family:{SANS}}} .m{{font-family:{MONO}}}
.up{{transform-box:fill-box;animation:up .7s {EASE} both}}
.fade{{animation:fade .9s ease-out both}}
.grow{{transform-box:fill-box;transform-origin:left;animation:grow 1.1s {EASE} both}}
.growy{{transform-box:fill-box;transform-origin:top;animation:growy .9s {EASE} both}}
.pulse{{animation:pulse 2.4s ease-in-out infinite}}
.sweep{{animation:sweep 3.6s ease-in-out 1.4s infinite}}
@keyframes up{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes growy{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
@keyframes sweep{{from{{transform:translateX(0)}}to{{transform:translateX(var(--d))}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>"""


def d(i, step=0.08, base=0.0):
    return f'style="animation-delay:{base + i * step:.2f}s"'


def t(x, y, s, size, fill, cls="m", weight=400, anchor="start", extra=""):
    cls_attr = "" if 'class="' in extra else f'class="{cls}" '  # extra may carry font + animation classes
    return (f'<text x="{x}" y="{y}" {cls_attr}font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def chip(x, y, label, color=MUTED, size=11, extra=""):
    w = round(len(label) * size * CW + 16)
    return (f'<g {extra}><rect x="{x}" y="{y}" width="{w}" height="22" rx="5" fill="{BG}" stroke="{LINE}"/>'
            + t(x + 8, y + 15, label, size, color) + "</g>"), w


def chips(x, y, labels, color=MUTED, gap=6, base=0.0):
    out = []
    for i, label in enumerate(labels):
        svg, w = chip(x, y, label, color, extra=f'class="up" {d(i, .06, base)}')
        out.append(svg)
        x += w + gap
    return "".join(out), x


def svg(w, h, body, title, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>{STYLE}'
            f'<defs>{defs}</defs>{body}</svg>')


def frame(w, h, label, right=""):
    """Dark console window with a top bar."""
    return (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{SURF}" stroke="{LINE}"/>'
            f'<path d="M1 40H{w-1}" stroke="{LINE}"/>'
            + "".join(f'<circle cx="{22+i*16}" cy="20" r="4.5" fill="{DIM}"/>' for i in range(3))
            + t(78, 25, label, 12, MUTED) + right)


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")


# ---------------------------------------------------------------- hero

def hero():
    W, H = 840, 430
    b = [frame(W, H, "trace · rmx-03/profile",
               f'<circle cx="{W-74}" cy="20" r="4" fill="{GREEN_HI}" class="pulse"/>'
               + t(W - 62, 25, "live", 12, GREEN_HI))]
    b.append(t(36, 96, "Rohit Mishra", 40, TEXT, "s", 700, extra=f'class="s up" {d(0)}'))
    b.append(t(38, 126, "AI Systems Engineer", 16, GREEN_HI, extra=f'class="m up" {d(1)}'))
    b.append(t(38, 150, "multi-tenant AI platforms · LLM gateways · agents · evals", 13, MUTED,
               extra=f'class="m up" {d(2)}'))

    # career as a span waterfall: x axis = months since Jul 2024
    x0, x1, months = 318, 800, 30
    px = (x1 - x0) / months
    top = 186
    b.append(f'<path d="M24 {top}H{W-24}" stroke="{LINE}"/>')
    b.append(t(36, top + 22, "SPAN", 11, DIM, extra='letter-spacing="1.5"'))
    for label, m in (("2024", 0), ("2025", 6), ("2026", 18)):
        x = x0 + m * px
        b.append(t(x, top + 22, label, 11, DIM))
        b.append(f'<path d="M{x} {top+32}V{H-50}" stroke="{LINE}" stroke-dasharray="2 4"/>')
    now = x0 + 29.4 * px
    b.append(f'<path d="M{now:.1f} {top+30}V{H-50}" stroke="{GREEN}" stroke-opacity=".5" '
             f'stroke-dasharray="3 3" class="fade" {d(0, base=1.4)}/>')
    b.append(t(now, top + 22, "now", 11, GREEN_HI, anchor="middle", extra=f'class="m fade" {d(0, base=1.4)}'))

    spans = [  # name, start month, end month, color, text color
        ("excelerate.data_analyst", 0, 3, GRAY, MUTED),
        ("zyrixcraft.founding_eng", 3, 9, GRAY, MUTED),
        ("spacey_science.ai_backend", 9, 15, VIOLET, MUTED),
        ("fox_india.applied_ai", 15, 26, ORANGE, "#e5e5e5"),
        ("revive_analytics.ai_systems", 19, 29.4, GREEN, TEXT),
    ]
    defs = (f'<linearGradient id="sh"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    for i, (name, s, e, color, tc) in enumerate(spans):
        y = top + 48 + i * 30
        live = i == len(spans) - 1
        b.append(t(36, y + 12, ("▸ " if live else "  ") + name, 12, GREEN_HI if live else tc,
                   extra=f'class="m up" {d(i, .12, .3)}'))
        bx, bw = x0 + s * px, (e - s) * px
        b.append(f'<rect x="{bx:.1f}" y="{y}" width="{bw:.1f}" height="14" rx="3" fill="{color}" '
                 f'class="grow" {d(i, .15, .4)}/>')
        if live:  # a soft highlight sweeps along the current span
            defs += f'<clipPath id="lc"><rect x="{bx:.1f}" y="{y}" width="{bw:.1f}" height="14" rx="3"/></clipPath>'
            b.append(f'<g clip-path="url(#lc)"><rect x="{bx-50:.1f}" y="{y}" width="50" height="14" '
                     f'fill="url(#sh)" class="sweep" style="--d:{bw+50:.0f}px"/></g>')
            b.append(f'<circle cx="{bx+bw:.1f}" cy="{y+7}" r="4" fill="{GREEN_HI}" class="pulse"/>')
    b.append(f'<path d="M24 {H-40}H{W-24}" stroke="{LINE}"/>')
    b.append(t(36, H - 16, "location=Indore,IN  mode=remote  exp=2y+  status=OK", 12, MUTED))
    b.append(t(W - 36, H - 16, "relucere.vercel.app", 12, GREEN_HI, anchor="end"))
    return svg(W, H, "".join(b), "Rohit Mishra, AI Systems Engineer. Career timeline: Excelerate, "
               "Zyrixcraft, Spacey Science, Fox India Voyages, Revive Analytics (current).", defs)


# ---------------------------------------------------------------- section headers & links

def section(name, note):
    W, H = 840, 34
    b = (t(2, 21, "//", 13, GREEN, extra=f'class="m fade"')
         + t(26, 21, name, 13, TEXT, weight=600, extra=f'class="m up"')
         + f'<path d="M{40 + len(name) * 8.2:.0f} 16H{W - 12 - len(note) * 7.2:.0f}" stroke="{LINE}" class="grow" {d(1, base=.1)}/>'
         + t(W - 2, 21, note, 11, DIM, anchor="end", extra=f'class="m fade" {d(2)}'))
    return svg(W, H, b, name)


def link(label, glyph, color, fname, i):
    W = round(len(label) * 12 * CW + 58)
    b = (f'<g class="up" {d(i, .1, .5)}><rect x=".5" y=".5" width="{W-1}" height="35" rx="8" fill="{SURF}" stroke="{LINE}"/>'
         + t(16, 23, glyph, 13, color, weight=700) + t(36, 23, label, 12, TEXT) + "</g>")
    write(fname, svg(W, 36, b, label))


# ---------------------------------------------------------------- project cards

def card(name, status, status_color, lines, tags, accent, fname, i):
    W, H = 410, 190
    base = .15 * i
    b = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{SURF}" stroke="{LINE}"/>',
         f'<rect x="1" y="20" width="3" height="40" rx="1.5" fill="{accent}" class="growy" {d(0, base=base)}/>',
         t(24, 44, name, 20, TEXT, "s", 700, extra=f'class="s up" {d(0, base=base)}')]
    pw = round(len(status) * 11 * CW + 26)
    b.append(f'<g class="fade" {d(0, base=base + .3)}>'
             f'<rect x="{W-20-pw}" y="27" width="{pw}" height="22" rx="11" fill="{BG}" stroke="{LINE}"/>'
             f'<circle cx="{W-20-pw+12}" cy="38" r="3.5" fill="{status_color}" class="pulse"/>'
             + t(W - 20 - pw + 21, 42, status, 11, status_color) + "</g>")
    for j, line in enumerate(lines):
        b.append(t(24, 80 + j * 20, line, 13, "#bdbdbd", "s", extra=f'class="s up" {d(j, .07, base + .15)}'))
    row, _ = chips(24, H - 42, tags, base=base + .4)
    b.append(row)
    write(fname, svg(W, H, "".join(b), f"{name} ({status}): {' '.join(lines)}"))


# ---------------------------------------------------------------- skill tiles

# layer name, accent, tiles: (simple-icons slug or monogram, label, color, url)
SKILLS = [
    ("ai + agents", GREEN, [
        ("langgraph", "LangGraph", "#e5e5e5", "https://www.langchain.com/langgraph"),
        ("langchain", "LangChain", "#e5e5e5", "https://www.langchain.com"),
        ("modelcontextprotocol", "MCP", "#e5e5e5", "https://modelcontextprotocol.io"),
        ("claude", "Claude", "#D97757", "https://www.anthropic.com/claude"),
        ("googlegemini", "Gemini", "#8E75B2", "https://deepmind.google/technologies/gemini/"),
        ("=OAI", "OpenAI", "#e5e5e5", "https://openai.com"),
        ("=BR", "Bedrock", "#c9852b", "https://aws.amazon.com/bedrock/"),
        ("=LL", "LiteLLM", GREEN_HI, "https://www.litellm.ai"),
    ]),
    ("evals + obs", ORANGE, [
        ("opentelemetry", "OTel", "#e0a82e", "https://opentelemetry.io"),
        ("=LS", "LangSmith", "#e5e5e5", "https://www.langchain.com/langsmith"),
        ("=LF", "Langfuse", "#e6b450", "https://langfuse.com"),
        ("=DE", "DeepEval", "#c084fc", "https://deepeval.com"),
        ("pytest", "pytest", "#0A9EDC", "https://pytest.org"),
    ]),
    ("backend", VIOLET, [
        ("python", "Python", "#4B8BBE", "https://www.python.org"),
        ("fastapi", "FastAPI", "#009688", "https://fastapi.tiangolo.com"),
        ("pydantic", "Pydantic", "#E92063", "https://docs.pydantic.dev"),
        ("openjdk", "Java", "#ED8B00", "https://openjdk.org"),
        ("springboot", "Spring", "#6DB33F", "https://spring.io/projects/spring-boot"),
        ("typescript", "TS", "#3178C6", "https://www.typescriptlang.org"),
        ("nodedotjs", "Node.js", "#5FA04E", "https://nodejs.org"),
        ("go", "Go", "#00ADD8", "https://go.dev"),
    ]),
    ("data", PINK, [
        ("postgresql", "Postgres", "#5b8fd6", "https://www.postgresql.org"),
        ("=ORA", "Oracle", "#C74634", "https://www.oracle.com/database/"),
        ("redis", "Redis", "#DC382D", "https://redis.io"),
        ("celery", "Celery", "#37814A", "https://docs.celeryq.dev"),
        ("mongodb", "MongoDB", "#47A248", "https://www.mongodb.com"),
        ("supabase", "Supabase", "#3FCF8E", "https://supabase.com"),
        ("=CH", "ChromaDB", "#e6b450", "https://www.trychroma.com"),
    ]),
    ("cloud", YELLOW, [
        ("=aws", "AWS", "#c9852b", "https://aws.amazon.com"),
        ("googlecloud", "GCP", "#4285F4", "https://cloud.google.com"),
        ("docker", "Docker", "#2496ED", "https://www.docker.com"),
        ("githubactions", "Actions", "#2088FF", "https://github.com/features/actions"),
        ("auth0", "Auth0", "#EB5424", "https://auth0.com"),
    ]),
]


def icon_path(slug):
    with urllib.request.urlopen(ICONS.format(slug), timeout=30) as r:
        return re.search(r' d="([^"]+)"', r.read().decode()).group(1)


def tile(key, label, color, n):
    W = H = 72
    if key.startswith("="):
        glyph = t(36, 38, key[1:], 15 if len(key) <= 3 else 13, color, weight=700, anchor="middle")
    else:
        glyph = f'<g transform="translate(22 12) scale(1.1667)"><path d="{icon_path(key)}" fill="{color}"/></g>'
    defs = (f'<radialGradient id="g"><stop offset="0" stop-color="{color}" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
    b = (f'<g class="up" {d(n, .035, .1)}>'
         f'<rect x=".5" y=".5" width="71" height="71" rx="12" fill="{SURF}" stroke="{LINE}"/>'
         f'<circle cx="36" cy="27" r="24" fill="url(#g)"/>{glyph}'
         + t(36, 61, label, 9.5, "#bdbdbd", anchor="middle") + "</g>")
    return svg(W, H, b, label, defs)


def layer_tile(i, name, accent, count):
    W, H = 150, 72
    b = (f'<g class="up" {d(i, .1)}><rect x=".5" y=".5" width="{W-1}" height="71" rx="12" fill="{BG}" stroke="{LINE}"/>'
         f'<rect x="1" y="16" width="3" height="40" rx="1.5" fill="{accent}" class="growy" {d(i, .1, .2)}/>'
         + t(18, 30, f"layer {i+1:02d}", 10, DIM) + t(18, 49, name, 13, TEXT, weight=600)
         + t(18, 63, f"{count} tools", 10, MUTED) + "</g>")
    return svg(W, H, b, f"{name} layer")


def skills():
    """Writes one SVG per tile and returns the README html for the grid."""
    (OUT / "skills").mkdir(exist_ok=True)
    rows, n = [], 0
    for i, (name, accent, tiles) in enumerate(SKILLS):
        lf = f"skills/layer-{i+1}.svg"
        write(lf, layer_tile(i, name, accent, len(tiles)))
        cells = [f'<img src="./assets/{lf}" height="72" alt="{name}"/>']
        for key, label, color, url in tiles:
            f = f"skills/{re.sub(r'[^a-z0-9]', '', label.lower())}.svg"
            write(f, tile(key, label, color, n))
            n += 1
            cells.append(f'<a href="{url}" title="{label}"><img src="./assets/{f}" height="72" alt="{label}"/></a>')
        rows.append("<p>\n  " + "\n  ".join(cells) + "\n</p>")
    return "\n".join(rows)


# ---------------------------------------------------------------- stats (GitHub GraphQL)

def gql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if "errors" in body:
        raise RuntimeError(body["errors"])
    return body["data"]["user"]


CAL = "contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}"


def fetch_stats():
    u = gql("""query($l:String!){user(login:$l){createdAt
      repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}
      owned:repositories(privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false,first:100){
        nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
      contributionsCollection{%s}}}""" % CAL, l=LOGIN)
    created = datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    today = datetime.now(timezone.utc)
    days, total = {}, 0
    for year in range(created.year, today.year + 1):  # the API caps each window at one year
        start = max(created, datetime(year, 1, 1, tzinfo=timezone.utc))
        end = min(today, datetime(year, 12, 31, 23, 59, 59, tzinfo=timezone.utc))
        c = gql("query($l:String!,$f:DateTime!,$t:DateTime!){user(login:$l){contributionsCollection(from:$f,to:$t){%s}}}"
                % CAL, l=LOGIN, f=start.isoformat(), t=end.isoformat())["contributionsCollection"]["contributionCalendar"]
        total += c["totalContributions"]
        for w in c["weeks"]:
            for day in w["contributionDays"]:
                days[day["date"]] = day["contributionCount"]
    langs = {}
    for repo in u["owned"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return {
        "calendar": u["contributionsCollection"]["contributionCalendar"],
        "total": total, "since": created.strftime("%b %Y"), "repos": u["repositories"]["totalCount"],
        "langs": langs, "days": days, "today": today.date(),
    }


def streaks(days, today):
    """(current, longest) streak in days. Today not counting yet doesn't break the streak."""
    run, longest = 0, 0
    for k in sorted(days):
        run = run + 1 if days[k] > 0 else 0
        longest = max(longest, run)
    current, day = 0, today
    if days.get(day.isoformat(), 0) == 0:
        day -= timedelta(days=1)
    while days.get(day.isoformat(), 0) > 0:
        current += 1
        day -= timedelta(days=1)
    return current, longest


LEVEL = {"NONE": "#161616", "FIRST_QUARTILE": "#14532d", "SECOND_QUARTILE": "#15803d",
         "THIRD_QUARTILE": "#22c55e", "FOURTH_QUARTILE": "#86efac"}
LANG_COLORS = [GREEN, ORANGE, VIOLET, PINK, YELLOW, "#ef4444"]


def stats(s):
    W, H = 840, 350
    cal = s["calendar"]
    last_year = [day for w in cal["weeks"] for day in w["contributionDays"]]
    active = sum(1 for day in last_year if day["contributionCount"] > 0)
    current, longest = streaks(s["days"], s["today"])
    b = [frame(W, H, f"metrics · github.com/{LOGIN}", t(W - 24, 25, f"updated {s['today']}", 12, DIM, anchor="end"))]

    cells = [(f"{cal['totalContributions']:,}", "contributions", "last 12 months"),
             (f"{s['total']:,}", "all-time", f"since {s['since']}"),
             (f"{active}", "active days", "last 12 months"),
             (f"{current}d", "current streak", "consecutive days"),
             (f"{longest}d", "longest streak", "all-time"),
             (f"{s['repos']}", "public repos", "on GitHub")]
    for i, (num, label, sub) in enumerate(cells):
        x = 36 + i * 130
        b.append(f'<g class="up" {d(i, .07)}>' + t(x, 86, num, 26, GREEN_HI if i == 3 else TEXT, "s", 700)
                 + t(x, 106, label, 11, MUTED) + t(x, 121, sub, 10, DIM) + "</g>")

    # heatmap of the last 12 months, cells fade in column by column
    top, x0, step = 160, 64, 14
    b.append(f'<path d="M24 138H{W-24}" stroke="{LINE}"/>')
    for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b.append(t(36, top + r * step + 9, name, 9, DIM))
    last_month = None
    for wi, w in enumerate(cal["weeks"]):
        x = x0 + wi * step
        first = date.fromisoformat(w["contributionDays"][0]["date"])
        if first.month != last_month and wi < len(cal["weeks"]) - 2:
            b.append(t(x, top - 6, first.strftime("%b"), 9, DIM))
            last_month = first.month
        for day in w["contributionDays"]:
            r = (date.fromisoformat(day["date"]).weekday() + 1) % 7  # Sunday first, like GitHub
            b.append(f'<rect x="{x}" y="{top + r * step}" width="11" height="11" rx="2.5" '
                     f'fill="{LEVEL[day["contributionLevel"]]}" class="fade" {d(wi, .018, .3)}/>')

    # language mix across owned, non-fork public repos (notebooks excluded: their bytes are mostly output)
    langs = sorted(((v, k) for k, v in s["langs"].items() if k not in ("Jupyter Notebook",)), reverse=True)
    whole = sum(v for v, _ in langs) or 1
    top6 = langs[:6]
    other = whole - sum(v for v, _ in top6)
    parts = [(k, v, LANG_COLORS[i]) for i, (v, k) in enumerate(top6)] + ([("Other", other, DIM)] if other else [])
    y, x, bw = 284, 36, W - 72
    b.append(f'<clipPath id="lb"><rect x="{x}" y="{y}" width="{bw}" height="8" rx="4"/></clipPath>')
    seg = [f'<g clip-path="url(#lb)"><g class="grow" {d(0, base=.6)}>']
    lx = x
    for i, (k, v, c) in enumerate(parts):
        w = bw * v / whole
        seg.append(f'<rect x="{x:.1f}" y="{y}" width="{w + .5:.1f}" height="8" fill="{c}"/>')
        x += w
        label = f"{k} {100 * v / whole:.1f}%"
        b.append(f'<g class="fade" {d(i, .08, .9)}><circle cx="{lx + 4}" cy="{y + 30}" r="4" fill="{c}"/>'
                 + t(lx + 14, y + 34, label, 11, MUTED) + "</g>")
        lx += 14 + len(label) * 11 * CW + 18
    b.append("".join(seg) + "</g></g>")
    b.append(t(36, y - 12, "languages", 11, DIM))
    return svg(W, H, "".join(b), f"GitHub metrics: {cal['totalContributions']} contributions in the last 12 months, "
               f"{s['total']} all-time, current streak {current} days, longest {longest} days.")


# ---------------------------------------------------------------- main

def build_all():
    write("hero.svg", hero())
    write("h-skills.svg", section("skills", "hover for names · click for docs"))
    write("h-projects.svg", section("projects", "click a card for the repo"))
    write("h-metrics.svg", section("metrics", "refreshed daily by a GitHub Action"))
    card("Vantage", "live", GREEN_HI,
         ["US-stock research that shows its work. Metrics are",
          "deterministic and traceable to their inputs; the",
          "LLM may only interpret evidence it was given."],
         ["LangGraph", "FastAPI", "PostgreSQL", "OTel"], GREEN, "p-vantage.svg", 0)
    card("Vortex", "in development", "#fb923c",
         ["An LLM inference runtime from first principles:",
          "request scheduling, continuous batching and",
          "KV-cache management on one constrained GPU."],
         ["PyTorch", "CUDA", "KV-cache", "CI x2 OS"], ORANGE, "p-vortex.svg", 1)
    card("Refund Agent", "shipped", "#f472b6",
         ["Refund automation where the LLM parses and replies",
          "but cannot approve. Decisions come from deterministic",
          "policy checks, with full audit logs."],
         ["FastAPI", "React", "multi-LLM", "pytest"], VIOLET, "p-refund.svg", 2)
    card("Deep Research Agent", "shipped", "#f472b6",
         ["Planner/executor research agent: query decomposition,",
          "live web + document retrieval, and DeepEval scoring",
          "for relevance and factual accuracy."],
         ["LangChain", "RAG", "Tavily", "DeepEval"], PINK, "p-research.svg", 3)
    link("linkedin", "in", "#5b8fd6", "l-linkedin.svg", 0)
    link("portfolio", "↗", GREEN_HI, "l-portfolio.svg", 1)
    link("email", "@", YELLOW, "l-email.svg", 2)
    grid = skills()
    readme = OUT.parent / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = re.sub(r"(<!-- skills:start -->).*?(<!-- skills:end -->)",
                  lambda m: f"{m.group(1)}\n{grid}\n{m.group(2)}", text, flags=re.S)
    readme.write_text(text, encoding="utf-8")


def self_check():
    d0 = date(2026, 12, 11)
    days = {(d0 - timedelta(days=k)).isoformat(): c for k, c in enumerate([0, 2, 1, 3, 0, 5, 5])}
    assert streaks(days, d0) == (3, 3), streaks(days, d0)  # today empty doesn't break it
    for f in OUT.rglob("*.svg"):  # every SVG must be well-formed XML (GitHub shows broken ones as missing)
        xml.dom.minidom.parse(str(f))


if __name__ == "__main__":
    if sys.argv[1:] != ["stats"]:
        build_all()
    if os.environ.get("GITHUB_TOKEN"):
        write("stats.svg", stats(fetch_stats()))
    elif sys.argv[1:] == ["stats"]:
        sys.exit("GITHUB_TOKEN is required for stats")
    self_check()
    print("ok:", len(list(OUT.rglob("*.svg"))), "svgs")
