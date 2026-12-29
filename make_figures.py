#!/usr/bin/env python3
"""Generate publication-grade JOCBS figures (British English, Libertinus Serif)."""
import csv
import json
import math
import os
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR', '/tmp/mplconfig')

import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import FancyArrowPatch, Rectangle
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
FIG_DIR = HERE / 'figures'
FIG_DIR.mkdir(exist_ok=True)
PKG = ROOT / 'paper' / 'reproduction'
RES = ROOT / 'results'

FONT_DIR = Path('/usr/local/texlive/2025/texmf-dist/fonts/opentype/public/libertinus-fonts')
for otf in FONT_DIR.glob('LibertinusSerif*.otf'):
    fm.fontManager.addfont(str(otf))
for otf in FONT_DIR.glob('LibertinusSans*.otf'):
    fm.fontManager.addfont(str(otf))

mpl.rcParams.update({
    'font.family': 'Libertinus Serif',
    'font.size': 9.5,
    'axes.edgecolor': '#333B44',
    'axes.linewidth': 0.7,
    'xtick.color': '#2B323B',
    'ytick.color': '#2B323B',
    'text.color': '#181E24',
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.facecolor': 'white',
    'axes.facecolor': 'white',
})

INK = '#181E24'
SLATE = '#225763'
CRIMSON = '#8E2828'
OCHRE = '#9B6B22'
GRAY = '#646E78'
LIGHT = '#D8DFE5'
FAINT = '#F4F6F7'

_d = math.pi / 180.0
_a, _b = 12 * _d, 32 * _d
_tan = lambda x: math.tan(math.pi / 4 + x / 2)
_N = math.log(math.cos(_a) / math.cos(_b)) / math.log(_tan(_b) / _tan(_a))
_F = math.cos(_a) * (_tan(_a) ** _N) / _N
_LON = 78.5
_R0 = _F / (_tan(22 * _d) ** _N)
_W, _H, _K = 2460, 2220, 60


def proj(lon, lat):
    rho = _F / (_tan(lat * _d) ** _N)
    th = _N * _d * (lon - _LON)
    return (_W / 2 + _K / _d * rho * math.sin(th),
            _H / 2 + _K / _d * (rho * math.cos(th) - _R0))


def read_tsv(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def fmt1(val):
    r = math.copysign(math.floor(abs(val) * 10 + 0.5) / 10, val)
    return f'{r:+.1f}'.replace('-', '−')


METRICS = json.loads((HERE / 'summary_metrics.json').read_text(encoding='utf-8'))


def make_fig1():
    fig = plt.figure(figsize=(10.5, 4.7))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.12, 1.0], wspace=0.14)

    ax = fig.add_subplot(gs[0, 0])
    land = Image.open(ROOT / 'atlas' / 'land.webp').convert('RGB')
    arr = np.asarray(land, dtype=np.float32)
    gray = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    muted = np.clip(0.55 * arr + 0.45 * gray[..., None] + 10, 0, 255).astype(np.uint8)
    x0, y0, cw, ch = 360, 220, 1780, 1520
    crop = muted[y0:y0 + ch, x0:x0 + cw]
    ax.imshow(crop, extent=[x0, x0 + cw, y0 + ch, y0], interpolation='bilinear')

    coords = {
        'g': (70.483, 21.526, 'Girnār'),
        'k': (77.848, 30.518, 'Kālsī'),
        's': (72.166, 34.224, 'Shāhbāzgaṛhī'),
        'm': (73.200, 34.341, 'Mānsehrā'),
        'd': (85.842, 20.189, 'Dhauli'),
        'j': (84.831, 19.523, 'Jaugaḍa'),
        'e': (77.577, 15.210, 'Eṟṟaguḍi'),
    }
    ref_cities = {'Sāvatthī': (82.051, 27.517), 'Rājagaha': (85.420, 25.030)}
    misplaced = {
        'Bhārhut': (80.846, 24.447),
        'Kanaganahalli': (76.933, 16.835),
        'Amarāvatī': (80.358, 16.575),
    }

    gx, gy = proj(70.483, 21.526)
    for name, rad in [('Bhārhut', -0.22), ('Kanaganahalli', 0.22), ('Amarāvatī', 0.18)]:
        px, py = proj(*misplaced[name])
        arr_patch = FancyArrowPatch(
            (px, py), (gx, gy),
            connectionstyle=f'arc3,rad={rad}',
            arrowstyle='-|>,head_length=5.5,head_width=3.2',
            color=CRIMSON, lw=1.35, ls='--', alpha=0.92, zorder=4, shrinkA=5, shrinkB=7
        )
        ax.add_patch(arr_patch)
        ax.scatter([px], [py], marker='D', s=32, facecolor=CRIMSON, edgecolor='white', lw=0.8, zorder=6)

    for name, (lon, lat) in ref_cities.items():
        px, py = proj(lon, lat)
        ax.scatter([px], [py], marker='o', s=24, facecolor='white', edgecolor='#4A525A', lw=1.1, zorder=5)

    for code, (lon, lat, name) in coords.items():
        px, py = proj(lon, lat)
        if code in 'sm':
            ax.scatter([px], [py], marker='s', s=36, facecolor=OCHRE, edgecolor='white', lw=0.8, zorder=6)
        else:
            ax.scatter([px], [py], marker='o', s=42, facecolor=SLATE, edgecolor='white', lw=0.9, zorder=6)

    halo = dict(boxstyle='round,pad=0.12', facecolor='white', edgecolor='none', alpha=0.72)
    label_pos = {
        'g': (-14, -4, 'right', 'center', SLATE, 'bold'),
        'k': (10, -2, 'left', 'center', SLATE, 'bold'),
        's': (-10, 12, 'right', 'top', OCHRE, 'bold'),
        'm': (10, -10, 'left', 'bottom', OCHRE, 'bold'),
        'd': (10, 6, 'left', 'bottom', SLATE, 'bold'),
        'j': (10, -8, 'left', 'top', SLATE, 'bold'),
        'e': (10, -8, 'left', 'top', SLATE, 'bold'),
    }
    for code, (lon, lat, name) in coords.items():
        px, py = proj(lon, lat)
        dx, dy, ha, va, col, wt = label_pos[code]
        ax.annotate(name, (px, py), xytext=(dx, dy), textcoords='offset points',
                    ha=ha, va=va, fontsize=8.4, color=col, fontweight=wt, bbox=halo, zorder=8)

    for name, (dx, dy, ha) in [('Sāvatthī', (8, -2, 'left')), ('Rājagaha', (8, 2, 'left'))]:
        px, py = proj(*ref_cities[name])
        ax.annotate(name, (px, py), xytext=(dx, dy), textcoords='offset points',
                    ha=ha, va='center', fontsize=7.8, style='italic', color='#4A525A', bbox=halo, zorder=7)

    mp_labels = {
        'Bhārhut': (9, 5, 'left', 'top', 'Bhārhut\n(→ Girnār, 1,109 km)'),
        'Kanaganahalli': (-8, -10, 'right', 'bottom', 'Kanaganahalli\n(855 km)'),
        'Amarāvatī': (9, 2, 'left', 'center', 'Amarāvatī\n(1,174 km)'),
    }
    for name, (dx, dy, ha, va, txt) in mp_labels.items():
        px, py = proj(*misplaced[name])
        ax.annotate(txt, (px, py), xytext=(dx, dy), textcoords='offset points',
                    ha=ha, va=va, fontsize=7.5, color=CRIMSON, fontweight='bold', bbox=halo, zorder=8)

    leg_x, leg_y = x0 + 60, y0 + ch - 235
    ax.add_patch(Rectangle((leg_x - 20, leg_y - 25), 740, 235, facecolor='white', edgecolor=LIGHT, lw=0.7, alpha=0.92, zorder=9))
    leg_items = [
        ('o', SLATE, 'Aśokan rock (Brāhmī)'),
        ('s', OCHRE, 'Aśokan rock (Kharoṣṭhī)'),
        ('D', CRIMSON, 'Non-royal site misassigned to Girnār'),
        ('o', 'white', 'Canonical centre (reference)'),
    ]
    for i, (mk, col, txt) in enumerate(leg_items):
        yy = leg_y + i * 52
        ec = '#4A525A' if col == 'white' else 'white'
        ax.scatter([leg_x + 15], [yy], marker=mk, s=26, facecolor=col, edgecolor=ec, lw=0.8, zorder=10)
        ax.text(leg_x + 48, yy, txt, va='center', ha='left', fontsize=7.3, color=INK, zorder=10)

    ax.set_xlim(x0, x0 + cw)
    ax.set_ylim(y0 + ch, y0)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_edgecolor('#9AA3AC')
        sp.set_linewidth(0.7)
    ax.set_title('A. Known non-royal sites pulled to Girnār', fontsize=10, fontweight='bold', loc='left', pad=7)

    ax2 = fig.add_subplot(gs[0, 1])
    sites_data = {r['query']: r for r in read_tsv(PKG / 'outputs' / 'sites.tsv')
                  if r['mode'] == 'base' and r['sample'] == 'common' and r['filter'] == 'any'}
    order = ['d', 'j', 'e', 's', 'm', 'g', 'k']
    names = {'g': 'Girnār', 'k': 'Kālsī', 's': 'Shāhbāzgaṛhī', 'm': 'Mānsehrā',
             'd': 'Dhauli', 'j': 'Jaugaḍa', 'e': 'Eṟṟaguḍi'}

    for idx, code in enumerate(order):
        r = sites_data[code]
        w, t, l = int(r['wins']), int(r['ties']), int(r['losses'])
        y = len(order) - 1 - idx
        if code == 'k':
            ax2.axhspan(y - 0.42, y + 0.42, color='#FBF0F0', zorder=0)
        for j in range(15):
            x = j + 1
            if j < w:
                ax2.scatter([x], [y], s=58, marker='o', facecolor=SLATE, edgecolor='none', zorder=3)
            elif j < w + t:
                ax2.scatter([x], [y], s=54, marker='o', facecolor='white', edgecolor=GRAY, lw=1.2, zorder=3)
            else:
                ax2.scatter([x], [y], s=54, marker='s', facecolor=CRIMSON, edgecolor='none', zorder=3)
        ax2.text(16.3, y, f'{w}', ha='right', va='center', fontsize=8.5, color=SLATE, fontweight='bold')
        ax2.text(17.7, y, f'{t}', ha='right', va='center', fontsize=8.5, color=GRAY)
        ax2.text(19.2, y, f'{l}', ha='right', va='center', fontsize=8.5, color=CRIMSON, fontweight='bold' if l > 0 else 'normal')

    ax2.set_yticks(range(len(order)))
    ax2.set_yticklabels([names[c] for c in reversed(order)], fontsize=9)
    ax2.get_yticklabels()[0].set_fontweight('bold')
    ax2.get_yticklabels()[0].set_color(CRIMSON)
    ax2.set_xlim(0.2, 19.8)
    ax2.set_ylim(-0.85, len(order) - 0.1)
    ax2.set_xticks([1, 5, 10, 15])
    ax2.set_xticklabels(['1', '5', '10', '15'], fontsize=8)
    ax2.set_xlabel('Fifteen pairwise proximity trials per rock', fontsize=8.5, color=GRAY, labelpad=4)
    ax2.text(16.3, len(order) - 0.35, 'Near', ha='right', va='bottom', fontsize=7.8, color=SLATE, fontweight='bold')
    ax2.text(17.7, len(order) - 0.35, 'Tie', ha='right', va='bottom', fontsize=7.8, color=GRAY)
    ax2.text(19.2, len(order) - 0.35, 'Far', ha='right', va='bottom', fontsize=7.8, color=CRIMSON, fontweight='bold')
    ax2.scatter([1.2], [-0.66], s=32, marker='o', facecolor=SLATE, zorder=4)
    ax2.text(1.8, -0.66, 'Nearer rock closer', va='center', fontsize=7.6, color=INK)
    ax2.scatter([7.5], [-0.66], s=30, marker='o', facecolor='white', edgecolor=GRAY, lw=1.1, zorder=4)
    ax2.text(8.1, -0.66, 'Tie', va='center', fontsize=7.6, color=INK)
    ax2.scatter([10.3], [-0.66], s=30, marker='s', facecolor=CRIMSON, zorder=4)
    ax2.text(10.9, -0.66, 'Farther rock closer', va='center', fontsize=7.6, color=INK)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.spines['left'].set_visible(False)
    ax2.tick_params(axis='y', length=0)
    ax2.set_title('B. Aśokan hold-out proximity test (71.9% overall; Kālsī 1/15)', fontsize=10, fontweight='bold', loc='left', pad=7)

    fig.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.12)
    fig.savefig(FIG_DIR / 'fig1_controls.pdf', bbox_inches='tight')
    fig.savefig(FIG_DIR / 'fig1_controls.png', bbox_inches='tight', dpi=300)
    plt.close(fig)


def make_fig2():
    fig = plt.figure(figsize=(10.2, 4.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.55, 1.0], wspace=0.28)

    ax = fig.add_subplot(gs[0, 0])
    decomp = METRICS['asokan_decomposition']
    order = ['k', 'd', 'e', 'j', 's', 'm']
    names = {'k': 'Kālsī', 'd': 'Dhauli', 'e': 'Eṟṟaguḍi', 'j': 'Jaugaḍa', 's': 'Shāhbāzgaṛhī', 'm': 'Mānsehrā'}
    labels = {c: f"{names[c]}\n(n = {decomp[c]['clean_n']})" for c in order}

    ax.axvline(0, color='#333B44', lw=0.9, zorder=1)
    for xv in [-5, 5, 10, 15, 20]:
        ax.axvline(xv, color='#E6ECEF', lw=0.7, zorder=0)
    ax.axhline(1.5, color='#B8C2CC', lw=0.8, ls=':', zorder=1)
    ax.text(23.8, 5.42, 'Brāhmī comparators', ha='right', va='bottom', fontsize=7.7, style='italic', color=GRAY)
    ax.text(23.8, 1.32, 'Kharoṣṭhī comparators', ha='right', va='top', fontsize=7.7, style='italic', color=GRAY)

    for idx, code in enumerate(order):
        d = decomp[code]
        y = len(order) - 1 - idx
        v_clean = d['clean_base']
        v_3nn = d['clean_three_nonasal']
        v_edgenn = d['clean_edge_nonasal']

        lo, hi = min(v_clean, v_3nn, v_edgenn), max(v_clean, v_3nn, v_edgenn)
        ax.plot([lo, hi], [y, y], color='#C4CFD6', lw=2.4, zorder=2)

        ax.scatter([v_clean], [y], s=58, marker='o', facecolor=SLATE, edgecolor='white', lw=0.7, zorder=4,
                   label='Cleaned baseline (13 epigraphic anomalies removed)' if idx == 0 else None)
        ax.scatter([v_3nn], [y], s=60, marker='D', facecolor=CRIMSON, edgecolor='white', lw=0.7, zorder=5,
                   label='+ Neutralise r/l, s/ś/ṣ, n/ṇ & optional ṃ' if idx == 0 else None)
        if code in 'sm':
            ax.scatter([v_edgenn], [y], s=62, marker='s', facecolor=OCHRE, edgecolor='white', lw=0.7, zorder=6,
                       label='+ Neutralise postconsonantal Cr (Kharoṣṭhī)' if code == 's' else None)

        ax.text(v_clean + 0.65, y, fmt1(v_clean), va='center', ha='left', fontsize=7.9, color=SLATE, fontweight='bold')
        if code in 'sm':
            ax.text(v_edgenn - 0.7, y, fmt1(v_edgenn), va='center', ha='right', fontsize=7.9, color=OCHRE, fontweight='bold')
        elif code == 'd':
            ax.text(v_3nn + 0.75, y, fmt1(v_3nn), va='center', ha='left', fontsize=7.9, color=CRIMSON, fontweight='bold')
        else:
            ax.text(v_3nn - 0.75, y, fmt1(v_3nn), va='center', ha='right', fontsize=7.9, color=CRIMSON, fontweight='bold')

    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([labels[c] for c in reversed(order)], fontsize=8.6)
    ax.set_xlim(-9.5, 24.8)
    ax.set_ylim(-0.6, 5.75)
    ax.set_xlabel('Girnār stem advantage over comparator (percentage points, VRI)', fontsize=8.6, color=INK)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(axis='y', length=0)
    ax.legend(loc='upper center', bbox_to_anchor=(0.48, -0.17), ncol=1, fontsize=7.7, frameon=False)
    ax.set_title('A. Phonological & orthographic ablation of Girnār’s stem lead', fontsize=9.8, fontweight='bold', loc='left', pad=7)

    ax2 = fig.add_subplot(gs[0, 1])
    kw = METRICS['kalinga_weathering']
    cats = ['Unmatched\npairwise stems', 'Matched 30 stems\n(0 D–J diffs)', 'Matched 17 words\n(0 D–J diffs)']
    d_vals = [kw['gd_vri_stem'], kw['gdj_g_vs_d_stem'], kw['gdj_g_vs_d_whole']]
    j_vals = [kw['gj_vri_stem'], kw['gdj_g_vs_j_stem'], kw['gdj_g_vs_j_whole']]
    x = np.arange(len(cats))
    w = 0.34
    b1 = ax2.bar(x - w / 2, d_vals, width=w, color=SLATE, edgecolor='none', label='Girnār vs. Dhauli')
    b2 = ax2.bar(x + w / 2, j_vals, width=w, color=CRIMSON, edgecolor='none', label='Girnār vs. Jaugaḍa')

    for bars, col in [(b1, SLATE), (b2, CRIMSON)]:
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.6, f'+{h:.1f}', ha='center', va='bottom', fontsize=8, color=col, fontweight='bold')

    ax2.annotate('16.8 pp gap is\nrock weathering', xy=(0.17, 5.5), xytext=(0.48, 20.0),
                 fontsize=7.6, color=CRIMSON, style='italic', ha='center',
                 arrowprops=dict(arrowstyle='->', color=CRIMSON, lw=0.95, connectionstyle='arc3,rad=-0.16'))
    ax2.set_xticks(x)
    ax2.set_xticklabels(cats, fontsize=8.0)
    ax2.set_ylim(0, 25.5)
    ax2.set_ylabel('Girnār advantage (percentage points)', fontsize=8.5)
    ax2.grid(axis='y', color='#E6ECEF', lw=0.7, zorder=0)
    ax2.set_axisbelow(True)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.legend(loc='upper right', fontsize=7.6, frameon=True, facecolor='white', edgecolor=LIGHT)
    ax2.set_title('B. Kaliṅga cliff-weathering artefact', fontsize=9.8, fontweight='bold', loc='left', pad=7)

    fig.savefig(FIG_DIR / 'fig2_decomposition.pdf', bbox_inches='tight')
    fig.savefig(FIG_DIR / 'fig2_decomposition.png', bbox_inches='tight', dpi=300)
    plt.close(fig)


def make_fig3():
    fig = plt.figure(figsize=(10.5, 4.55))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.15], wspace=0.28)

    ax = fig.add_subplot(gs[0, 0])
    content = {r['model']: float(r['brier']) for r in METRICS['choice_content']}
    grammar = {r['model']: float(r['brier']) for r in METRICS['choice_grammar']}
    models = ['votes', 'sites', 'spelling', 'both']
    m_labels = ['Copy-count\nbaseline', 'Site identity\nonly', 'Anonymous\nspelling only', 'Spelling +\nsite identity']
    y = np.arange(len(models))
    h = 0.34

    b1 = ax.barh(y + h / 2, [content[m] for m in models], height=h, color=SLATE, label='Content stems (370 slots, 140 families)')
    b2 = ax.barh(y - h / 2, [grammar[m] for m in models], height=h, color=CRIMSON, label='Grammatical items (312 slots, 39 families)')

    for bar in b1:
        v = bar.get_width()
        ax.text(v + 0.008, bar.get_y() + bar.get_height() / 2, f'{v:.3f}', va='center', ha='left', fontsize=7.9, color=SLATE, fontweight='bold')
    for bar in b2:
        v = bar.get_width()
        ax.text(v + 0.008, bar.get_y() + bar.get_height() / 2, f'{v:.3f}', va='center', ha='left', fontsize=7.9, color=CRIMSON, fontweight='bold')

    ax.text(0.852, 3.04, 'Adding site to spelling:\nContent Δ = −0.001\nGrammar Δ = −0.047',
            ha='right', va='top', fontsize=7.3, color=INK,
            bbox=dict(boxstyle='round,pad=0.28', facecolor=FAINT, edgecolor='#B8C2CC', lw=0.7))

    ax.set_yticks(y)
    ax.set_yticklabels(m_labels, fontsize=8.4)
    ax.set_ylim(3.62, -0.55)
    ax.set_xlim(0.42, 0.865)
    ax.set_xlabel('Out-of-sample Brier loss (lower = better prediction)', fontsize=8.5)
    ax.grid(axis='x', color='#E6ECEF', lw=0.7, zorder=0)
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.legend(loc='upper center', bbox_to_anchor=(0.48, -0.17), ncol=1, fontsize=7.5, frameon=False)
    ax.set_title('A. Edict-and-family hold-out: features vs. site names', fontsize=9.8, fontweight='bold', loc='left', pad=7)

    ax2 = fig.add_subplot(gs[0, 1])
    donors = [
        ('Bhārhut', 'C', 0.420, 0.275, 0.305),
        ('Sāñcī', 'C', 0.394, 0.294, 0.312),
        ('Pauni', 'C', 0.416, 0.255, 0.329),
        ('Beḍsā', 'W', 0.247, 0.405, 0.348),
        ('Bhājā', 'W', 0.309, 0.352, 0.339),
        ('Junnar', 'W', 0.124, 0.464, 0.412),
        ('Kārlē', 'W', 0.295, 0.362, 0.344),
        ('Kuḍā', 'W', 0.310, 0.296, 0.395),
        ('Nāśik', 'W', 0.215, 0.375, 0.409),
        ('Pitalkhorā', 'W', 0.509, 0.269, 0.222),
        ('Amarāvatī', 'S', 0.240, 0.415, 0.345),
        ('Kanaganahalli', 'S', 0.283, 0.361, 0.356),
    ]
    ys = np.arange(len(donors))
    c_arr = np.array([d[2] for d in donors])
    w_arr = np.array([d[3] for d in donors])
    s_arr = np.array([d[4] for d in donors])

    ax2.barh(ys, c_arr, color='#356A76', height=0.68, label='Central score')
    ax2.barh(ys, w_arr, left=c_arr, color='#B8883C', height=0.68, label='Western score')
    ax2.barh(ys, s_arr, left=c_arr + w_arr, color='#9E4B4B', height=0.68, label='Southern score')
    ax2.axhline(2.5, color='#181E24', lw=0.8, ls='--')
    ax2.axhline(9.5, color='#181E24', lw=0.8, ls='--')
    ax2.text(1.02, 1.0, 'True:\nCentral\n(3/3)', va='center', ha='left', fontsize=7.5, color='#356A76', fontweight='bold')
    ax2.text(1.02, 6.0, 'True:\nWestern\n(4/7)', va='center', ha='left', fontsize=7.5, color='#8C631F', fontweight='bold')
    ax2.text(1.02, 10.5, 'True:\nSouthern\n(0/2)', va='center', ha='left', fontsize=7.5, color=CRIMSON, fontweight='bold')

    for i, (site, reg, c_p, w_p, s_p) in enumerate(donors):
        best = max((c_p, 'C'), (w_p, 'W'), (s_p, 'S'))[1]
        ok = (best == reg)
        mx = c_p / 2 if best == 'C' else (c_p + w_p / 2 if best == 'W' else c_p + w_p + s_p / 2)
        if ok:
            ax2.scatter([mx], [i], marker='o', s=24, facecolor='white', edgecolor='none', zorder=5)
        else:
            ax2.scatter([mx], [i], marker='x', s=26, color='white', lw=1.4, zorder=5)

    ax2.set_yticks(ys)
    ax2.set_yticklabels([d[0] for d in donors], fontsize=8.3)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 1.22)
    ax2.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax2.set_xticklabels(['0', '0.25', '0.50', '0.75', '1.00'], fontsize=8)
    ax2.set_xlabel('Normalised area score (leave-one-site-out, 303 forms)', fontsize=8.5)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.tick_params(axis='y', length=0)
    ax2.legend(loc='upper center', bbox_to_anchor=(0.42, -0.17), ncol=3, fontsize=7.4, frameon=False)
    ax2.text(0.42, -0.27, 'White dot = correct region; white cross = misclassified', transform=ax2.transAxes,
             ha='center', va='top', fontsize=7.3, style='italic', color=GRAY)
    ax2.set_title('B. Non-royal donor inflections across 12 sites', fontsize=9.8, fontweight='bold', loc='left', pad=7)

    fig.savefig(FIG_DIR / 'fig3_brier_donors.pdf', bbox_inches='tight')
    fig.savefig(FIG_DIR / 'fig3_brier_donors.png', bbox_inches='tight', dpi=300)
    plt.close(fig)


def make_fig4():
    TITLES = ROOT / 'local' / 'lab' / 'titles'
    fig = plt.figure(figsize=(9.2, 6.9))

    ax_a = fig.add_axes([0.03, 0.755, 0.94, 0.17])
    im_g = Image.open(TITLES / 'DrG.png').convert('L')
    crop_g = im_g.crop((950, 95, 1938, 222))
    ax_a.imshow(crop_g, cmap='gray', aspect='auto', extent=[950, 1938, 222, 95])
    ax_a.add_patch(Rectangle((950, 95), 1938 - 950, 222 - 95, fill=False, edgecolor='#88929B', lw=0.6))
    ax_a.set_xlim(950, 1938)
    ax_a.set_ylim(222, 52)
    ax_a.axis('off')
    ax_a.text(950, 56, '(a)  Girnār Rock Edict I, line 11  (Hultzsch 1925, pl. facing p. 2)', fontsize=8.6, fontweight='bold', color=INK, va='bottom')
    for word, mx in [('dvo', 1029), ('morā', 1194), ('eko', 1395), ('mago', 1608), ('so', 1765), ('pi', 1879)]:
        col = CRIMSON if word == 'mago' else INK
        ax_a.text(mx, 83, word, ha='center', va='bottom', fontsize=9.8, style='italic', fontweight='bold' if word == 'mago' else 'normal', color=col)
        ax_a.plot([mx, mx], [87, 94], color=col, lw=1.3)

    ax_b = fig.add_axes([0.03, 0.525, 0.94, 0.175])
    im_j = Image.open(TITLES / 'DrJ.png').convert('L')
    crop_j = im_j.crop((165, 58, 745, 175))
    ax_b.imshow(crop_j, cmap='gray', aspect='auto', extent=[165, 745, 175, 58])
    ax_b.add_patch(Rectangle((165, 58), 745 - 165, 175 - 58, fill=False, edgecolor='#88929B', lw=0.6))
    ax_b.set_xlim(165, 745)
    ax_b.set_ylim(175, 18)
    ax_b.axis('off')
    ax_b.text(165, 22, '(b)  Jaugaḍa Rock Edict I, line 4  (Hultzsch 1925, pl. facing p. 102)', fontsize=8.6, fontweight='bold', color=INK, va='bottom')
    for word, mx in [('duve', 215), ('majūlā', 332), ('eke', 456), ('mige', 555), ('se', 660), ('pi', 710)]:
        col = CRIMSON if word == 'mige' else INK
        ax_b.text(mx, 47, word, ha='center', va='bottom', fontsize=9.8, style='italic', fontweight='bold' if word == 'mige' else 'normal', color=col)
        ax_b.plot([mx, mx], [51, 57], color=col, lw=1.3)

    ax_c = fig.add_axes([0.03, 0.245, 0.94, 0.225])
    im_bh = Image.open(TITLES / 'DrBh47.png').convert('RGB')
    crop_bh = im_bh.crop((66, 6, 1279, 361))
    ax_c.imshow(crop_bh, aspect='auto', extent=[66, 1279, 361, 6])
    ax_c.add_patch(Rectangle((66, 6), 1279 - 66, 361 - 6, fill=False, edgecolor='#88929B', lw=0.6))
    ax_c.set_xlim(66, 1380)
    ax_c.set_ylim(361, -50)
    ax_c.axis('off')
    ax_c.text(66, -42, '(c)  Bhārhut pillar relief caption B 47 (migajātakaṃ; Lüders et al. 1963, pl. XIII)', fontsize=8.6, fontweight='bold', color=INK, va='bottom')
    ax_c.plot([1260, 1295], [135, 135], color=GRAY, lw=0.9)
    ax_c.text(1302, 135, 'A 98', va='center', ha='left', fontsize=8.5, color=GRAY)
    ax_c.plot([1260, 1295], [260, 260], color=CRIMSON, lw=1.2)
    ax_c.text(1302, 260, 'B 47\n(miga-)', va='center', ha='left', fontsize=8.5, color=CRIMSON, fontweight='bold')

    ax_d1 = fig.add_axes([0.03, 0.035, 0.455, 0.145])
    im_p4 = Image.open(TITLES / 'DrP4.png').convert('RGB')
    crop_p4 = im_p4.crop((534, 92, 1502, 184))
    ax_d1.imshow(crop_p4, aspect='auto', extent=[534, 1502, 184, 92])
    ax_d1.add_patch(Rectangle((534, 92), 1502 - 534, 184 - 92, fill=False, edgecolor='#88929B', lw=0.6))
    ax_d1.set_xlim(534, 1502)
    ax_d1.set_ylim(184, 34)
    ax_d1.axis('off')
    ax_d1.text(534, 38, '(d)  Majjhima Nikāya 4 · London 1888 (Trenckner, I, p. 20)', fontsize=8.2, fontweight='bold', color=INK, va='bottom')
    ax_d1.text(962, 74, 'mago', ha='center', va='bottom', fontsize=9.6, style='italic', fontweight='bold', color=CRIMSON)
    ax_d1.plot([962, 962], [78, 91], color=CRIMSON, lw=1.3)

    ax_d2 = fig.add_axes([0.515, 0.035, 0.455, 0.145])
    im_b4 = Image.open(TITLES / 'DrB4.png').convert('RGB')
    crop_b4 = im_b4.crop((44, 120, 958, 206))
    ax_d2.imshow(crop_b4, aspect='auto', extent=[44, 958, 206, 120])
    ax_d2.add_patch(Rectangle((44, 120), 958 - 44, 206 - 120, fill=False, edgecolor='#88929B', lw=0.6))
    ax_d2.set_xlim(44, 958)
    ax_d2.set_ylim(206, 65)
    ax_d2.axis('off')
    ax_d2.text(44, 69, '(e)  Majjhima Nikāya 4 · Bangkok 1893 (vol. XII, p. 33)', fontsize=8.2, fontweight='bold', color=INK, va='bottom')
    ax_d2.text(306, 102, 'migo', ha='center', va='bottom', fontsize=9.6, style='italic', fontweight='bold', color=CRIMSON)
    ax_d2.plot([306, 306], [106, 119], color=CRIMSON, lw=1.3)

    fig.savefig(FIG_DIR / 'fig4_facsimiles.pdf', bbox_inches='tight')
    fig.savefig(FIG_DIR / 'fig4_facsimiles.png', bbox_inches='tight', dpi=300)
    plt.close(fig)


if __name__ == '__main__':
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    print('All 4 JOCBS figures built in', FIG_DIR)
