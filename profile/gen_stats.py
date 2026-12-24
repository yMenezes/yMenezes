"""Gera os cards de atividade com dados reais do GitHub (calendário de contribuições).

Rodado todo dia pelo GitHub Action (.github/workflows/stats.yml).
Variáveis de ambiente:
  GH_TOKEN  token com permissão de leitura do perfil (read:user)
  GH_USER   login do GitHub (padrão: yMenezes)

Só números entram nos cards: nenhum nome de repositório, organização ou código.
Se "Private contributions" estiver ligado no seu perfil, o trabalho em repositórios
privados aparece apenas como contagem por dia.

Opções locais:
  --exemplo   gera com dados inventados, marcados como EXEMPLO (só para testar o visual)
  --vazio     gera cards de espera, para antes da primeira execução do Action
"""
import json
import os
import random
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from theme import (BG, BLUE, BLUE_DEEP, BORDER, GREEN, MONO, MUTED, PANEL, PANEL2, SANS, SOFT, TEAL,
                   TEXT, VIOLET, AMBER, card, esc, svg, text)

OUT = Path(__file__).parent
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
LEVELS = [PANEL2, "#123a5e", "#1d5fa0", BLUE, "#a5d8ff"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
  }
}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if data.get("errors"):
        raise SystemExit(f"Erro da API do GitHub: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(d["date"], d["contributionCount"], d["weekday"]) for d in w["contributionDays"]]
             for w in cal["weeks"]]
    return cal["totalContributions"], weeks


def fake_weeks():
    rnd = random.Random(7)
    end = date.today()
    start = end - timedelta(days=364)
    start -= timedelta(days=(start.weekday() + 1) % 7)  # começa no domingo
    weeks, cur, d = [], [], start
    while d <= end:
        wd = (d.weekday() + 1) % 7
        busy = wd not in (0, 6)
        n = 0
        if rnd.random() < (0.8 if busy else 0.25):
            n = max(0, int(rnd.gauss(6 if busy else 2, 4)))
        cur.append((d.isoformat(), n, wd))
        if wd == 6:
            weeks.append(cur)
            cur = []
        d += timedelta(days=1)
    if cur:
        weeks.append(cur)
    return sum(n for w in weeks for _, n, _ in w), weeks


def summary(weeks):
    days = [n for w in weeks for _, n, _ in w]
    active = sum(1 for n in days if n > 0)
    best = cur = 0
    for n in days:
        cur = cur + 1 if n > 0 else 0
        best = max(best, cur)
    avg = (sum(days) / active) if active else 0
    return active, best, avg


def thresholds(weeks):
    vals = sorted(n for w in weeks for _, n, _ in w if n > 0)
    if not vals:
        return [1, 2, 3, 4]
    q = lambda p: vals[min(len(vals) - 1, int(p * len(vals)))]
    return [1, max(2, q(0.25)), max(3, q(0.5)), max(4, q(0.8))]


def level(n, th):
    if n <= 0:
        return 0
    return sum(1 for t in th if n >= t)


def fmt(n):
    return f"{n:,}".replace(",", ".")


def badge_exemplo(w):
    return (f'<g transform="translate({w/2-59:.0f} 24)"><rect width="118" height="22" rx="11" fill="{AMBER}" '
            f'fill-opacity=".15" stroke="{AMBER}"/>' + text(59, 15, "DADOS DE EXEMPLO", 10, AMBER, MONO, 700, "middle")
            + "</g>")


# ------------------------------------------------------------------ números
def stats_card(total, weeks, exemplo=False):
    W, H = 880, 150
    active, best, avg = summary(weeks)
    tiles = [
        (fmt(total), "contribuições no último ano", BLUE),
        (fmt(active), "dias com contribuição", TEAL),
        (f"{best} dias", "maior sequência", GREEN),
        (f"{avg:.1f}".replace(".", ","), "média por dia ativo", VIOLET),
    ]
    out = [card(W, H)]
    out.append(text(28, 38, "RESUMO DO ÚLTIMO ANO", 11, BLUE, MONO, 700, "start", 'letter-spacing="2.4"'))
    out.append(text(W - 28, 38, f"atualizado em {date.today().strftime('%d/%m/%Y')}", 11, MUTED, MONO, 400, "end"))
    tw = (W - 56) / 4
    for i, (big, label, color) in enumerate(tiles):
        x = 28 + i * tw
        out.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".4s" begin="{0.2 + i*0.15:.2f}s" fill="freeze"/>'
                   f'<rect x="{x:.1f}" y="62" width="26" height="3" rx="1.5" fill="{color}"/>'
                   + text(f"{x:.1f}", 102, big, 30, TEXT, SANS, 800)
                   + text(f"{x:.1f}", 124, label, 12, MUTED, MONO) + "</g>")
    if exemplo:
        out.append(badge_exemplo(W))
    save("stats.svg", svg(W, H, "\n".join(out), f"{total} contribuições no último ano, {active} dias ativos, maior sequência de {best} dias"))


# ------------------------------------------------------------------ calendário 2D
def snake_route(weeks, th):
    """Ordem de comer: primeiro o nível mais forte, depois os mais fracos.
    Dentro de cada nível, vai sempre para o dia mais próximo (caminho curto).
    Devolve a lista de pontos do trajeto (em células) e o passo em que cada dia é comido."""
    targets = {}
    for wi, week in enumerate(weeks):
        for _, n, wd in week:
            lv = level(n, th)
            if lv:
                targets.setdefault(lv, []).append((wi, wd))
    cur = (-3, 3)
    pts, eaten, steps = [cur], {}, 0
    for lv in sorted(targets, reverse=True):
        left = targets[lv][:]
        while left:
            nxt = min(left, key=lambda c: (abs(c[0] - cur[0]) + abs(c[1] - cur[1]), c[0], c[1]))
            left.remove(nxt)
            corner = (nxt[0], cur[1])          # anda na horizontal, depois na vertical
            for q in (corner, nxt):
                if q != pts[-1]:
                    steps += abs(q[0] - pts[-1][0]) + abs(q[1] - pts[-1][1])
                    pts.append(q)
            eaten[nxt] = steps
            cur = nxt
    out_pt = (len(weeks) + 3, cur[1])          # sai pela direita
    steps += abs(out_pt[0] - cur[0])
    pts.append(out_pt)
    return pts, eaten, steps


def heatmap(total, weeks, exemplo=False):
    W, H = 880, 210
    cell, gap = 11, 3
    step = cell + gap
    ox, oy = 62, 70
    th = thresholds(weeks)
    nW = len(weeks)

    # trajeto e tempos da cobrinha
    pts, eaten, n_steps = snake_route(weeks, th)
    seg = 5                                    # cabeça + corpo
    move = min(110.0, n_steps / 11)            # segundos andando (~11 células por segundo)
    dt = move / max(n_steps, 1)                # segundos por célula
    tail = (seg - 1) * dt
    regrow_start = move + tail + 0.6
    dur = regrow_start + nW * 0.025 + 1.8      # pausa: o calendário volta da esquerda para a direita
    ft = lambda t: f"{min(max(t / dur, 0), 1):.5f}"

    out = [card(W, H)]
    out.append(text(28, 38, "CONTRIBUIÇÕES NO ÚLTIMO ANO", 11, BLUE, MONO, 700, "start", 'letter-spacing="2.4"'))
    out.append(f'<text x="{W-28}" y="38" text-anchor="end" font-family="{MONO}" font-size="12">'
               f'<tspan fill="{TEXT}" font-weight="700">{fmt(total)}</tspan><tspan fill="{MUTED}"> contribuições</tspan></text>')
    for wd, lab in ((1, "seg"), (3, "qua"), (5, "sex")):
        out.append(text(ox - 10, oy + wd * step + 9, lab, 10, MUTED, MONO, 400, "end"))
    last_month = None
    for wi, week in enumerate(weeks):
        x = ox + wi * step
        m = int(week[0][0][5:7])
        if m != last_month and week[0][0][8:10] <= "07":
            out.append(text(x, oy - 10, MESES[m - 1], 10, MUTED, MONO))
            last_month = m
        elif last_month is None:
            last_month = m
        for d, n, wd in week:
            lv = level(n, th)
            color = LEVELS[lv]
            anim = ""
            if (wi, wd) in eaten:
                te = eaten[(wi, wd)] * dt
                tr = regrow_start + wi * 0.025
                anim = (f'<animate attributeName="fill" dur="{dur:.2f}s" repeatCount="indefinite" calcMode="discrete" '
                        f'keyTimes="0;{ft(te)};{ft(tr)}" values="{color};{LEVELS[0]};{color}"/>')
            out.append(f'<rect x="{x}" y="{oy + wd*step}" width="{cell}" height="{cell}" rx="2.5" fill="{color}">'
                       f'<title>{esc(d)}: {n}</title>{anim}</rect>')

    if eaten:
        cx = lambda c: ox + c[0] * step + cell / 2
        cy = lambda c: oy + c[1] * step + cell / 2
        d_attr = "M" + " L".join(f"{cx(c):.1f} {cy(c):.1f}" for c in pts)
        out.append(f'<defs><path id="rota" d="{d_attr}"/>'
                   f'<clipPath id="grade"><rect x="{ox-2}" y="{oy-2}" width="{nW*step+2}" height="{7*step+2}"/></clipPath></defs>')
        body = []
        colors = [GREEN, TEAL, TEAL, "#1fa99a", "#178a7f"]
        for i in reversed(range(seg)):          # do rabo para a cabeça, para a cabeça ficar por cima
            lag = i * dt
            size = cell - (0 if i == 0 else min(i, 3) * 0.8)
            half = size / 2
            shape = f'<rect x="{-half:.2f}" y="{-half:.2f}" width="{size:.2f}" height="{size:.2f}" rx="3" fill="{colors[i]}"/>'
            if i == 0:   # olhos na frente da cabeça
                shape += (f'<circle cx="2.4" cy="-2.3" r="1.3" fill="{BG}"/><circle cx="2.4" cy="2.3" r="1.3" fill="{BG}"/>')
            body.append(
                f'<g>{shape}<animateMotion dur="{dur:.2f}s" repeatCount="indefinite" rotate="auto" calcMode="linear" '
                f'keyPoints="0;0;1;1" keyTimes="0;{ft(lag)};{ft(lag + move)};1"><mpath href="#rota"/></animateMotion></g>'
            )
        out.append(f'<g clip-path="url(#grade)">{"".join(body)}</g>')

    lx = W - 28 - 5 * step - 34
    out.append(text(lx - 8, H - 22, "menos", 10, MUTED, MONO, 400, "end"))
    for i, c in enumerate(LEVELS):
        out.append(f'<rect x="{lx + i*step}" y="{H-32}" width="{cell}" height="{cell}" rx="2.5" fill="{c}"/>')
    out.append(text(lx + 5 * step + 4, H - 22, "mais", 10, MUTED, MONO))
    if exemplo:
        out.append(badge_exemplo(W))
    save("heatmap.svg", svg(W, H, "\n".join(out),
                            f"Calendário de contribuições: {total} no último ano, com uma cobrinha que come os dias "
                            f"do mais forte para o mais fraco"))


# ------------------------------------------------------------------ calendário 3D
def shade(hex_color, f):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * f))) for c in (r, g, b))


def heatmap_3d(total, weeks, exemplo=False):
    W, H = 880, 350
    sx, sy = 13.2, 2.4     # deslocamento por semana
    dx, dy = 9.0, 5.4      # deslocamento por dia da semana
    ox, oy = 112, 150
    max_h = 60
    th = thresholds(weeks)
    peak = max([n for w in weeks for _, n, _ in w] + [1])

    def p(w, d, z=0.0):
        return (ox + w * sx - d * dx, oy + w * sy + d * dy - z)

    out = [card(W, H)]
    out.append(text(28, 38, "CONTRIBUIÇÕES EM 3D", 11, BLUE, MONO, 700, "start", 'letter-spacing="2.4"'))
    out.append(text(W - 28, 38, "altura = contribuições do dia", 11, MUTED, MONO, 400, "end"))

    # base
    nW = len(weeks)
    base = [p(0, 0), p(nW, 0), p(nW, 7), p(0, 7)]
    out.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in base)
               + f'" fill="{BG}" stroke="{BORDER}"/>')

    cells = []
    for wi, week in enumerate(weeks):
        for d, n, wd in week:
            cells.append((wi + wd, wi, wd, n, d))
    cells.sort()
    g = 0.14  # espaço entre colunas
    for _, wi, wd, n, d in cells:
        lv = level(n, th)
        z = 0 if n == 0 else 3 + (n / peak) ** 0.75 * max_h
        top = LEVELS[lv] if lv else "#1a2333"
        a, b, c, e = (wi + g, wd + g), (wi + 1 - g, wd + g), (wi + 1 - g, wd + 1 - g), (wi + g, wd + 1 - g)
        P = lambda q, zz: p(q[0], q[1], zz)
        poly = lambda pts: " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        if z > 0:
            out.append(f'<polygon points="{poly([P(e,0), P(c,0), P(c,z), P(e,z)])}" fill="{shade(top, .55)}"/>')
            out.append(f'<polygon points="{poly([P(b,0), P(c,0), P(c,z), P(b,z)])}" fill="{shade(top, .75)}"/>')
        out.append(f'<polygon points="{poly([P(a,z), P(b,z), P(c,z), P(e,z)])}" fill="{top}"><title>{esc(d)}: {n}</title></polygon>')

    # meses ao longo da borda da frente
    last = None
    for wi, week in enumerate(weeks):
        m = int(week[0][0][5:7])
        if m != last and week[0][0][8:10] <= "07":
            x, y = p(wi + 0.5, 7.9)
            out.append(text(f"{x:.1f}", f"{y + 10:.1f}", MESES[m - 1], 10, MUTED, MONO, 400, "middle"))
        last = m
    if exemplo:
        out.append(badge_exemplo(W))
    save("heatmap-3d.svg", svg(W, H, "\n".join(out), f"Contribuições do último ano em 3D: {total} no total"))


# ------------------------------------------------------------------ espera
def placeholders():
    for name, h, label in (("stats.svg", 150, "RESUMO DO ÚLTIMO ANO"),
                           ("heatmap.svg", 210, "CONTRIBUIÇÕES NO ÚLTIMO ANO"),
                           ("heatmap-3d.svg", 350, "CONTRIBUIÇÕES EM 3D")):
        body = (card(880, h) + text(28, 38, label, 11, BLUE, MONO, 700, "start", 'letter-spacing="2.4"')
                + text(440, h / 2 + 10, "gerando com dados do GitHub na primeira execução do Action…", 13, MUTED, MONO, 400, "middle"))
        save(name, svg(880, h, body, label.capitalize()))


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")


if __name__ == "__main__":
    if "--vazio" in sys.argv:
        placeholders()
    else:
        exemplo = "--exemplo" in sys.argv
        if exemplo:
            total, weeks = fake_weeks()
        else:
            token = os.environ.get("GH_TOKEN")
            if not token:
                raise SystemExit("Defina GH_TOKEN (ou rode com --exemplo para testar o visual).")
            total, weeks = fetch(os.environ.get("GH_USER", "yMenezes"), token)
        stats_card(total, weeks, exemplo)
        heatmap(total, weeks, exemplo)
        heatmap_3d(total, weeks, exemplo)
    print("ok")
