import html
from pathlib import Path

OUT = Path("assets")
OUT.mkdir(exist_ok=True)

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', 'Fira Code', Menlo, Consolas, monospace"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def build_hero() -> str:
    # 24 animated telemetry equalizer bars inside the right-hand hardware monitor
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
    bars_markup = "\n    ".join(bars_svg)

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
      @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.28; }
      }
      @keyframes blink {
        0%, 49% { opacity: 1; }
        50%, 100% { opacity: 0; }
      }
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

  <!-- Outer Obsidian Chassis -->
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
  <text x="80" y="32" font-family="{FONT_MONO}" font-size="11" fill="#64748B" letter-spacing="1.2">AIRTOMCAT // BUILD.26</text>

  <text x="782" y="32" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="#64748B" letter-spacing="0.8">PUNE, IN</text>
  <circle cx="802" cy="28" r="4" fill="#10B981" class="pulse"/>
  <text x="814" y="32" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#10B981" letter-spacing="1">ONLINE</text>
  <line x1="0" y1="52" x2="900" y2="52" stroke="#182030" stroke-width="1"/>

  <!-- Left Identity Column -->
  <text x="32" y="92" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="#38BDF8" letter-spacing="2.2">CREATIVE ENGINEER &amp; LOCAL AI BUILDER</text>
  <text x="30" y="142" font-family="{FONT_SANS}" font-size="46" font-weight="800" fill="#F8FAFC" letter-spacing="-1.2">Kevin Davy</text>
  <text x="32" y="168" font-family="{FONT_MONO}" font-size="14" fill="#64748B">@AirTomCat  ·  kevinjeromedavy.dev</text>

  <text x="32" y="202" font-family="{FONT_SANS}" font-size="14" fill="#94A3B8">Building full-stack web apps, installable PWAs, and</text>
  <text x="32" y="222" font-family="{FONT_SANS}" font-size="14" fill="#94A3B8">local-first GenAI workflows engineered for tight hardware.</text>

  {chips_svg}

  <!-- Right Hardware Telemetry Deck -->
  <rect x="544" y="74" width="324" height="200" rx="12" fill="#06080C" stroke="#1E2636" stroke-width="1.2"/>
  <text x="564" y="98" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="#64748B" letter-spacing="1.2">NODE // RTX 3050 LAPTOP</text>
  <rect x="784" y="85" width="64" height="18" rx="4" fill="#1C1917" stroke="#F59E0B" stroke-opacity="0.45"/>
  <text x="816" y="97" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="#F59E0B">6GB VRAM</text>

  <!-- VRAM Allocation Bar -->
  <text x="564" y="124" font-family="{FONT_MONO}" font-size="10" fill="#94A3B8">VRAM ALLOCATION</text>
  <text x="847" y="124" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="#38BDF8">5.8 / 6.0 GB</text>

  <rect x="564" y="133" width="283" height="8" rx="4" fill="#131926"/>
  <rect x="564" y="133" width="136" height="8" rx="4" fill="#38BDF8"/>
  <rect x="703" y="133" width="84" height="8" rx="4" fill="#10B981"/>
  <rect x="790" y="133" width="48" height="8" rx="4" fill="#F59E0B"/>

  <!-- Mini Legend -->
  <circle cx="568" cy="154" r="3" fill="#38BDF8"/>
  <text x="576" y="157" font-family="{FONT_MONO}" font-size="9.5" fill="#94A3B8">GGUF / LLM</text>
  <circle cx="656" cy="154" r="3" fill="#10B981"/>
  <text x="664" y="157" font-family="{FONT_MONO}" font-size="9.5" fill="#94A3B8">ComfyUI</text>
  <circle cx="732" cy="154" r="3" fill="#F59E0B"/>
  <text x="740" y="157" font-family="{FONT_MONO}" font-size="9.5" fill="#94A3B8">LoRA</text>

  <!-- Live Equalizer Bars -->
  <g>
    {bars_markup}
  </g>
  <line x1="564" y1="216" x2="847" y2="216" stroke="#182030" stroke-width="1"/>

  <!-- Embedded Mini Terminal -->
  <text x="564" y="236" font-family="{FONT_MONO}" font-size="10.5" fill="#64748B">$ run --model=flux-q4 --offload=ram</text>
  <text x="564" y="254" font-family="{FONT_MONO}" font-size="10.5" fill="#10B981">&gt; local-first. zero-cloud. ready</text>
  <rect x="772" y="244" width="7" height="12" fill="#38BDF8" class="blink"/>
</svg>"""


def build_button(label: str, sub: str, accent: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="286" height="44" viewBox="0 0 286 44" fill="none">
  <rect x="0.75" y="0.75" width="284.5" height="42.5" rx="10" fill="#0B0D12" stroke="#1E2636" stroke-width="1.5"/>
  <circle cx="20" cy="22" r="4" fill="{accent}"/>
  <text x="34" y="26" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="#F8FAFC" letter-spacing="0.8">{esc(label)}</text>
  <text x="254" y="26" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="#64748B">{esc(sub)}</text>
  <text x="270" y="26" text-anchor="end" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{accent}">↗</text>
</svg>"""


def build_project_card(idx: str, category: str, title: str, line1: str, line2: str, tags: list[str], accent: str) -> str:
    pills = []
    cx = 24
    for tag in tags:
        w = int(len(tag) * 6.8 + 20)
        pills.append(
            f'<rect x="{cx}" y="144" width="{w}" height="22" rx="5" fill="#111622" stroke="#222B3E" stroke-width="1"/>'
            f'<text x="{cx + w / 2}" y="158.5" text-anchor="middle" font-family="{FONT_MONO}" '
            f'font-size="9.5" font-weight="600" fill="#CBD5E1">{esc(tag)}</text>'
        )
        cx += w + 8
    pills_markup = "\n  ".join(pills)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="440" height="186" viewBox="0 0 440 186" fill="none">
  <defs>
    <linearGradient id="accentBar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="438.5" height="184.5" rx="14" fill="#0B0D12" stroke="#1E2636" stroke-width="1.5"/>
  <rect x="24" y="1" width="140" height="2.5" rx="1.25" fill="url(#accentBar)"/>

  <text x="24" y="34" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{accent}" letter-spacing="1.4">{esc(idx)} // {esc(category)}</text>
  <text x="416" y="34" text-anchor="end" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#64748B">↗</text>

  <text x="24" y="68" font-family="{FONT_SANS}" font-size="21" font-weight="800" fill="#F8FAFC" letter-spacing="-0.4">{esc(title)}</text>
  <text x="24" y="96" font-family="{FONT_SANS}" font-size="13" fill="#94A3B8">{esc(line1)}</text>
  <text x="24" y="116" font-family="{FONT_SANS}" font-size="13" fill="#94A3B8">{esc(line2)}</text>

  <line x1="24" y1="132" x2="416" y2="132" stroke="#182030" stroke-width="1"/>
  {pills_markup}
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


def main():
    (OUT / "hero.svg").write_text(build_hero(), encoding="utf-8")
    (OUT / "btn-portfolio.svg").write_text(build_button("PORTFOLIO", "kevinjeromedavy.dev", "#38BDF8"), encoding="utf-8")
    (OUT / "btn-linkedin.svg").write_text(build_button("LINKEDIN", "Connect", "#10B981"), encoding="utf-8")
    (OUT / "btn-email.svg").write_text(build_button("EMAIL", "Say hello", "#F59E0B"), encoding="utf-8")

    projects = [
        ("card-tcg.svg", "01", "GAME AI", "Pokémon TCG AI Bot",
         "Autonomous strategy engine using state-space",
         "search and custom board-heuristic scoring.",
         ["Python", "Heuristics", "Search AI"], "#38BDF8"),
        ("card-vram.svg", "02", "LOCAL GENAI", "6 GB VRAM AI Pipeline",
         "Offline image, video, and LLM inference tuned",
         "with GGUF offloading, LoRA training & node graphs.",
         ["ComfyUI", "OneTrainer", "LM Studio"], "#10B981"),
        ("card-lumena.svg", "03", "WEB & PWA", "Lumena Dental Studio",
         "Full-stack appointment booking web application",
         "engineered from scratch as an installable PWA.",
         ["HTML5", "CSS3", "JavaScript", "Python"], "#F59E0B"),
        ("card-trails.svg", "04", "E-COMMERCE", "Tiny Trails India",
         "Custom storefront architecture, Odoo ERP admin,",
         "UI design systems, and digital growth campaigns.",
         ["Odoo ERP", "Figma", "Web Design"], "#A78BFA"),
    ]
    for filename, *args in projects:
        (OUT / filename).write_text(build_project_card(*args), encoding="utf-8")

    (OUT / "stack.svg").write_text(build_stack(), encoding="utf-8")
    print(f"Generated {len(list(OUT.glob('*.svg')))} SVG assets in {OUT}/")


if __name__ == "__main__":
    main()
