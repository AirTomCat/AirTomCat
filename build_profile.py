import html
import json
import os
import textwrap
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

# ── CONFIGURATION ────────────────────────────────────────────────────────────
USERNAME = "AirTomCat"
MAX_BENTO_CARDS = 6          # Number of featured Bento cards (use an even number: 4, 6, 8)
INCLUDE_FORKS = False        # Set True if you want forked repos included
EXCLUDE_REPOS = {USERNAME}   # Always hide the profile README repo itself

PORTFOLIO_URL = "https://kevinjeromedavy.dev"
LINKEDIN_URL = "https://linkedin.com/in/kevdavy"
EMAIL_ADDR = "kevindavycode@hotmail.com"
# ─────────────────────────────────────────────────────────────────────────────

OUT = Path("assets")
OUT.mkdir(exist_ok=True)

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', 'Fira Code', Menlo, Consolas, monospace"
ACCENTS = ["#38BDF8", "#10B981", "#F59E0B", "#A78BFA"]


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def fetch_repos(username: str) -> list[dict]:
    url = f"https://api.github.com/users/{username}/repos?type=owner&sort=pushed&per_page=100"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{username}-Profile-Builder",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    repos = []
    for r in data:
        if r.get("private") or r.get("archived"):
            continue
        if not INCLUDE_FORKS and r.get("fork"):
            continue
        if r["name"] in EXCLUDE_REPOS:
            continue
        repos.append(r)

    # Newest activity first so newly created or updated repos jump to #01
    repos.sort(key=lambda r: r.get("pushed_at") or r.get("created_at") or "", reverse=True)
    return repos


def format_month_year(iso_str: str) -> str:
    if not iso_str:
        return "ACTIVE"
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    return dt.strftime("%b %Y").upper()


def wrap_description(repo: dict) -> tuple[str, str]:
    desc = (repo.get("description") or "").strip()
    if not desc:
        lang = repo.get("language") or "code"
        desc = f"Public {lang} repository on GitHub — explore source code and commits."
    lines = textwrap.wrap(desc, width=48)
    if len(lines) == 0:
        return ("", "")
    if len(lines) == 1:
        return (lines[0], "")
    line2 = lines[1]
    if len(lines) > 2:
        line2 = line2[:45].rstrip(" ,.;:-") + "..."
    return (lines[0], line2)


def build_hero(repos: list[dict]) -> str:
    total_repos = len(repos)
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)

    lang_counts = Counter(r["language"] for r in repos if r.get("language"))
    top_langs = lang_counts.most_common(3)
    lang_total = sum(c for _, c in top_langs) or 1

    # Build proportional language bar segments (total bar width = 283px)
    bar_colors = ["#38BDF8", "#10B981", "#F59E0B"]
    seg_x = 564
    lang_segments = []
    legend_items = []
    legend_x = 568

    if not top_langs:
        lang_segments.append('<rect x="564" y="133" width="283" height="8" rx="4" fill="#38BDF8"/>')
        legend_items.append(
            f'<circle cx="568" cy="154" r="3" fill="#38BDF8"/>'
            f'<text x="576" y="157" font-family="{FONT_MONO}" font-size="9.5" fill="#94A3B8">Code</text>'
        )
    else:
        for i, (lang, count) in enumerate(top_langs):
            pct = round((count / lang_total) * 100)
            w = max(18, int((count / lang_total) * 283) - 3)
            if i == len(top_langs) - 1:
                w = max(12, 564 + 283 - seg_x)
            color = bar_colors[i % len(bar_colors)]
            lang_segments.append(f'<rect x="{seg_x}" y="133" width="{w}" height="8" rx="3" fill="{color}"/>')
            seg_x += w + 3

            short_lang = lang[:10]
            legend_items.append(
                f'<circle cx="{legend_x}" cy="154" r="3" fill="{color}"/>'
                f'<text x="{legend_x + 8}" y="157" font-family="{FONT_MONO}" font-size="9.5" fill="#94A3B8">{esc(short_lang)} {pct}%</text>'
            )
            legend_x += 94

    bar_heights = [
        14, 24, 18, 32, 26, 36, 20, 28, 38, 22, 30, 35,
        19, 27, 34, 25, 37, 29, 21, 33, 24, 31, 18, 26,
    ]
    bars_svg = []
    for i, h in enumerate(bar_heights):
        x = 564 + i * 12
        y = 212 - h
        delay = round((i % 8) * 0.14, 2)
        dur = round(1.1 + (i % 5) * 0.22, 2)
        color = "#38BDF8" if i < 12 else ("#10B981" if i < 19 else "#F59E0B")
        bars_svg.append(
            f'<rect x="{x}" y="{y}" width="7" height="{h}" rx="2" fill="{color}" '
            f'opacity="0.85" class="eq" style="animation-delay:{delay}s;animation-duration:{dur}s" />'
        )

    chips = [
        ("LINUX MINT", 32, 96),
        ("PYTHON", 136, 76),
        ("FULL-STACK", 220, 96),
        ("LOCAL AI", 324, 84),
    ]
    chips_svg = "\n  ".join(
        f'<rect x="{x}" y="242" width="{w}" height="24" rx="6" fill="#111622" stroke="#222B3E" stroke-width="1"/>'
        f'<text x="{x + w / 2}" y="258" text-anchor="middle" font-family="{FONT_MONO}" '
        f'font-size="10" font-weight="600" letter-spacing="0.8" fill="#CBD5E1">{label}</text>'
        for label, x, w in chips
    )

    synced = datetime.now(timezone.utc).strftime("%d %b %Y")

    css = """
    <style>
      .pulse { animation: pulse 2.2s ease-in-out infinite; }
      .blink { animation: blink 1.1s steps(2, start) infinite; }
      .eq {
        transform-box: fill-box;
        transform-origin: bottom;
        animation: eqWave 1.4s ease-in-out infinite alternate;
      }
      .sweep { animation: sweep 6s linear infinite; }
      @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.28; } }
      @keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
      @keyframes eqWave {
        0% { transform: scaleY(0.32); opacity: 0.45; }
        100% { transform: scaleY(1); opacity: 0.95; }
      }
      @keyframes sweep {
        0% { transform: translateX(-340px); }
        100% { transform: translateX(1040px); }
      }
    </style>
    """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="300" viewBox="0 0 900 300" fill="none">
  <defs>
    <pattern id="dotGrid" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1" fill="#1E293B" opacity="0.7"/>
    </pattern>
    <radialGradient id="topGlow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(200 10) rotate(25) scale(480 220)">
      <stop stop-color="#38BDF8" stop-opacity="0.18"/>
      <stop offset="1" stop-color="#0B0D12" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sweepGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0"/>
      <stop offset="50%" stop-color="#38BDF8" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="frameClip">
      <rect x="1" y="1" width="898" height="298" rx="16"/>
    </clipPath>
  </defs>
  {css}

  <g clip-path="url(#frameClip)">
    <rect width="900" height="300" rx="16" fill="#0B0D12"/>
    <rect width="900" height="300" fill="url(#dotGrid)"/>
    <rect width="900" height="300" fill="url(#topGlow)"/>
    <rect class="sweep" x="0" y="0" width="260" height="300" fill="url(#sweepGrad)"/>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="298.5" rx="16" stroke="#1E2636" stroke-width="1.5"/>

  <!-- Top Console Bar -->
  <circle cx="28" cy="28" r="4" fill="#334155"/>
  <circle cx="44" cy="28" r="4" fill="#334155"/>
  <circle cx="60" cy="28" r="4" fill="#334155"/>
  <text x="80" y="32" font-family="{FONT_MONO}" font-size="11" fill="#64748B" letter-spacing="1.2">AIRTOMCAT // AUTO-SYNC</text>

  <text x="782" y="32" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="#64748B" letter-spacing="0.8">PUNE, IN</text>
  <circle cx="802" cy="28" r="4" fill="#10B981" class="pulse"/>
  <text x="814" y="32" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#10B981" letter-spacing="1">ONLINE</text>
  <line x1="0" y1="52" x2="900" y2="52" stroke="#182030" stroke-width="1"/>

  <!-- Left Identity Column -->
  <text x="32" y="92" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#38BDF8" letter-spacing="2.2">CREATIVE ENGINEER &amp; LOCAL AI BUILDER</text>
  <text x="30" y="142" font-family="{FONT_SANS}" font-size="46" font-weight="800" fill="#F8FAFC" letter-spacing="-1.2">Kevin Davy</text>
  <text x="32" y="168" font-family="{FONT_MONO}" font-size="14" fill="#64748B">@AirTomCat  ·  kevinjeromedavy.dev</text>

  <text x="32" y="202" font-family="{FONT_SANS}" font-size="14" fill="#94A3B8">Building full-stack web apps, Python automation, and</text>
  <text x="32" y="222" font-family="{FONT_SANS}" font-size="14" fill="#94A3B8">local-first AI workflows engineered for tight hardware.</text>

  {chips_svg}

  <!-- Right Live GitHub Telemetry Deck -->
  <rect x="544" y="74" width="324" height="200" rx="12" fill="#06080C" stroke="#1E2636" stroke-width="1.2"/>
  <text x="564" y="98" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="#64748B" letter-spacing="1.2">TELEMETRY // LIVE REPOS</text>
  <rect x="782" y="85" width="66" height="18" rx="4" fill="#0F172A" stroke="#38BDF8" stroke-opacity="0.45"/>
  <text x="815" y="97" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#38BDF8">{total_repos} REPOS</text>

  <text x="564" y="124" font-family="{FONT_MONO}" font-size="10" fill="#94A3B8">LANGUAGE DISTRIBUTION</text>
  <text x="847" y="124" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="#F59E0B">★ {total_stars} STARS</text>

  <rect x="564" y="133" width="283" height="8" rx="4" fill="#131926"/>
  {"".join(lang_segments)}

  {"".join(legend_items)}

  <g>
    {"".join(bars_svg)}
  </g>
  <line x1="564" y1="216" x2="847" y2="216" stroke="#182030" stroke-width="1"/>

  <text x="564" y="236" font-family="{FONT_MONO}" font-size="10.5" fill="#64748B">$ gh sync --owner={esc(USERNAME)}</text>
  <text x="564" y="254" font-family="{FONT_MONO}" font-size="10.5" fill="#10B981">&gt; synced {esc(synced)} · live</text>
  <rect x="752" y="244" width="7" height="12" fill="#38BDF8" class="blink"/>
</svg>"""


def build_button(label: str, sub: str, accent: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="286" height="44" viewBox="0 0 286 44" fill="none">
  <rect x="0.75" y="0.75" width="284.5" height="42.5" rx="10" fill="#0B0D12" stroke="#1E2636" stroke-width="1.5"/>
  <circle cx="20" cy="22" r="4" fill="{accent}"/>
  <text x="34" y="26" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="#F8FAFC" letter-spacing="0.8">{esc(label)}</text>
  <text x="254" y="26" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="#64748B">{esc(sub)}</text>
  <text x="270" y="26" text-anchor="end" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{accent}">↗</text>
</svg>"""


def build_repo_card(index: int, repo: dict) -> str:
    accent = ACCENTS[(index - 1) % len(ACCENTS)]
    idx = f"{index:02d}"
    lang = (repo.get("language") or "CODE").upper()

    raw_title = repo["name"]
    title = raw_title if len(raw_title) <= 26 else raw_title[:24] + "…"
    title_size = 21 if len(title) <= 20 else 18

    line1, line2 = wrap_description(repo)

    # Assemble smart tags (stars, topics, last updated)
    tags = []
    stars = repo.get("stargazers_count", 0)
    if stars > 0:
        tags.append(f"★ {stars}")
    for topic in (repo.get("topics") or [])[:2]:
        tags.append(topic.replace("-", " ").title()[:14])
    tags.append(f"UPD {format_month_year(repo.get('pushed_at', ''))}")

    pills = []
    cx = 24
    for tag in tags:
        w = int(len(tag) * 6.6 + 20)
        if cx + w > 416:
            break
        pills.append(
            f'<rect x="{cx}" y="144" width="{w}" height="22" rx="5" fill="#111622" stroke="#222B3E" stroke-width="1"/>'
            f'<text x="{cx + w / 2}" y="158.5" text-anchor="middle" font-family="{FONT_MONO}" '
            f'font-size="9.5" font-weight="600" fill="#CBD5E1">{esc(tag)}</text>'
        )
        cx += w + 8

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="440" height="186" viewBox="0 0 440 186" fill="none">
  <defs>
    <linearGradient id="accentBar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="438.5" height="184.5" rx="14" fill="#0B0D12" stroke="#1E2636" stroke-width="1.5"/>
  <rect x="24" y="1" width="140" height="2.5" rx="1.25" fill="url(#accentBar)"/>

  <text x="24" y="34" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{accent}" letter-spacing="1.4">{idx} // {esc(lang)}</text>
  <text x="416" y="34" text-anchor="end" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#64748B">↗</text>

  <text x="24" y="68" font-family="{FONT_SANS}" font-size="{title_size}" font-weight="800" fill="#F8FAFC" letter-spacing="-0.4">{esc(title)}</text>
  <text x="24" y="96" font-family="{FONT_SANS}" font-size="13" fill="#94A3B8">{esc(line1)}</text>
  <text x="24" y="116" font-family="{FONT_SANS}" font-size="13" fill="#94A3B8">{esc(line2)}</text>

  <line x1="24" y1="132" x2="416" y2="132" stroke="#182030" stroke-width="1"/>
  {"".join(pills)}
</svg>"""


def build_stack() -> str:
    cols = [
        ("01 // FULL-STACK & WEB", "#38BDF8", [
            "Python · JavaScript · Java",
            "HTML5 · CSS3 · SQL · Git",
            "Installable PWAs · Odoo ERP",
        ]),
        ("02 // LOCAL GENAI & ML", "#10B981", [
            "ComfyUI · LM Studio · OneTrainer",
            "FLUX · SDXL · Wan2.2 · LoRA",
            "GGUF Quantization · TensorFlow",
        ]),
        ("03 // SYSTEMS & DESIGN", "#F59E0B", [
            "Linux Mint & Ubuntu CLI",
            "Figma · Blender · UI Systems",
            "Automation · Analytics · SEO",
        ]),
    ]
    col_blocks = []
    for i, (heading, accent, lines) in enumerate(cols):
        x = 28 + i * 292
        block = [
            f'<circle cx="{x + 4}" cy="38" r="3.5" fill="{accent}"/>',
            f'<text x="{x + 16}" y="42" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{accent}" letter-spacing="1.2">{esc(heading)}</text>',
        ]
        for j, text in enumerate(lines):
            block.append(
                f'<text x="{x}" y="{74 + j * 26}" font-family="{FONT_SANS}" font-size="13" fill="#CBD5E1">{esc(text)}</text>'
            )
        if i < 2:
            div_x = x + 270
            block.append(f'<line x1="{div_x}" y1="24" x2="{div_x}" y2="144" stroke="#182030" stroke-width="1"/>')
        col_blocks.append("\n  ".join(block))

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="168" viewBox="0 0 900 168" fill="none">
  <rect x="0.75" y="0.75" width="898.5" height="166.5" rx="14" fill="#0B0D12" stroke="#1E2636" stroke-width="1.5"/>
  {"".join(col_blocks)}
</svg>"""


def build_readme(featured: list[dict], archived: list[dict]) -> str:
    rows = []
    for i in range(0, len(featured), 2):
        pair = featured[i : i + 2]
        tags = []
        for offset, repo in enumerate(pair):
            num = i + offset + 1
            tags.append(
                f'  <a href="{repo["html_url"]}"><img src="assets/repo-{num:02d}.svg" width="49%" alt="{esc(repo["name"])}" /></a>'
            )
        rows.append('<p align="center">\n' + "\n".join(tags) + "\n</p>")

    archive_block = ""
    if archived:
        bullets = []
        for r in archived:
            desc = (r.get("description") or "Public repository on GitHub.").strip()
            lang = r.get("language") or "Code"
            bullets.append(f"  - **[{r['name']}]({r['html_url']})** — {desc} (`{lang}`)")
        archive_block = (
            "\n<br />\n\n"
            "<details>\n"
            f"  <summary><code>ARCHIVE // ALL OTHER REPOSITORIES ({len(archived)})</code></summary>\n"
            "  <br />\n\n"
            + "\n".join(bullets)
            + "\n\n</details>\n"
        )

    return f"""<!-- AUTO-GENERATED BY build_profile.py — DO NOT EDIT MANUALLY -->
<p align="center">
  <img src="assets/hero.svg" width="100%" alt="Kevin Davy — AirTomCat" />
</p>

<p align="center">
  <a href="{PORTFOLIO_URL}"><img src="assets/btn-portfolio.svg" width="32%" alt="Portfolio" /></a>
  <a href="{LINKEDIN_URL}"><img src="assets/btn-linkedin.svg" width="32%" alt="LinkedIn" /></a>
  <a href="mailto:{EMAIL_ADDR}"><img src="assets/btn-email.svg" width="32%" alt="Email" /></a>
</p>

<br />

{chr(10).join(rows)}

<br />

<p align="center">
  <img src="assets/stack.svg" width="100%" alt="Tech & Local AI Stack" />
</p>
{archive_block}"""


def main():
    repos = fetch_repos(USERNAME)

    # Clean out old card SVGs so renamed/deleted repos don't leave clutter
    for old_file in OUT.glob("card-*.svg"):
        old_file.unlink()
    for old_file in OUT.glob("repo-*.svg"):
        old_file.unlink()

    (OUT / "hero.svg").write_text(build_hero(repos), encoding="utf-8")
    (OUT / "btn-portfolio.svg").write_text(build_button("PORTFOLIO", "kevinjeromedavy.dev", "#38BDF8"), encoding="utf-8")
    (OUT / "btn-linkedin.svg").write_text(build_button("LINKEDIN", "kevdavy", "#10B981"), encoding="utf-8")
    (OUT / "btn-email.svg").write_text(build_button("EMAIL", "Say hello", "#F59E0B"), encoding="utf-8")
    (OUT / "stack.svg").write_text(build_stack(), encoding="utf-8")

    featured = repos[:MAX_BENTO_CARDS]
    archived = repos[MAX_BENTO_CARDS:]

    for idx, repo in enumerate(featured, start=1):
        (OUT / f"repo-{idx:02d}.svg").write_text(build_repo_card(idx, repo), encoding="utf-8")

    Path("README.md").write_text(build_readme(featured, archived), encoding="utf-8")
    print(f"Synced {len(repos)} repos ({len(featured)} featured cards, {len(archived)} archived).")


if __name__ == "__main__":
    main()
