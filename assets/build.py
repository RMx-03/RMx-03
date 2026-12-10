"""Generates the profile SVGs in this folder. Run: python assets/build.py"""
from pathlib import Path
from xml.sax.saxutils import escape
import xml.dom.minidom

OUT = Path(__file__).parent

# palette: near-black base, deep accents
BG, SURF, LINE = "#07090d", "#0c1117", "#1b2230"
TEXT, MUTED, DIM = "#d6dde6", "#6b7686", "#3a4350"
JADE, JADE_HI = "#2f8f74", "#4fbf9b"
BRASS, INDIGO, PLUM, SLATE = "#a8782f", "#3c4aa8", "#6e3f78", "#2b3442"

SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'Cascadia Code',Consolas,Menlo,monospace"
CW = 0.62  # monospace advance per px of font size, rounded up so chips never clip

STYLE = f"""<style>
.s{{font-family:{SANS}}} .m{{font-family:{MONO}}}
.grow{{transform-box:fill-box;transform-origin:left;animation:grow 1.1s cubic-bezier(.2,.7,.2,1) both}}
.pulse{{animation:pulse 2.4s ease-in-out infinite}}
.fade{{animation:fade .8s ease-out both}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>"""


def t(x, y, s, size, fill, cls="m", weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def chip(x, y, label, color=MUTED, size=11):
    w = round(len(label) * size * CW + 16)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="5" fill="{BG}" stroke="{LINE}"/>'
            + t(x + 8, y + 15, label, size, color)), w


def chips(x, y, labels, color=MUTED, gap=6):
    out = []
    for label in labels:
        svg, w = chip(x, y, label, color)
        out.append(svg)
        x += w + gap
    return "".join(out), x


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>{STYLE}{body}</svg>')


def frame(w, h, label, right=""):
    """Dark console window with a top bar."""
    return (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{SURF}" stroke="{LINE}"/>'
            f'<path d="M1 40H{w-1}" stroke="{LINE}"/>'
            + "".join(f'<circle cx="{22+i*16}" cy="20" r="4.5" fill="{DIM}"/>' for i in range(3))
            + t(78, 25, label, 12, MUTED) + right)


def hero():
    W, H = 840, 430
    b = [frame(W, H, "trace · rmx-03/profile",
               f'<circle cx="{W-74}" cy="20" r="4" fill="{JADE_HI}" class="pulse"/>'
               + t(W - 62, 25, "live", 12, JADE_HI))]
    b.append(t(36, 96, "Rohit Mishra", 40, TEXT, "s", 700))
    b.append(t(38, 126, "AI Systems Engineer", 16, JADE_HI))
    b.append(t(38, 150, "multi-tenant AI platforms · LLM gateways · agents · evals", 13, MUTED))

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

    spans = [  # name, start month, end month, color, text color
        ("excelerate.data_analyst", 0, 3, SLATE, MUTED),
        ("zyrixcraft.founding_eng", 3, 9, SLATE, MUTED),
        ("spacey_science.ai_backend", 9, 15, INDIGO, MUTED),
        ("fox_india.applied_ai", 15, 26, BRASS, "#c9ced6"),
        ("revive_analytics.ai_systems", 19, 29.4, JADE, TEXT),
    ]
    for i, (name, s, e, color, tc) in enumerate(spans):
        y = top + 48 + i * 30
        live = i == len(spans) - 1
        b.append(t(36, y + 12, ("▸ " if live else "  ") + name, 12, JADE_HI if live else tc))
        bx, bw = x0 + s * px, (e - s) * px
        b.append(f'<rect x="{bx:.1f}" y="{y}" width="{bw:.1f}" height="14" rx="3" fill="{color}" '
                 f'class="grow" style="animation-delay:{.15*i:.2f}s"/>')
        if live:
            b.append(f'<circle cx="{bx+bw:.1f}" cy="{y+7}" r="4" fill="{JADE_HI}" class="pulse"/>')
    b.append(f'<path d="M24 {H-40}H{W-24}" stroke="{LINE}"/>')
    b.append(t(36, H - 16, "location=Indore,IN  mode=remote  exp=2y+  status=OK", 12, MUTED))
    b.append(t(W - 36, H - 16, "relucere.vercel.app", 12, JADE_HI, anchor="end"))
    return svg(W, H, "".join(b), "Rohit Mishra, AI Systems Engineer. Career timeline: Excelerate, "
               "Zyrixcraft, Spacey Science, Fox India Voyages, Revive Analytics (current).")


def stack():
    layers = [
        ("models", ["Claude", "Gemini", "OpenAI", "Amazon Bedrock", "VLM / OCR"], PLUM),
        ("gateway", ["LiteLLM", "budgets", "rate limits", "model allow-lists", "multi-tenancy"], JADE),
        ("agents", ["LangGraph", "LangChain", "MCP", "A2A", "RAG", "tool calling"], INDIGO),
        ("evals + obs", ["OpenTelemetry", "LangSmith", "Langfuse", "DeepEval", "Dash0"], BRASS),
        ("backend", ["Python", "FastAPI", "Pydantic", "Spring Boot", "Node.js", "Go"], SLATE),
        ("data", ["PostgreSQL", "Oracle", "Redis", "Celery", "MongoDB", "ChromaDB"], SLATE),
        ("cloud", ["AWS ECS Fargate", "S3", "GCP", "Docker", "GitHub Actions", "Auth0 / OIDC"], SLATE),
    ]
    W, rowh = 840, 40
    H = 56 + len(layers) * rowh + 20
    b = [frame(W, H, "stack.layers", t(W - 24, 25, "request flows top → bottom", 12, DIM, anchor="end"))]
    for i, (name, items, color) in enumerate(layers):
        y = 56 + i * rowh
        b.append(f'<rect x="24" y="{y}" width="4" height="26" rx="2" fill="{color}"/>')
        b.append(t(40, y + 18, name, 12, TEXT if color not in (SLATE,) else MUTED, extra='letter-spacing=".5"'))
        row, _ = chips(170, y + 2, items, "#aab3bf")
        b.append(f'<g class="fade" style="animation-delay:{.08*i:.2f}s">{row}</g>')
        if i < len(layers) - 1:
            b.append(f'<path d="M26 {y+30}V{y+rowh-4}" stroke="{LINE}"/>')
    return svg(W, H, "".join(b), "Tech stack by layer: " + "; ".join(
        f"{n}: {', '.join(i)}" for n, i, _ in layers))


def card(name, status, status_color, lines, tags, accent, fname):
    W, H = 410, 190
    b = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{SURF}" stroke="{LINE}"/>',
         f'<rect x="1" y="20" width="3" height="40" rx="1.5" fill="{accent}"/>',
         t(24, 44, name, 20, TEXT, "s", 700)]
    pw = round(len(status) * 11 * CW + 26)
    b.append(f'<rect x="{W-20-pw}" y="27" width="{pw}" height="22" rx="11" fill="{BG}" stroke="{LINE}"/>'
             f'<circle cx="{W-20-pw+12}" cy="38" r="3.5" fill="{status_color}"/>'
             + t(W - 20 - pw + 21, 42, status, 11, status_color))
    for i, line in enumerate(lines):
        b.append(t(24, 80 + i * 20, line, 13, "#9aa4b1", "s"))
    row, _ = chips(24, H - 42, tags)
    b.append(row)
    (OUT / fname).write_text(svg(W, H, "".join(b), f"{name} ({status}): {' '.join(lines)}"), encoding="utf-8")


def link(label, glyph, color, fname):
    W = round(len(label) * 12 * CW + 58)
    b = (f'<rect x=".5" y=".5" width="{W-1}" height="35" rx="8" fill="{SURF}" stroke="{LINE}"/>'
         + t(16, 23, glyph, 13, color, weight=700) + t(36, 23, label, 12, TEXT))
    (OUT / fname).write_text(svg(W, 36, b, label), encoding="utf-8")


if __name__ == "__main__":
    (OUT / "hero.svg").write_text(hero(), encoding="utf-8")
    (OUT / "stack.svg").write_text(stack(), encoding="utf-8")
    card("Vantage", "live", JADE_HI,
         ["US-stock research that shows its work. Metrics are",
          "deterministic and traceable to their inputs; the",
          "LLM may only interpret evidence it was given."],
         ["LangGraph", "FastAPI", "PostgreSQL", "OTel"], JADE, "p-vantage.svg")
    card("Vortex", "in development", "#d2a253",
         ["An LLM inference runtime from first principles:",
          "request scheduling, continuous batching and",
          "KV-cache management on one constrained GPU."],
         ["PyTorch", "CUDA", "KV-cache", "CI x2 OS"], BRASS, "p-vortex.svg")
    card("Refund Agent", "shipped", "#8f9cf0",
         ["Refund automation where the LLM parses and replies",
          "but cannot approve. Decisions come from deterministic",
          "policy checks, with full audit logs."],
         ["FastAPI", "React", "multi-LLM", "pytest"], INDIGO, "p-refund.svg")
    card("Deep Research Agent", "shipped", "#8f9cf0",
         ["Planner/executor research agent: query decomposition,",
          "live web + document retrieval, and DeepEval scoring",
          "for relevance and factual accuracy."],
         ["LangChain", "RAG", "Tavily", "DeepEval"], PLUM, "p-research.svg")
    link("linkedin", "in", "#5b8fd6", "l-linkedin.svg")
    link("portfolio", "↗", JADE_HI, "l-portfolio.svg")
    link("email", "@", "#d2a253", "l-email.svg")

    for f in OUT.glob("*.svg"):  # self-check: every SVG must be well-formed XML
        xml.dom.minidom.parse(str(f))
    print("ok:", sorted(f.name for f in OUT.glob("*.svg")))
