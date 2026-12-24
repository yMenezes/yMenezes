"""Paleta e funções de desenho compartilhadas pelos geradores de SVG do perfil."""
from html import escape

# Fundo e superfícies
BG = "#0b0f17"
PANEL = "#111723"
PANEL2 = "#172033"
BORDER = "#243047"
GRID = "#1a2233"

# Texto
TEXT = "#e6ebf5"
SOFT = "#b6bfd0"
MUTED = "#7c879c"
DIM = "#3d4860"

# Destaques
BLUE = "#60a5fa"
BLUE_DEEP = "#2563eb"
TEAL = "#2dd4bf"
GO = "#00add8"
GREEN = "#4ade80"
AMBER = "#fbbf24"
PINK = "#f472b6"
ORANGE = "#fb923c"
VIOLET = "#a78bfa"

SANS = "Inter,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Fira Code',Consolas,'SF Mono',Menlo,monospace"

USER = "rafael"


def esc(s) -> str:
    return escape(str(s), quote=True)


def svg(w, h, body, title=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{esc(title)}">\n<title>{esc(title)}</title>\n{body}\n</svg>\n'
    )


def text(x, y, s, size=16, fill=TEXT, font=SANS, weight=400, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'
    )


def mono_width(s, size):
    """Largura aproximada de um texto em fonte monoespaçada."""
    return len(s) * size * 0.6


def fade_in(delay, dur=0.45, rise=10):
    """Animação de entrada: aparece e sobe alguns pixels."""
    return (
        f'<animate attributeName="opacity" from="0" to="1" dur="{dur}s" begin="{delay:.2f}s" fill="freeze"/>'
        f'<animateTransform attributeName="transform" type="translate" from="0 {rise}" to="0 0" '
        f'dur="{dur}s" begin="{delay:.2f}s" fill="freeze"/>'
    )


def pill(x, y, label, color, size=11, h=24):
    """Etiqueta arredondada. Devolve (svg, largura)."""
    w = mono_width(label, size) + 22
    body = (
        f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{color}" fill-opacity=".10" '
        f'stroke="{color}" stroke-opacity=".45"/>'
        + text(f"{x + w/2:.1f}", y + h / 2 + size * 0.36, label, size, color, MONO, 600, "middle")
    )
    return body, w


def pills(x, y, labels, color, gap=7, size=11):
    out = []
    for label in labels:
        b, w = pill(x, y, label, color, size)
        out.append(b)
        x += w + gap
    return "".join(out)


def status_pill(right_x, y, label, color):
    """Selo de status com ponto pulsando, alinhado pela direita."""
    w = mono_width(label, 10.5) + 30
    x = right_x - w
    return (
        f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="22" rx="11" fill="{color}" fill-opacity=".12" '
        f'stroke="{color}" stroke-opacity=".5"/>'
        f'<circle cx="{x+12:.1f}" cy="{y+11}" r="3.5" fill="{color}">'
        f'<animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        + text(f"{x + 20:.1f}", y + 15, label, 10.5, color, MONO, 700, "start", 'letter-spacing=".6"')
    )


def card(w, h, accent=None, glow=None, rx=12):
    """Fundo de card com borda e brilho opcional no canto superior direito."""
    out = []
    if glow:
        out.append(
            f'<defs><radialGradient id="gl" cx="1" cy="0" r=".95"><stop offset="0" stop-color="{glow}" '
            f'stop-opacity=".15"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient></defs>'
        )
    out.append(f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx}" fill="{PANEL}" stroke="{BORDER}"/>')
    if glow:
        out.append(f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#gl)"/>')
    if accent:
        out.append(f'<rect x="{rx}" y="0" width="{w - 2*rx}" height="3" rx="1.5" fill="{accent}"/>')
    return "".join(out)


def wrap(s, n):
    words, lines, cur = s.split(), [], ""
    for word in words:
        if cur and len(cur) + 1 + len(word) > n:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines
