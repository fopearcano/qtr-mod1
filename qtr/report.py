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
from .deeptime import cosmos, eras, species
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
# The deep-time era-ladder diagram (log cosmic time vs evolution level)
# --------------------------------------------------------------------------
def _era_ladder_chart(ens: Ensemble, example: Trajectory,
                      width=820, height=440) -> str:
    """Recreate the *Tempo profondo delle civilta* diagram from simulation.

    X = logarithmic cosmic time (~today .. ~1e14 yr); Y = evolution level 1-7.
    The thick curve is the ensemble-mean deepest era over time; amber points are
    the reference diagram's era anchors; the dashed line is the narrative present.
    """
    pad_l, pad_r, pad_t, pad_b = 150, 20, 44, 54
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b
    logx0, logx1 = 2.0, math.log10(constants.COSMIC_TIME_MAX_YEARS)  # 1e2 .. 5e11

    def px(year):
        lx = math.log10(max(year, 1e2))
        return pad_l + (lx - logx0) / (logx1 - logx0) * plot_w

    def py(level):
        return pad_t + (1.0 - (min(max(level, 1.0), 7.0) - 1.0) / 6.0) * plot_h

    parts = [f"<svg viewBox='0 0 {width} {height}' width='100%' "
             f"preserveAspectRatio='xMidYMid meet' role='img'>"]

    # y gridlines + era labels
    for e in eras.ERAS:
        y = py(e.level)
        parts.append(f"<line x1='{pad_l}' y1='{y:.1f}' x2='{pad_l+plot_w}' "
                     f"y2='{y:.1f}' stroke='{_GRID}' stroke-width='1'/>")
        parts.append(f"<text x='{pad_l-10}' y='{y-4:.1f}' fill='{_INK}' "
                     f"font-size='11' text-anchor='end'>{e.level}. {_esc(e.level_name)}</text>")
        parts.append(f"<text x='{pad_l-10}' y='{y+8:.1f}' fill='{_DIM}' "
                     f"font-size='9' text-anchor='end'>K {_esc(_krange(e))} &#183; "
                     f"&#934;{_esc(_prange(e))}</text>")

    # x ticks (log decades of years)
    xt = [(1e2, "today"), (1e6, "1M"), (1e8, "100M"), (1e9, "1G"),
          (1e10, "10G"), (1e12, "1T"), (1e13, "10T"), (1e14, "100T")]
    for year, lab in xt:
        x = px(year)
        parts.append(f"<line x1='{x:.1f}' y1='{pad_t}' x2='{x:.1f}' "
                     f"y2='{pad_t+plot_h}' stroke='{_GRID}' stroke-width='1' "
                     f"stroke-dasharray='2 4'/>")
        parts.append(f"<text x='{x:.1f}' y='{height-32}' fill='{_DIM}' "
                     f"font-size='10' text-anchor='middle'>{lab}</text>")
    parts.append(f"<text x='{pad_l+plot_w/2:.0f}' y='{height-12}' fill='{_DIM}' "
                 f"font-size='10' text-anchor='middle'>time into the future (log years)</text>")

    # narrative present (~50 Gyr, Oceanic->Eonic cusp)
    xp = px(constants.DEEP_NARRATIVE_PRESENT_YEARS)
    parts.append(f"<line x1='{xp:.1f}' y1='{pad_t}' x2='{xp:.1f}' "
                 f"y2='{pad_t+plot_h}' stroke='{_AMBER}' stroke-width='1.5' "
                 f"stroke-dasharray='5 4' opacity='0.8'/>")
    parts.append(f"<text x='{xp:.1f}' y='{pad_t-6}' fill='{_AMBER}' font-size='10' "
                 f"text-anchor='middle'>narrative present (50 Gyr)</text>")

    # reference era anchors (the diagram's canonical points)
    for e in eras.ERAS:
        cx, cy = px(e.time_years), py(e.level)
        parts.append(f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='4' fill='{_AMBER}' "
                     f"opacity='0.9'/>")

    # ensemble-mean evolution level over cosmic time (the simulated ascent)
    if ens.cosmic_years and ens.mean_level:
        pts = " ".join(f"{px(y):.1f},{py(l):.1f}"
                       for y, l in zip(ens.cosmic_years, ens.mean_level))
        parts.append(f"<polyline points='{pts}' fill='none' stroke='{_CYAN}' "
                     f"stroke-width='3' stroke-linejoin='round'/>")

    # one example history's leading frontier (thin)
    ex_years = example.cosmic_years
    ex_level = _example_frontier(example)
    if ex_years and ex_level:
        pts = " ".join(f"{px(y):.1f},{py(l):.1f}"
                       for y, l in zip(ex_years, ex_level))
        parts.append(f"<polyline points='{pts}' fill='none' stroke='{_MAGENTA}' "
                     f"stroke-width='1.5' stroke-dasharray='4 3' opacity='0.8'/>")

    # legend
    lx = pad_l + 8
    parts.append(f"<circle cx='{lx+4}' cy='{pad_t+8}' r='4' fill='{_AMBER}'/>"
                 f"<text x='{lx+14}' y='{pad_t+11}' fill='{_INK}' font-size='10'>"
                 f"reference diagram anchors</text>")
    parts.append(f"<line x1='{lx}' y1='{pad_t+24}' x2='{lx+12}' y2='{pad_t+24}' "
                 f"stroke='{_CYAN}' stroke-width='3'/>"
                 f"<text x='{lx+18}' y='{pad_t+27}' fill='{_INK}' font-size='10'>"
                 f"simulated ensemble-mean ascent</text>")
    parts.append(f"<line x1='{lx}' y1='{pad_t+40}' x2='{lx+12}' y2='{pad_t+40}' "
                 f"stroke='{_MAGENTA}' stroke-width='1.5' stroke-dasharray='4 3'/>"
                 f"<text x='{lx+18}' y='{pad_t+43}' fill='{_INK}' font-size='10'>"
                 f"one sampled history</text>")
    parts.append("</svg>")
    return "".join(parts)


def _krange(e) -> str:
    return f"{e.k_lo:g}" if e.k_lo == e.k_hi else f"{e.k_lo:g}-{e.k_hi:g}"


def _prange(e) -> str:
    return f"{e.phi_lo}" if e.phi_lo == e.phi_hi else f"{e.phi_lo}-{e.phi_hi}"


def _example_frontier(example: Trajectory) -> list:
    """Cumulative-max evolution level of the example history (monotone envelope)."""
    n = len(example.times)
    level = [1.0] * n
    for cid, s in example.series.items():
        for i in range(n):
            if s["alive"][i] < 0.5:
                continue
            lv = eras.level_scalar(s["K"][i], s["Phi"][i])
            if lv > level[i]:
                level[i] = lv
    # cumulative max -> the frontier only advances
    out, run = [], 1.0
    for v in level:
        run = max(run, v)
        out.append(run)
    return out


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


def _era_table_html() -> str:
    rows = []
    for e in eras.ERAS:
        attrs = "; ".join(e.attributes[:3])
        rows.append(
            f"<tr><td>{e.level}. {_esc(e.era_name)}</td>"
            f"<td>K {_esc(_krange(e))}</td><td>&#934;{_esc(_prange(e))}</td>"
            f"<td>{_esc(_years(e.time_years))}</td>"
            f"<td class='attr'>{_esc(attrs)}</td></tr>")
    return ("<table><thead><tr><th>era</th><th>energy</th><th>field</th>"
            "<th>~time</th><th>signature</th></tr></thead><tbody>"
            + "".join(rows) + "</tbody></table>")


def _cosmic_timeline_html() -> str:
    """The LCDM cosmological eras (diagram 5) with free-energy availability."""
    cells = []
    for ce in cosmos.COSMIC_ERAS:
        avail = int(round(ce.availability * 100))
        span = f"{_years(ce.t_start_years)} &ndash; {_years(ce.t_end_years)}"
        cells.append(
            f"<div class='cera'><div class='cbar' style='width:{max(avail,4)}%'></div>"
            f"<div class='cname'>{_esc(ce.name)}</div>"
            f"<div class='cspan'>{span}</div>"
            f"<div class='cnote'>{_esc(ce.note)}</div>"
            f"<div class='cavail'>free energy {avail}%</div></div>")
    stages = " &rarr; ".join(cosmos.AEON_LIFECYCLE)
    return (f"<div class='ctimeline'>{''.join(cells)}</div>"
            f"<p class='dim' style='margin-top:10px'>Penrose CCC aeon lifecycle: "
            f"{_esc(stages)} &mdash; the remote future of one aeon is conformally "
            f"matched to the hot beginning of the next (T(U<sub>k</sub>) &rarr; "
            f"U<sub>k+1</sub>).</p>")


_PLAUS_COLOR = {"HIGH": _GREEN, "MEDIUM": _AMBER, "LOW-MEDIUM": "#c7b34a",
                "LOW": _MAGENTA, "VERY-LOW": _RED}


def _species_panel_html() -> str:
    cards = []
    for s in species.SPECIES:
        col = _PLAUS_COLOR.get(s.plausibility, _DIM)
        cards.append(
            f"<div class='scard'>"
            f"<div class='sname'>{_esc(s.name)}</div>"
            f"<div class='sbadge' style='color:{col};border-color:{col}'>"
            f"{_esc(s.plausibility)}</div>"
            f"<div class='smeta'>{_esc(s.body_plan)} &middot; {_esc(s.environment)}"
            f" &middot; {_esc(s.mind_type)} minds</div>"
            f"<div class='snote'>{_esc(s.note)}</div></div>")
    return f"<div class='species'>{''.join(cards)}</div>"


def _self_reference_html() -> str:
    chain = " &rarr; ".join(species.SELF_REFERENCE_SCALE)
    return f"<p class='selfref'>{_esc_chain(chain)}</p>"


def _esc_chain(chain: str) -> str:
    # chain already contains &rarr; entities; escape only the words
    return chain


def _years(y) -> str:
    if y == math.inf:
        return "&infin;"
    if y >= 1e9:
        return f"{y/1e9:g} Gyr"
    if y >= 1e6:
        return f"{y/1e6:g} Myr"
    if y >= 1e3:
        return f"{y/1e3:g} kyr"
    return f"{y:g} yr"


def _fates_infinity_html() -> str:
    """Diagram-4 fate models and diagram-2 'infinity of infinities'."""
    rows = []
    for f in cosmos.FATES:
        rows.append(f"<tr><td>{_esc(f.name)}</td><td>{_esc(f.beginning)}</td>"
                    f"<td>{_esc(f.expansion)}</td><td>{_esc(f.end_state)}</td></tr>")
    table = ("<table><thead><tr><th>fate</th><th>beginning</th>"
             "<th>expansion</th><th>end state</th></tr></thead><tbody>"
             + "".join(rows) + "</tbody></table>")
    inf = "".join(f"<li><b>{_esc(name)}</b> &mdash; {_esc(note)}</li>"
                  for name, note in cosmos.INFINITY_TAXONOMY)
    return (f"{table}"
            f"<p class='dim' style='margin-top:12px'><b>The infinity of "
            f"infinities</b> (Penrose CCC preserves a universe lifecycle but "
            f"makes it recurrent):</p><ul class='inf'>{inf}</ul>"
            f"<p class='dim'>{_esc(cosmos.MULTIVERSE.note)}</p>")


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
    mean_final_level = ens.mean_level[-1] if ens.mean_level else 1.0
    final_era = eras.classify(0.0, 0.0)
    # name the era by the mean final level directly
    lvl_idx = min(7, max(1, int(round(mean_final_level))))
    final_era = eras.ERA_BY_LEVEL[lvl_idx]
    tiles = [
        ("histories", f"{ens.n_runs}"),
        ("mean deepest era reached", f"{final_era.level}. {final_era.era_name}"),
        ("P(Oceanic, &Phi;&ge;4 by end)", f"{ens.prob_phi_ge_by_end(4):.0%}"),
        ("P(Eonic, K&ge;4 by end)", f"{ens.prob_k_ge_by_end(4.0):.0%}"),
        ("P(Chronal, &Phi;&ge;6 by end)", f"{ens.prob_phi_ge_by_end(6):.0%}"),
        ("P(galactic, K&ge;3 by end)", f"{ens.prob_k_ge_by_end(3.0):.0%}"),
        ("ensemble survival", f"{ens.survival_fraction():.0%}"),
        ("example breakthroughs", f"{ec.get('breakthrough', 0)}"),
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
    td.attr {{ white-space:normal; color:{_DIM}; }}
    .ctimeline {{ display:grid; grid-template-columns:repeat(3,1fr); gap:8px; }}
    .cera {{ background:{_PANEL}; border:1px solid {_GRID}; border-radius:6px;
      padding:10px; position:relative; overflow:hidden; }}
    .cbar {{ position:absolute; top:0; left:0; height:3px; background:{_CYAN}; }}
    .cname {{ color:{_INK}; font-size:12px; font-weight:600; margin-top:2px; }}
    .cspan {{ color:{_AMBER}; font-size:10px; }}
    .cnote {{ color:{_DIM}; font-size:10.5px; margin-top:4px; }}
    .cavail {{ color:{_DIM}; font-size:10px; margin-top:4px; letter-spacing:.05em; }}
    .species {{ display:grid; grid-template-columns:repeat(2,1fr); gap:10px; }}
    .scard {{ background:{_PANEL}; border:1px solid {_GRID}; border-radius:8px;
      padding:12px; }}
    .sname {{ color:{_INK}; font-weight:600; font-size:12.5px; display:inline; }}
    .sbadge {{ float:right; font-size:9.5px; border:1px solid; border-radius:10px;
      padding:1px 7px; letter-spacing:.06em; }}
    .smeta {{ color:{_DIM}; font-size:10.5px; margin-top:6px; }}
    .snote {{ color:{_DIM}; font-size:11px; margin-top:5px; }}
    .selfref {{ color:{_CYAN}; letter-spacing:.04em; }}
    ul.inf {{ margin:6px 0 0; padding-left:18px; }}
    ul.inf li {{ color:{_DIM}; font-size:11.5px; margin:3px 0; }}
    ul.inf li b {{ color:{_INK}; }}
    @media (max-width:680px) {{ .tiles,.manifest,.ctimeline,.species {{ grid-template-columns:1fr; }} }}
    """

    parts = [f"<style>{css}</style>", "<div class='wrap'>"]
    parts.append("<div class='topbar'><span>NERV // PELAGIAN ASSEMBLY</span>"
                 "<span>vacuum-navigation forecast</span></div>")
    parts.append("<h1><span class='glyph'>&#120009;</span> QTR Deep-Time Forecast</h1>")
    parts.append(
        f"<p class='sub'>Tempo profondo delle civilta &mdash; an ensemble of "
        f"{ens.n_runs} alternate histories climbing the seven-level era ladder "
        f"over the quantum-field ocean &middot; prime aeon cycle P={prime} "
        f"&middot; preset &ldquo;{_esc(preset)}&rdquo; &middot; {civs} "
        f"civilizations across {nodes} star systems.</p>")

    parts.append(_stat_tiles(ens, example))

    # -- the deep-time framework: the era ladder (headline) --
    parts.append("<h2>The civilizational era ladder</h2>")
    parts.append(
        "<p class='dim'>The deep-time framework's seven-level ladder &mdash; "
        "Terrestrial &rarr; Solar &rarr; Diaspora &rarr; Galactic &rarr; Oceanic "
        "&rarr; Eonic &rarr; Chronal &mdash; with its coupling of energy mastery "
        "K and field mastery &Phi;. The simulated ensemble-mean ascent is laid "
        "over the reference diagram's era anchors.</p>")
    parts.append(f"<div class='panel'>{_era_ladder_chart(ens, example)}</div>")
    parts.append(f"<div class='panel'>{_era_table_html()}</div>")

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

    parts.append("<h2>The cosmological substrate</h2>")
    parts.append("<p class='dim'>The universe civilizations run against "
                 "(&Lambda;CDM timeline; diagrams 2, 4, 5). Free-energy "
                 "availability falls across the cosmic eras and caps energy "
                 "mastery over deep time &mdash; which is what makes migration "
                 "between conformal aeons worthwhile.</p>")
    parts.append(f"<div class='panel'>{_cosmic_timeline_html()}</div>")

    parts.append("<h2>Ultimate fates &amp; the infinity of infinities</h2>")
    parts.append("<p class='dim'>How a universe may end (diagram 4), and the "
                 "recurrent CCC structure that layers infinite futures, "
                 "infinitely many aeons, and infinitely many parallel chains "
                 "(diagram 2). This universe's sampled fate: "
                 f"<b>{_esc(example.final.get('fate', 'Heat Death / Big Freeze'))}"
                 "</b>.</p>")
    parts.append(f"<div class='panel'>{_fates_infinity_html()}</div>")

    parts.append("<h2>The projected species spectrum</h2>")
    parts.append("<p class='dim'>Who is doing the thinking (diagram 3): eight "
                 "convergent archetypes, mapped from each civilization's mind mix. "
                 "Identity widens from the individual self to universal "
                 "self-reference as the ladder is climbed.</p>")
    parts.append(f"<div class='panel'>{_self_reference_html()}</div>")
    parts.append(f"<div class='panel'>{_species_panel_html()}</div>")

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
