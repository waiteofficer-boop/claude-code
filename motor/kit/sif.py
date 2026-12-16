"""Camadas Synfig (.sif) a partir de pontos em px de tela (1080x1920, y pra baixo). 60 px por unidade, origem no centro.
region(pts, cor) | outline(pts, cor, largura_px, loop=False) | group(camadas, ...) | canvas(camadas). Cor: '#rrggbb' ou (r, g, b, a) 0..1."""
import math
PPU = 60.0
W, H = 1080, 1920
BLEND_ONTO = 13
LSX = [1.0]        # lado da luz no desenho (+1: luz da esquerda, a sombra própria cai à direita)


def _vec(x, y):
    return '<vector><x>%.4f</x><y>%.4f</y></vector>' % (x, y)


def _col(c):
    if isinstance(c, str):
        c = c.lstrip('#'); r, g, b = (int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4)); a = 1.0
    else:
        r, g, b = c[:3]; a = c[3] if len(c) > 3 else 1.0
        if max(r, g, b) > 1.0: r, g, b = r / 255.0, g / 255.0, b / 255.0
    lin = lambda v: max(0.0, v) ** 2.2
    return '<color><r>%.6f</r><g>%.6f</g><b>%.6f</b><a>%.6f</a></color>' % (lin(r), lin(g), lin(b), a)


def _common(amount=1.0, blend=0):
    return ('<param name="z_depth"><real value="0"/></param><param name="amount"><real value="%.4f"/></param>'
            '<param name="blend_method"><integer value="%d"/></param>' % (amount, blend))


def _bline(pts, loop, widths=None):
    e = []
    for i, (x, y) in enumerate(pts):
        wv = widths[i] if widths is not None and i < len(widths) else 1.0
        e.append('<entry><composite type="bline_point"><point><vector><x>%.4f</x><y>%.4f</y></vector></point>'
                 '<width><real value="%.4f"/></width><origin><real value="0.5"/></origin><split><bool value="false"/></split>'
                 '<t1>%s</t1><t2>%s</t2><split_radius><bool value="true"/></split_radius><split_angle><bool value="false"/></split_angle>'
                 '</composite></entry>' % ((x - W / 2) / PPU, (H / 2 - y) / PPU, wv, _vec(0, 0), _vec(0, 0)))
    return '<bline type="bline_point" loop="%s">%s</bline>' % ('true' if loop else 'false', '\n'.join(e))


def _clean(pts, widths=None):
    out, ws = [], []
    for i, p in enumerate(pts):
        x, y = float(p[0]), float(p[1])
        if not (math.isfinite(x) and math.isfinite(y)): continue
        if out and abs(out[-1][0] - x) < 1e-3 and abs(out[-1][1] - y) < 1e-3: continue
        out.append((x, y)); ws.append(widths[i] if widths is not None and i < len(widths) else 1.0)
    return (out, ws) if widths is not None else out


def region(pts, color, blend=0, invert=False, amount=1.0, feather=0.0, desc='forma', **k):
    pts = _clean(pts)
    if len(pts) < 3: return ''
    return ('<layer type="region" active="true" exclude_from_rendering="false" version="0.1" desc="%s">' % desc + _common(amount, blend)
            + '<param name="color">%s</param><param name="origin">%s</param><param name="invert"><bool value="%s"/></param>'
            '<param name="antialias"><bool value="true"/></param><param name="feather"><real value="%.4f"/></param>'
            '<param name="blurtype"><integer value="1"/></param><param name="winding_style"><integer value="0"/></param>'
            '<param name="bline">%s</param></layer>' % (_col(color), _vec(0, 0), 'true' if invert else 'false', feather / PPU, _bline(pts, True)))


def outline(pts, color, width, loop=False, widths=None, blend=0, amount=1.0, desc='linha', **k):
    if widths is not None:
        pts, widths = _clean(pts, widths)
    else:
        pts = _clean(pts)
    if len(pts) < 2: return ''
    return ('<layer type="outline" active="true" exclude_from_rendering="false" version="0.2" desc="%s">' % desc + _common(amount, blend)
            + '<param name="color">%s</param><param name="origin">%s</param><param name="invert"><bool value="false"/></param>'
            '<param name="antialias"><bool value="true"/></param><param name="feather"><real value="0"/></param>'
            '<param name="blurtype"><integer value="1"/></param><param name="winding_style"><integer value="0"/></param>'
            '<param name="bline">%s</param><param name="width"><real value="%.5f"/></param><param name="expand"><real value="0"/></param>'
            '<param name="sharp_cusps"><bool value="false"/></param><param name="round_tip[0]"><bool value="true"/></param>'
            '<param name="round_tip[1]"><bool value="true"/></param><param name="homogeneous_width"><bool value="true"/></param></layer>'
            % (_col(color), _vec(0, 0), _bline(pts, loop, widths), max(0.0, float(width)) / PPU))


def group(layers, desc='group', amount=1.0, blend=0, dx_px=0.0, scale=1.0, dy_px=0.0, angle=0.0):
    if isinstance(layers, str): layers = [layers]
    return ('<layer type="group" active="true" exclude_from_rendering="false" version="0.3" desc="%s">' % desc
            + _common(amount, blend)
            + '<param name="origin">%s</param>' % _vec(0, 0)
            + '<param name="transformation"><composite type="transformation">'
              '<offset>%s</offset><angle><angle value="%.4f"/></angle>'
              '<skew_angle><angle value="0"/></skew_angle><scale>%s</scale></composite></param>' % (_vec(dx_px / PPU, -dy_px / PPU), angle, _vec(scale, scale))
            + '<param name="canvas"><canvas>%s</canvas></param>' % '\n'.join(layers)
            + '<param name="time_offset"><time value="0s"/></param>'
            + '<param name="children_lock"><bool value="false"/></param>'
            + '<param name="outline_grow"><real value="0"/></param>'
            + '<param name="z_range"><bool value="false"/></param>'
            + '</layer>')


def canvas(layers, desc='desenho'):
    if isinstance(layers, str): layers = [layers]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<canvas version="1.2" width="%d" height="%d" xres="2834.645669" yres="2834.645669" '
            'gamma-r="2.2" gamma-g="2.2" gamma-b="2.2" view-box="%.4f %.4f %.4f %.4f" antialias="1" fps="24" begin-time="0f" end-time="0f" '
            'bgcolor="0 0 0 0"><name>%s</name>%s</canvas>' % (W, H, -W / 2 / PPU, H / 2 / PPU, W / 2 / PPU, -H / 2 / PPU, desc, '\n'.join(layers)))
