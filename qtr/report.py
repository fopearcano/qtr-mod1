"""Self-contained HTML report in the QTR codex aesthetic.

Renders a Monte-Carlo ensemble and one example history into a single dark,
monospaced HTML page -- no external assets, styled after the NERV // Pelagian
Assembly navigation codex (github.com/fopearcano/qtr).  Charts are hand-built
inline SVG so the file opens anywhere with no dependencies.
"""

from __future__ import annotations

import html
import math

from . import constants, epistemic, lore
from .montecarlo import Ensemble
from .simulate import Trajectory

# codex palette
_BG = "#080b12"
_PANEL = "#0e1420"
_INK = "#c9d6e5"
_DIM = "#6b7c93"
_CYAN = "#39d6c8"
_AMBER = "#e0a33e"
_MAGENTA = "#d16ba5"
_GREEN = "#7bc86c"
_RED = "#e5687a"
_GRID = "#1c2634"

_SERIES_COLORS = (_CYAN, _AMBER, _MAGENTA, _GREEN, _RED, "#8fb8ff")


def _esc(s) -> str:
    return html.escape(str(s))


# --------------------------------------------------------------------------
# Inline SVG line chart
# --------------------------------------------------------------------------
def _line_chart(times, series, *, y_max=1.0, y_label="probability",
                width=720, height=260) -> str:
    """Build an inline SVG line chart.

    ``series`` is a list of ``(label, [y...], color)``.  ``times`` is the shared
    x grid.  Values are plotted against ``[0, y_max]``.
    """
    pad_l, pad_r, pad_t, pad_b = 52, 150, 16, 34
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b
    if not times or len(times) < 2:
        return "<p class='dim'>(insufficient data)</p>"
    t0, t1 = times[0], times[-1]
    span = (t1 - t0) or 1.0

    def px(t):
        return pad_l + (t - t0) / span * plot_w

    def py(v):
        return pad_t + (1.0 - min(max(v / y_max, 0.0), 1.0)) * plot_h

    parts = [f"<svg viewBox='0 0 {width} {height}' width='100%' "
             f"preserveAspectRatio='xMidYMid meet' role='img'>"]
    # y gridlines
    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        y = pad_t + (1.0 - frac) * plot_h
        parts.append(f"<line x1='{pad_l}' y1='{y:.1f}' x2='{pad_l + plot_w}' "
                     f"y2='{y:.1f}' stroke='{_GRID}' stroke-width='1'/>")
        parts.append(f"<text x='{pad_l - 8}' y='{y + 3:.1f}' fill='{_DIM}' "
                     f"font-size='10' text-anchor='end'>{frac * y_max:g}</text>")
    # x ticks
    for i, t in enumerate(times):
        if i % max(1, len(times) // 6) == 0 or i == len(times) - 1:
            x = px(t)
            parts.append(f"<text x='{x:.1f}' y='{height - 10}' fill='{_DIM}' "
                         f"font-size='10' text-anchor='middle'>{int(t)}</text>")
    parts.append(f"<text x='{pad_l + plot_w / 2:.0f}' y='{height - 1}' "
                 f"fill='{_DIM}' font-size='10' text-anchor='middle'>time (model units)</text>")
    parts.append(f"<text x='12' y='{pad_t + plot_h / 2:.0f}' fill='{_DIM}' "
                 f"font-size='10' text-anchor='middle' "
                 f"transform='rotate(-90 12 {pad_t + plot_h / 2:.0f})'>{_esc(y_label)}</text>")

    # series
    for i, (label, ys, color) in enumerate(series):
        pts = " ".join(f"{px(t):.1f},{py(v):.1f}" for t, v in zip(times, ys))
        parts.append(f"<polyline points='{pts}' fill='none' stroke='{color}' "
                     f"stroke-width='2' stroke-linejoin='round'/>")
        ly = pad_t + 6 + i * 16
        lx = pad_l + plot_w + 14
        parts.append(f"<line x1='{lx}' y1='{ly}' x2='{lx + 16}' y2='{ly}' "
                     f"stroke='{color}' stroke-width='2'/>")
        parts.append(f"<text x='{lx + 22}' y='{ly + 3}' fill='{_INK}' "
                     f"font-size='11'>{_esc(label)}</text>")
    parts.append("</svg>")
    return "".join(parts)


# --------------------------------------------------------------------------
# Report sections
# --------------------------------------------------------------------------
def _phi_chart(ens: Ensemble) -> str:
    series = []
    for i, lvl in enumerate((2, 3, 4, 5, 6)):
        series.append((f"Phi>={lvl} ({lore.PHI_LEVELS[lvl].qtr_name[:16]})",
                       ens.p_phi_ge[lvl], _SERIES_COLORS[i % len(_SERIES_COLORS)]))
    return _line_chart(ens.times, series, y_label="probability")


def _k_chart(ens: Ensemble) -> str:
    series = []
    for i, k in enumerate((1.0, 2.0, 3.0, 4.0)):
        series.append((f"K>={k:g} ({lore.k_domain(k)[:14]})",
                       ens.p_k_ge[k], _SERIES_COLORS[i % len(_SERIES_COLORS)]))
    return _line_chart(ens.times, series, y_label="probability")


def _outcome_chart(ens: Ensemble) -> str:
    series = [
        ("P(any civ alive)", ens.p_any_alive, _GREEN),
        ("P(stable galactic empire)", ens.p_stable_empire, _AMBER),
    ]
    return _line_chart(ens.times, series, y_label="probability")


def _example_phi_chart(example: Trajectory) -> str:
    """Field-mastery trajectories of the example history's civilizations."""
    series = []
    civs = sorted(example.final["civs"], key=lambda c: -c["Phi"])[:6]
    for i, c in enumerate(civs):
        ys = example.civ_series(c["cid"], "Phi")
        series.append((c["name"][:18], ys, _SERIES_COLORS[i % len(_SERIES_COLORS)]))
    return _line_chart(example.times, series, y_max=6.0, y_label="field mastery Phi")


def _final_table(example: Trajectory) -> str:
    rows = []
    for c in sorted(example.final["civs"], key=lambda c: -c["Phi"]):
        alive = ("<span class='alive'>active</span>" if c["alive"]
                 else "<span class='dead'>lost</span>")
        rows.append(
            f"<tr><td>{_esc(c['name'])}</td><td>{alive}</td>"
            f"<td>{c['K']:.2f}</td><td>{c['Phi']:.2f}</td>"
            f"<td>{c['phi_level']}</td><td>{c['G']:.2f}</td>"
            f"<td>{c['I']:.2f}</td><td>{c['stars']}</td>"
            f"<td>{c['breakthroughs']}</td><td>{c['collapses']}</td>"
            f"<td>{c['aeon']}</td></tr>")
    return ("<table><thead><tr><th>civilization</th><th>status</th><th>K</th>"
            "<th>Phi</th><th>lvl</th><th>G</th><th>I</th><th>stars</th>"
            "<th>brk</th><th>col</th><th>aeon</th></tr></thead><tbody>"
            + "".join(rows) + "</tbody></table>")


def _ladder_table() -> str:
    rows = []
    for lv in lore.PHI_LEVELS:
        rows.append(f"<tr><td>Phi_{lv.level}</td><td>{_esc(lv.capability)}</td>"
                    f"<td>{_esc(lv.qtr_name)}</td></tr>")
    return ("<table><thead><tr><th>level</th><th>capability (guidelines)</th>"
            "<th>QTR codex</th></tr></thead><tbody>" + "".join(rows)
            + "</tbody></table>")


def _vessel_table() -> str:
    rows = []
    for v in lore.VESSEL_CLASSES:
        rows.append(f"<tr><td>{_esc(v.name)}</td><td>{_esc(v.qtr_class)}</td>"
                    f"<td>{_esc(v.archetype)}</td><td>Phi&ge;{v.min_phi}</td>"
                    f"<td>{_esc(v.function)}</td></tr>")
    return ("<table><thead><tr><th>class</th><th>QTR ship class</th>"
            "<th>archetype</th><th>needs</th><th>function</th></tr></thead>"
            "<tbody>" + "".join(rows) + "</tbody></table>")


def _manifest_html() -> str:
    by_layer: dict = {}
    for tag in epistemic.manifest():
        by_layer.setdefault(str(tag.layer), []).append(tag)
    blocks = []
    for layer in ("empirical", "extrapolative", "speculative"):
        items = by_layer.get(layer, [])
        lis = "".join(f"<li><b>{_esc(t.name)}</b> &mdash; {_esc(t.note)}</li>"
                      for t in items)
        blocks.append(f"<div class='mcol'><h4 class='lay-{layer}'>{layer}</h4>"
                      f"<ul>{lis}</ul></div>")
    return f"<div class='manifest'>{''.join(blocks)}</div>"


def _stat_tiles(ens: Ensemble, example: Trajectory) -> str:
    ec = example.event_counts()
    tiles = [
        ("histories", f"{ens.n_runs}"),
        ("P(Phi&ge;3 deep-field, by end)", f"{ens.prob_phi_ge_by_end(3):.0%}"),
        ("P(Phi&ge;5 conversion, by end)", f"{ens.prob_phi_ge_by_end(5):.0%}"),
        ("P(Phi&ge;6 chronal, by end)", f"{ens.prob_phi_ge_by_end(6):.0%}"),
        ("P(K&ge;3 galactic, by end)", f"{ens.prob_k_ge_by_end(3.0):.0%}"),
        ("ensemble survival", f"{ens.survival_fraction():.0%}"),
        ("example breakthroughs", f"{ec.get('breakthrough', 0)}"),
        ("example collapses", f"{ec.get('collapse', 0)}"),
        ("example gate crossings", f"{ec.get('gate_crossing', 0)}"),
    ]
    cells = "".join(f"<div class='tile'><div class='tval'>{v}</div>"
                    f"<div class='tlab'>{k}</div></div>" for k, v in tiles)
    return f"<div class='tiles'>{cells}</div>"


# --------------------------------------------------------------------------
def build_report(ens: Ensemble, example: Trajectory, params, *,
                 preset: str = "default", nodes: int = 400,
                 civs: int = 12) -> str:
    """Assemble the full self-contained HTML report string."""
    present = f"{constants.NARRATIVE_PRESENT_YEARS:,}"
    prime = params.aeon.cycle_prime

    css = f"""
    :root {{ color-scheme: dark; }}
    * {{ box-sizing: border-box; }}
    body {{ margin:0; background:{_BG}; color:{_INK};
      font-family: ui-monospace,'SF Mono',Menlo,Consolas,monospace;
      font-size:14px; line-height:1.5; }}
    .wrap {{ max-width:960px; margin:0 auto; padding:32px 20px 80px; }}
    .topbar {{ display:flex; justify-content:space-between; align-items:baseline;
      border-bottom:1px solid {_GRID}; padding-bottom:10px; margin-bottom:8px;
      color:{_DIM}; font-size:11px; letter-spacing:.18em; text-transform:uppercase; }}
    h1 {{ font-size:26px; letter-spacing:.04em; margin:18px 0 2px; color:{_INK}; }}
    h1 .glyph {{ color:{_CYAN}; }}
    .sub {{ color:{_DIM}; margin:0 0 26px; font-size:13px; }}
    h2 {{ font-size:13px; letter-spacing:.22em; text-transform:uppercase;
      color:{_CYAN}; border-bottom:1px solid {_GRID}; padding-bottom:6px;
      margin:38px 0 14px; }}
    h4 {{ margin:0 0 8px; letter-spacing:.12em; text-transform:uppercase; font-size:11px; }}
    p {{ margin:10px 0; }}
    .dim {{ color:{_DIM}; }}
    .panel {{ background:{_PANEL}; border:1px solid {_GRID}; border-radius:8px;
      padding:16px 18px; margin:14px 0; overflow-x:auto; }}
    table {{ width:100%; border-collapse:collapse; font-size:12.5px; }}
    th,td {{ text-align:left; padding:5px 8px; border-bottom:1px solid {_GRID};
      white-space:nowrap; }}
    th {{ color:{_DIM}; font-weight:600; text-transform:uppercase; font-size:10.5px;
      letter-spacing:.1em; }}
    .alive {{ color:{_GREEN}; }} .dead {{ color:{_RED}; }}
    .tiles {{ display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin:14px 0; }}
    .tile {{ background:{_PANEL}; border:1px solid {_GRID}; border-radius:8px;
      padding:14px; }}
    .tval {{ font-size:22px; color:{_AMBER}; }}
    .tlab {{ font-size:10.5px; color:{_DIM}; text-transform:uppercase;
      letter-spacing:.08em; margin-top:4px; }}
    .manifest {{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; }}
    .manifest ul {{ margin:0; padding-left:18px; }}
    .manifest li {{ margin:4px 0; font-size:12px; color:{_DIM}; }}
    .manifest li b {{ color:{_INK}; font-weight:600; }}
    .lay-empirical {{ color:{_GREEN}; }}
    .lay-extrapolative {{ color:{_AMBER}; }}
    .lay-speculative {{ color:{_MAGENTA}; }}
    .final blockquote {{ border-left:2px solid {_CYAN}; margin:0; padding:2px 0 2px 16px;
      color:{_DIM}; white-space:pre-line; }}
    @media (max-width:680px) {{ .tiles,.manifest {{ grid-template-columns:1fr; }} }}
    """

    parts = [f"<style>{css}</style>", "<div class='wrap'>"]
    parts.append("<div class='topbar'><span>NERV // PELAGIAN ASSEMBLY</span>"
                 "<span>vacuum-navigation forecast</span></div>")
    parts.append("<h1><span class='glyph'>&#120009;</span> QTR Deep-Time Forecast</h1>")
    parts.append(
        f"<p class='sub'>An ensemble of {ens.n_runs} alternate histories over the "
        f"quantum-field ocean &middot; narrative present ~{present} years &middot; "
        f"prime aeon cycle P={prime} &middot; preset &ldquo;{_esc(preset)}&rdquo; "
        f"&middot; {civs} civilizations across {nodes} star systems.</p>")

    parts.append(_stat_tiles(ens, example))

    parts.append("<h2>Ascent of field mastery &Phi;</h2>")
    parts.append("<p class='dim'>Probability that <em>some</em> civilization has "
                 "reached each field-mastery level by time t &mdash; the coastal "
                 "&rarr; deep &rarr; aeonic &rarr; chronal ladder of guidelines "
                 "section 8, emerging as successive S-curves (design rule 1).</p>")
    parts.append(f"<div class='panel'>{_phi_chart(ens)}</div>")

    parts.append("<h2>Ascent of energy mastery K</h2>")
    parts.append("<p class='dim'>Kardashev index (guidelines section 7), a "
                 "<em>separate</em> axis from field mastery (design rule 2). "
                 "Galactic energy (K&ge;3) requires actually settling a galactic "
                 "sector.</p>")
    parts.append(f"<div class='panel'>{_k_chart(ens)}</div>")

    parts.append("<h2>Survival &amp; stable empire</h2>")
    parts.append(f"<div class='panel'>{_outcome_chart(ens)}</div>")

    parts.append("<h2>One history in detail</h2>")
    parts.append("<p class='dim'>A single sampled timeline &mdash; field mastery of "
                 "its leading powers, then their final state.</p>")
    parts.append(f"<div class='panel'>{_example_phi_chart(example)}</div>")
    parts.append(f"<div class='panel'>{_final_table(example)}</div>")

    parts.append("<h2>The field-mastery ladder</h2>")
    parts.append(f"<div class='panel'>{_ladder_table()}</div>")
    parts.append("<h2>Vessel classes</h2>")
    parts.append(f"<div class='panel'>{_vessel_table()}</div>")

    parts.append("<h2>Epistemic manifest</h2>")
    parts.append("<p class='dim'>Every mechanism is marked empirical, "
                 "extrapolative, or speculative (guidelines section 2; design "
                 "rule 12) &mdash; narrative assumptions are never hidden in "
                 "constants.</p>")
    parts.append(_manifest_html())

    parts.append("<h2>Final principle</h2>")
    parts.append(
        "<div class='final'><blockquote>No civilization is the final form.\n"
        "No empire is permanent.\nNo scientific paradigm is complete.\n"
        "No cultural memory is perfectly preserved.\nThe Field is continuous.\n"
        "Civilizations are temporary configurations within it.</blockquote></div>")

    parts.append("</div>")
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>QTR Deep-Time Forecast</title></head><body>"
            + "".join(parts) + "</body></html>")
