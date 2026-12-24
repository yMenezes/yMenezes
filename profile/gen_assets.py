"""Gera os SVGs fixos do perfil: banner, botões, títulos de seção e cards.

Uso: python profile/gen_assets.py   (grava tudo dentro de profile/)
Para mudar um texto, edite as listas abaixo e rode de novo.
"""
from pathlib import Path

from theme import (AMBER, BG, BLUE, BLUE_DEEP, BORDER, DIM, GO, GREEN, MONO, MUTED, ORANGE, PANEL,
                   PANEL2, PINK, SANS, SOFT, TEAL, TEXT, USER, VIOLET, card, esc, fade_in, mono_width,
                   pills, status_pill, svg, text, wrap)

OUT = Path(__file__).parent


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")


# ------------------------------------------------------------------ banner
TYPED = [
    "entregando features de ponta a ponta",
    "escrevendo microsserviços em Go",
    "construindo interfaces com React e TypeScript",
    "gerando manuais com Playwright e IA",
]

CODE = [
    ("local", '"São Paulo, SP"'),
    ("trabalho", '"Frontend Pleno · fintech"'),
    ("estudo", '"ADS · Fatec-SP"'),
    ("stack", '["react", "typescript", "go"]'),
    ("entrega", '"do plano ao deploy"'),
]


def typing_track(phrases, slot=3.6, type_s=1.3, x0=96, size=19):
    """Monta as animações de digitar e apagar cada frase, em ciclo."""
    total = slot * len(phrases)
    clips, groups, cursor_pts = [], [], [(0.0, 0.0)]
    for i, phrase in enumerate(phrases):
        full = mono_width(phrase, size) + 2
        start = i * slot
        pts = [(start, 0.0), (start + type_s, full), (start + slot - 0.5, full), (start + slot - 0.15, 0.0)]
        cursor_pts += pts
        keys = [(0.0, 0.0)] + [(t / total, v) for t, v in pts] + [(1.0, 0.0)]
        dedup = []
        for k, v in keys:
            if dedup and abs(dedup[-1][0] - k) < 1e-6:
                dedup[-1] = (k, v)
            else:
                dedup.append((k, v))
        kt = ";".join(f"{k:.4f}" for k, _ in dedup)
        vals = ";".join(f"{v:.1f}" for _, v in dedup)
        clips.append(
            f'<clipPath id="type{i}"><rect x="{x0}" y="228" height="32" width="0">'
            f'<animate attributeName="width" dur="{total}s" repeatCount="indefinite" keyTimes="{kt}" '
            f'values="{vals}"/></rect></clipPath>'
        )
        groups.append(f'<g clip-path="url(#type{i})">{text(x0, 250, phrase, size, TEXT, MONO)}</g>')
    cursor_pts.append((total, 0.0))
    seen = []
    for t, v in cursor_pts:
        k = t / total
        if seen and abs(seen[-1][0] - k) < 1e-6:
            seen[-1] = (k, v)
        else:
            seen.append((k, v))
    ckt = ";".join(f"{k:.4f}" for k, _ in seen)
    cvals = ";".join(f"{x0 + v + 2:.1f}" for _, v in seen)
    cursor = (
        f'<rect x="{x0}" y="234" width="10" height="20" fill="{BLUE}" class="blink">'
        f'<animate attributeName="x" dur="{total}s" repeatCount="indefinite" keyTimes="{ckt}" values="{cvals}"/></rect>'
    )
    return "".join(clips), "".join(groups) + cursor


def banner():
    W, H = 1200, 360
    clips, typed = typing_track(TYPED)

    code_lines = []
    rows = [("open", None)] + [(k, v) for k, v in CODE] + [("close", None)]
    for i, (k, v) in enumerate(rows):
        y = 130 + i * 25
        delay = 0.7 + i * 0.2
        if k == "open":
            spans = (f'<tspan fill="{PINK}">const</tspan><tspan fill="{TEXT}"> {USER}</tspan>'
                     f'<tspan fill="{MUTED}"> = {{</tspan>')
        elif k == "close":
            spans = f'<tspan fill="{MUTED}">}}</tspan>'
        else:
            spans = (f'<tspan fill="{TEAL}">  {esc(k)}</tspan><tspan fill="{MUTED}">: </tspan>'
                     f'<tspan fill="{AMBER}">{esc(v)}</tspan><tspan fill="{MUTED}">,</tspan>')
        code_lines.append(
            text(744, y, str(i + 1), 12, DIM, MONO, 400, "end")
            + f'<text x="760" y="{y}" font-family="{MONO}" font-size="13.5" xml:space="preserve" opacity="0">'
            f'{spans}<animate attributeName="opacity" from="0" to="1" dur=".3s" begin="{delay:.2f}s" fill="freeze"/></text>'
        )
    last_y = 130 + (len(rows) - 1) * 25

    body = f"""
<defs>
  <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
    <path d="M28 0H0V28" fill="none" stroke="{BLUE}" stroke-opacity=".05"/>
  </pattern>
  <radialGradient id="glowA" cx=".12" cy=".15" r=".6"><stop offset="0" stop-color="{BLUE_DEEP}" stop-opacity=".32"/><stop offset="1" stop-color="{BLUE_DEEP}" stop-opacity="0"/></radialGradient>
  <radialGradient id="glowB" cx=".9" cy=".95" r=".55"><stop offset="0" stop-color="{TEAL}" stop-opacity=".14"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
  <linearGradient id="nameFill" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="{BLUE}"/><stop offset="1" stop-color="{TEAL}"/></linearGradient>
  <clipPath id="reveal"><rect x="0" y="0" width="0" height="{H}"><animate attributeName="width" from="0" to="720" dur="1.2s" begin=".1s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect></clipPath>
  <style>@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}} .blink{{animation:blink 1.1s infinite}}</style>
  {clips}
</defs>
<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#grid)"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#glowA)"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#glowB)"/>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{BORDER}"/>

<circle cx="64" cy="52" r="4.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.2;1" dur="2s" repeatCount="indefinite"/></circle>
{text(78, 57, "~/yMenezes  ·  online  ·  São Paulo, SP", 12.5, MUTED, MONO, 400, "start", 'letter-spacing="1.4"')}

<g clip-path="url(#reveal)">
{text(56, 150, "Rafael Menezes", 82, "url(#nameFill)", SANS, 800, "start", 'letter-spacing="-2"')}
</g>
<rect x="60" y="170" width="0" height="4" rx="2" fill="{BLUE}"><animate attributeName="width" from="0" to="132" dur=".8s" begin=".9s" fill="freeze"/></rect>
<rect x="200" y="170" width="0" height="4" rx="2" fill="{TEAL}"><animate attributeName="width" from="0" to="34" dur=".5s" begin="1.3s" fill="freeze"/></rect>
{text(60, 206, "FRONTEND PLENO · FINTECH   /   ADS · FATEC-SP", 14, BLUE, MONO, 600, "start", 'letter-spacing="2.4"')}

{text(64, 250, "›", 22, GREEN, MONO, 700)}
{typed}
{text(64, 296, "REACT · TYPESCRIPT · GO · IA APLICADA", 12, MUTED, MONO, 400, "start", 'letter-spacing="2.4"')}

<g>
  <rect x="694" y="72" width="452" height="228" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
  <path d="M694 84 a12 12 0 0 1 12 -12 h428 a12 12 0 0 1 12 12 v18 h-452z" fill="{PANEL2}"/>
  <circle cx="714" cy="88" r="5.5" fill="#ff5f57"/><circle cx="732" cy="88" r="5.5" fill="#febc2e"/><circle cx="750" cy="88" r="5.5" fill="#28c840"/>
  {text(920, 92, f"{USER}.ts", 12, MUTED, MONO, 400, "middle")}
  {''.join(code_lines)}
  <rect x="772" y="{last_y - 13}" width="9" height="16" fill="{BLUE}" opacity="0" class="blink"><animate attributeName="opacity" from="0" to="1" dur=".1s" begin="2.3s" fill="freeze"/></rect>
</g>
"""
    save("banner.svg", svg(W, H, body, "Rafael Menezes — Desenvolvedor Frontend Pleno numa fintech e estudante de ADS na Fatec-SP"))


# ------------------------------------------------------------------ botões
def button(slug, label, icon, filled=False):
    size = 12.5
    w = int(len(label) * (size * 0.6 + 1.5) + 62)
    h = 40
    fill = BLUE if filled else PANEL
    stroke = BLUE if filled else BORDER
    fg = BG if filled else TEXT
    icon_svg = {
        "linkedin": f'<rect x="16" y="11" width="18" height="18" rx="4" fill="{BG if filled else BLUE}"/>'
                    + text(25, 25, "in", 12, fill if filled else BG, SANS, 800, "middle"),
        "mail": f'<rect x="15" y="12" width="20" height="15" rx="3" fill="none" stroke="{TEAL}" stroke-width="2"/>'
                f'<path d="M16 14 L25 21 L34 14" fill="none" stroke="{TEAL}" stroke-width="2" stroke-linejoin="round"/>',
        "play": f'<circle cx="25" cy="20" r="10" fill="{BG}"/><path d="M22 15 L30 20 L22 25 Z" fill="{BLUE}"/>',
    }[icon]
    body = (
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="8" fill="{fill}" stroke="{stroke}"/>'
        + icon_svg
        + text(46, 25, label, size, fg, MONO, 700, "start", 'letter-spacing="1.5"')
    )
    save(f"btn-{slug}.svg", svg(w, h, body, label))


# ------------------------------------------------------------------ títulos de seção
SECTIONS = [
    ("about", "01", "whoami", "SOBRE"),
    ("highlights", "02", "cat entregas.log", "DESTAQUES"),
    ("projects", "03", "ls projetos/", "PROJETOS"),
    ("stack", "04", "cat stack.json", "STACK"),
    ("activity", "05", "git log --stat", "ATIVIDADE"),
    ("contact", "06", "./contato.sh", "CONTATO"),
]


def section_title(slug, num, cmd, tag):
    W, H = 880, 50
    prompt = f"{USER}@github:~$ "
    cursor_x = 56 + mono_width(prompt + cmd, 15) + 4
    body = f"""
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>
<rect x="0" y="13" width="4" height="24" rx="2" fill="{BLUE}"/>
{text(22, 31, num, 13, BLUE, MONO, 700)}
<text x="56" y="31" font-family="{MONO}" font-size="15" xml:space="preserve"><tspan fill="{GREEN}">{USER}@github</tspan><tspan fill="{MUTED}">:</tspan><tspan fill="{TEAL}">~</tspan><tspan fill="{MUTED}">$ </tspan><tspan fill="{TEXT}" font-weight="700">{esc(cmd)}</tspan></text>
<rect x="{cursor_x:.1f}" y="17" width="9" height="18" fill="{BLUE}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>
{text(W - 22, 30, tag, 11, MUTED, MONO, 400, "end", 'letter-spacing="2"')}
"""
    save(f"title-{slug}.svg", svg(W, H, body, f"{num} / {tag.capitalize()}"))


# ------------------------------------------------------------------ sobre
ABOUT_TEXT = [
    "Desenvolvedor Frontend Pleno numa fintech. Entrego features de ponta",
    "a ponta: do plano e das decisões ao backend em Go e ao front em React,",
    "com IA no fluxo para ir mais rápido sem perder qualidade.",
]
ABOUT_ROWS = [
    ("AGORA", "Frontend Pleno numa fintech · de júnior a pleno em 4 meses", BLUE),
    ("ESTUDO", "Análise e Desenvolvimento de Sistemas · Fatec-SP", VIOLET),
    ("PRODUÇÃO", "Também cuido da sustentação: Kibana, kubectl e MongoDB", TEAL),
    ("APRENDENDO", "Go no backend: microsserviços, mensageria e testes", GREEN),
    ("IDIOMAS", "Português nativo · Inglês intermediário", ORANGE),
]


def about():
    W, H = 880, 330
    out = [card(W, H)]
    out.append(f"""<defs><clipPath id="clip"><rect width="{W}" height="{H}" rx="12"/></clipPath>
<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset="1" stop-color="{BLUE}" stop-opacity=".07"/></linearGradient></defs>
<g clip-path="url(#clip)"><rect x="0" y="-80" width="{W}" height="80" fill="url(#scan)"><animateTransform attributeName="transform" type="translate" values="0 0;0 {H + 80}" dur="8s" repeatCount="indefinite"/></rect></g>""")
    for i, line in enumerate(ABOUT_TEXT):
        out.append(text(40, 54 + i * 28, line, 18, TEXT))
    out.append(f'<line x1="40" y1="138" x2="{W-40}" y2="138" stroke="{BORDER}"/>'
               f'<rect x="40" y="136" width="0" height="4" rx="2" fill="{BLUE}"><animate attributeName="width" from="0" to="56" dur="1s" begin=".3s" fill="freeze"/></rect>')
    for i, (label, value, color) in enumerate(ABOUT_ROWS):
        y = 176 + i * 31
        out.append(
            f'<g opacity="0">{fade_in(0.4 + i * 0.15, rise=0)}'
            f'<rect x="42" y="{y-10}" width="8" height="8" rx="1.5" fill="{color}" transform="rotate(45 46 {y-6})"/>'
            + text(64, y - 1, label, 12, color, MONO, 700, "start", 'letter-spacing="2"')
            + text(196, y, value, 16, TEXT)
            + "</g>"
        )
    save("about.svg", svg(W, H, "\n".join(out), "Sobre: " + " ".join(ABOUT_TEXT)))


# ------------------------------------------------------------------ destaques
FEATURE = {
    "kicker": "OPEN FINANCE · REGULADO PELO BANCO CENTRAL",
    "title": "Responsável por todo o frontend",
    "desc": "Seleção de instituição, conexão e revogação de contas, saldos consolidados e extrato "
            "com as transações do Open Finance, hoje em produção para todos os usuários da plataforma.",
    "stack": ["React", "Redux Toolkit", "SWR", "styled-components"],
    "status": "EM PRODUÇÃO",
}
METRICS = [
    ("10", "DIAS", "Notas fiscais", "nov/2026 · em produção",
     "Plano com 31 decisões, backend em Go em 5 microsserviços e front em React.", GO),
    ("900+", "COMMITS", "Plataforma e site", "jun/2025 → dez/2026",
     "App web em React e site institucional em Astro, que criei da arquitetura ao deploy.", BLUE),
    ("14", "MÓDULOS", "Manual automático", "Playwright + IA",
     "Script que navega no produto com dados fictícios, tira os prints e gera o manual do cliente.", VIOLET),
]


def highlights():
    W = 880
    FH, MH, GAP = 186, 214, 18
    H = FH + GAP + MH
    out = []
    # card largo do Open Finance
    f = FEATURE
    out.append(f'<g opacity="0">{fade_in(0.1)}<svg width="{W}" height="{FH}">{card(W, FH, accent=BLUE, glow=BLUE)}')
    out.append(text(28, 38, f["kicker"], 11, BLUE, MONO, 700, "start", 'letter-spacing="2.4"'))
    out.append(status_pill(W - 26, 22, f["status"], GREEN))
    out.append(text(28, 74, f["title"], 26, TEXT, SANS, 800))
    for j, line in enumerate(wrap(f["desc"], 100)[:2]):
        out.append(text(28, 102 + j * 21, line, 14.5, SOFT))
    out.append(pills(28, FH - 44, f["stack"], BLUE))
    out.append("</svg></g>")
    # três cards de número
    cw = (W - 2 * GAP) / 3
    for i, (big, unit, title, sub, desc, color) in enumerate(METRICS):
        x = i * (cw + GAP)
        y0 = FH + GAP
        small_big = len(big) > 2
        out.append(f"""<g opacity="0">{fade_in(0.35 + i * 0.18)}
<svg x="{x:.1f}" y="{y0}" width="{cw:.1f}" height="{MH}">{card(int(cw), MH, accent=color)}
<circle cx="54" cy="64" r="31" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".6" stroke-width="2"/>
<circle cx="54" cy="64" r="37" fill="none" stroke="{color}" stroke-opacity=".28" stroke-dasharray="3 5"><animateTransform attributeName="transform" type="rotate" from="0 54 64" to="360 54 64" dur="16s" repeatCount="indefinite"/></circle>
{text(54, 72 if not small_big else 70, big, 24 if not small_big else 18, color, SANS, 800, "middle")}
{text(104, 56, unit, 11, color, MONO, 700, "start", 'letter-spacing="2.4"')}
{text(104, 80, title, 17, TEXT, SANS, 700)}
{text(24, 128, sub, 12.5, MUTED, MONO)}
{''.join(text(24, 156 + j * 19, ln, 13.5, TEXT) for j, ln in enumerate(wrap(desc, 34)[:3]))}
</svg></g>""")
    title = ("Destaques: responsável por todo o frontend do Open Finance, em produção; notas fiscais de ponta a ponta "
             "em 10 dias; mais de 900 commits; manual do cliente com 14 módulos gerado com Playwright e IA")
    save("highlights.svg", svg(W, H, "\n".join(out), title))


# ------------------------------------------------------------------ projetos
PROJECTS = [
    # slug, kicker, nome, descrição, stack, cor, status, selo, pequeno
    ("jogo", "FATEC-SP · MULTIPLAYER · PWA", "Jogo do Velho",
     "Jogo da velha 4×4 em tempo real. Liderei o front numa equipe de cerca de 8 pessoas: "
     "176 de ~240 commits, WebSocket com servidor autoritativo e um robô para testar sem o back.",
     ["React 19", "TypeScript", "WebSocket", "Zustand"], BLUE, "NO AR", "LÍDER DE FRONT", False),
    ("finance", "WEB · FINANÇAS PESSOAIS · PWA", "Finance Control",
     "Cartões, parcelas distribuídas por fatura, recorrências, contas a pagar e receber, "
     "dívidas por pessoa e dashboard.",
     ["Next.js 14", "Supabase", "Zod", "Recharts"], TEAL, "PÚBLICO", None, False),
    ("condodrop", "FULL STACK · CONDOMÍNIO", "CondoDrop",
     "Controle de encomendas para condomínio, com QR code, geração de PDF, envio de e-mail e PWA.",
     ["Next.js", "Prisma", "PostgreSQL", "Jest"], VIOLET, "PÚBLICO", None, False),
    ("preciomax", "MOBILE · OFFLINE", "PrecioMax",
     "Coleta de preços em mercado, offline por padrão, com leitura de código de barras pela câmera.",
     ["React Native", "Expo", "SQLite", "Zustand"], ORANGE, "PÚBLICO", None, False),
    ("informationfields", "SITE INSTITUCIONAL", "informationfields.org",
     "Correção de código e responsividade, com deploy automático no Cloudflare Pages.",
     ["HTML", "Cloudflare"], PINK, "NO AR", None, True),
    ("intuicao", "SITE INSTITUCIONAL", "intuicao.org",
     "Mesmo escopo: código, responsividade, UI e infra com custo zero.",
     ["HTML", "Cloudflare"], PINK, "NO AR", None, True),
]


def project(slug, kicker, name, desc, stack, color, status, badge, small):
    W = 430
    H = 190 if small else 236
    status_color = GREEN if status == "NO AR" else BLUE
    name_size = 22 if len(name) > 16 else 25
    out = [f"""<defs><linearGradient id="sweep" x1="0" x2="1"><stop offset="0" stop-color="{color}" stop-opacity="0"/><stop offset=".5" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>
<clipPath id="clip"><rect width="{W}" height="{H}" rx="12"/></clipPath></defs>""",
           card(W, H, glow=color),
           f'<g clip-path="url(#clip)"><rect x="-150" y="0" width="150" height="3" fill="url(#sweep)">'
           f'<animate attributeName="x" values="-150;{W};{W}" keyTimes="0;.6;1" dur="4.5s" repeatCount="indefinite"/></rect></g>',
           text(24, 38, kicker, 11, color, MONO, 700, "start", 'letter-spacing="2.2"'),
           status_pill(W - 22, 22, status, status_color),
           text(24, 72, name, name_size, TEXT, SANS, 800)]
    if badge:
        bx = 24 + len(name) * name_size * 0.56 + 14
        bw = mono_width(badge, 10.5) + 22
        out.append(f'<g transform="translate({bx:.0f} 53)"><rect width="{bw:.0f}" height="24" rx="12" fill="{AMBER}" '
                   f'fill-opacity=".10" stroke="{AMBER}" stroke-opacity=".6"/>'
                   + text(f"{bw/2:.1f}", 16, badge, 10.5, AMBER, MONO, 700, "middle", 'letter-spacing=".8"') + "</g>")
    max_lines = 2 if small else 4
    for i, line in enumerate(wrap(desc, 50)[:max_lines]):
        out.append(text(24, 102 + i * 22, line, 14.5, SOFT))
    out.append(pills(24, H - 44, stack, color))
    save(f"project-{slug}.svg", svg(W, H, "\n".join(out), f"{name}: {desc}"))


# ------------------------------------------------------------------ rodapé
def footer():
    W, H = 1200, 110
    body = f"""
<defs><linearGradient id="line" x1="0" x2="1"><stop offset="0" stop-color="{BLUE_DEEP}" stop-opacity="0"/><stop offset=".3" stop-color="{BLUE}"/><stop offset=".7" stop-color="{TEAL}"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></linearGradient>
<radialGradient id="spot" r=".5"><stop offset="0" stop-color="#ffffff" stop-opacity=".9"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient></defs>
<text x="600" y="40" text-anchor="middle" font-family="{MONO}" font-size="14" xml:space="preserve"><tspan fill="{GREEN}">{USER}@github</tspan><tspan fill="{MUTED}">:~$ </tspan><tspan fill="{TEXT}">git push origin main</tspan></text>
<text x="600" y="66" text-anchor="middle" font-family="{MONO}" font-size="13" xml:space="preserve"><tspan fill="{GREEN}">✓</tspan><tspan fill="{MUTED}">  deploy concluído · </tspan><tspan fill="{TEXT}">valeu pela visita</tspan></text>
<rect x="100" y="92" width="1000" height="2" rx="1" fill="url(#line)"/>
<ellipse cx="100" cy="93" rx="60" ry="3" fill="url(#spot)"><animate attributeName="cx" values="100;1100;100" dur="7s" repeatCount="indefinite"/></ellipse>
"""
    save("footer.svg", svg(W, H, body, "Valeu pela visita"))


if __name__ == "__main__":
    banner()
    button("linkedin", "LINKEDIN", "linkedin")
    button("email", "E-MAIL", "mail")
    button("jogo", "JOGAR O JOGO DO VELHO", "play", filled=True)
    for s in SECTIONS:
        section_title(*s)
    about()
    highlights()
    for p in PROJECTS:
        project(*p)
    footer()
    print("ok")
