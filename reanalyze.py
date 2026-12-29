#!/usr/bin/env python3
"""
Cleaned reanalysis and full verification suite for the JOCBS manuscript:
  "Why Girnār Wins: Negative Controls and the Limits of Locating Pāli
   Through Aśokan Epigraphy"

Includes all 13 symmetrically audited epigraphic anomalies across the six
Aśokan site comparisons, optional Brāhmī/Kharoṣṭhī anusvāra control,
Kaliṅga cliff-weathering control, Edict IV union-pooling verification,
shared-retention vs. Girnār-innovation table (including vrachhā/rukkhā),
and VRI Nikāya+Vinaya Māgadhism counts.
"""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean
import csv
import json
import re
import sys

OUT_DIR = Path(__file__).resolve().parent
LOCAL_DATA = OUT_DIR / 'data'
ROOT = Path(__file__).resolve().parents[1]
PKG = (LOCAL_DATA / 'reproduction') if (LOCAL_DATA / 'reproduction').exists() else (ROOT / 'paper' / 'reproduction')
RES = (LOCAL_DATA / 'results') if (LOCAL_DATA / 'results').exists() else (ROOT / 'results')
VRI_DIR = ROOT.parents[1] / 'tipitaka-xml' / 'romn'

sys.path.insert(0, str(PKG))
import replicate as rep  # noqa: E402

# All 13 symmetrically audited epigraphic anomalies (carver errors,
# haplography/dropped syllables, and non-cognate lexeme/tense mismatches).
ANOMALIES = {
    ('12H.6', 'k'): 'carver error punāti for pūjayati',
    ('13G.6', 'k'): 'truncated stem ṣama (missing -na) for samaṇā',
    ('13G.24', 'k'): 'haplography shushā (missing -su-) for shushushā',
    ('13U.1', 'k'): 'carver error gadhā for ladhā',
    ('13H.25', 'g'): 'carver error hāti for hoti',
    ('13M.7', 'g'): 'carver error pijit- for vijit-',
    ('12A.15', 'g'): 'carver error vivādh- for vividh-',
    ('8E.21', 'g'): 'carver error daspanaṃ (extraneous -p-) for dasanaṃ',
    ('1E.6', 's'): 'carver error sasu for sadhu',
    ('12D.18', 's'): 'carver error garan- for garah-',
    ('7E.10', 'm'): 'carver error śuti for śudhi',
    ('14E.17', 'k'): 'distinct lexeme diśā (direction) vs. deśa (country)',
    ('6E.5', 'k'): 'distinct tense/stem future kachhāmi vs. present karomi',
}

STOPS = set('kgcjṭḍtdpb') | {c + 'h' for c in 'kgcjṭḍtdpb'}
NASALS = {'ṅ', 'ñ', 'ṇ', 'n', 'm', 'ṃ'}
GLIDES_FRIC = {'y', 'v', 's', 'ś', 'ṣ', 'h'}


def strip_orthographic_nasal(s: str, mode: str = 'base') -> tuple:
    """Neutralise optional Brāhmī/Kharoṣṭhī anusvāra omission before stops/nasals/glides/sibilants."""
    u = list(rep.spelling(s, mode))
    out = []
    for i, c in enumerate(u):
        nxt = u[i + 1] if i + 1 < len(u) else ''
        if c in NASALS and nxt in STOPS:
            continue
        if c == 'ṃ' and nxt in (GLIDES_FRIC | NASALS | STOPS):
            continue
        out.append(c)
    return tuple(out)


def custom_gap(q, x, y, ed='vri', mode='base', drop_nasal=False):
    fn = (lambda s: strip_orthographic_nasal(s, mode)) if drop_nasal else (lambda s: rep.spelling(s, mode))
    vx, vy = fn(q.rock[x]), fn(q.rock[y])
    t = q.targets(ed)
    tot = sum(t.values())
    mx = sum(n for w, n in t.items() if fn(w) == vx) / tot
    my = sum(n for w, n in t.items() if fn(w) == vy) / tot
    return mx - my


def read_tsv(path: Path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def main():
    metrics = {}
    rows = rep.data('paths')

    # 1. Step-by-step Aśokan lexical decomposition across all 6 rivals (paths, VRI + 4 editions)
    decomp = {}
    for y in 'ksmdje':
        raw_sel = [q for q in rep.panel(rows, 'g' + y) if q.ready]
        clean_sel = [
            q for q in raw_sel
            if (q.slot, 'g') not in ANOMALIES and (q.slot, y) not in ANOMALIES
        ]
        removed = sorted(
            f"{q.slot}({q.family}:{'g' if (q.slot,'g') in ANOMALIES else y})"
            for q in raw_sel if q not in clean_sel
        )
        entry = {
            'raw_n': len(raw_sel),
            'raw_families': len(rep.by(raw_sel, 'family')),
            'clean_n': len(clean_sel),
            'clean_families': len(rep.by(clean_sel, 'family')),
            'removed': removed,
        }
        for ed in rep.EDS:
            entry[f'raw_{ed}'] = round(rep.mean(raw_sel, lambda q: q.gap('g', y, ed, 'base')) * 100, 2)
            entry[f'clean_{ed}'] = round(rep.mean(clean_sel, lambda q: q.gap('g', y, ed, 'base')) * 100, 2)
        for label, mode, dn in [
            ('clean_base', 'base', False),
            ('clean_nonasal', 'base', True),
            ('clean_three', 'three', False),
            ('clean_three_nonasal', 'three', True),
            ('clean_cr', 'cr', False),
            ('clean_all', 'four', False),
            ('clean_all_nonasal', 'four', True),
            ('clean_edge_nonasal', 'edge', True),
        ]:
            val = rep.mean(clean_sel, lambda q: custom_gap(q, 'g', y, 'vri', mode, dn)) * 100
            entry[label] = round(val, 2)
        for tag, mode, dn in [
            ('clean_base', 'base', False),
            ('clean_three_nonasal', 'three', True),
            ('clean_edge_nonasal', 'edge', True),
        ]:
            by_f = rep.by(clean_sel, 'family')
            c = Counter(rep.direction(fmean(custom_gap(q, 'g', y, 'vri', mode, dn) for q in qs)) for qs in by_f.values())
            entry[f'{tag}_wtl'] = [c[1], c[0], c[-1]]
        decomp[y] = entry
    metrics['asokan_decomposition'] = decomp

    # 2. Kaliṅga weathering control (Dhauli vs. Jaugaḍa)
    gd = [q for q in rep.panel(rows, 'gd') if q.ready]
    gj = [q for q in rep.panel(rows, 'gj') if q.ready]
    gdj = [q for q in rep.panel(rows, 'gdj') if q.ready]
    gdj_w = [q for q in rep.panel(rows, 'gdj', whole=True) if q.ready]
    dj_stem_diffs = [q.slot for q in gdj if rep.spelling(q.rock['d']) != rep.spelling(q.rock['j'])]
    dj_whole_diffs = [q.slot for q in gdj_w if rep.spelling(q.whole['d']) != rep.spelling(q.whole['j'])]
    metrics['kalinga_weathering'] = {
        'gd_n': len(gd), 'gd_fams': len(rep.by(gd, 'family')),
        'gd_vri_stem': round(rep.mean(gd, lambda q: q.gap('g', 'd', 'vri')) * 100, 2),
        'gj_n': len(gj), 'gj_fams': len(rep.by(gj, 'family')),
        'gj_vri_stem': round(rep.mean(gj, lambda q: q.gap('g', 'j', 'vri')) * 100, 2),
        'gdj_shared_n': len(gdj), 'gdj_shared_fams': len(rep.by(gdj, 'family')),
        'dj_stem_disagreements': len(dj_stem_diffs),
        'gdj_g_vs_d_stem': round(rep.mean(gdj, lambda q: q.gap('g', 'd', 'vri')) * 100, 2),
        'gdj_g_vs_j_stem': round(rep.mean(gdj, lambda q: q.gap('g', 'j', 'vri')) * 100, 2),
        'gdj_whole_n': len(gdj_w), 'gdj_whole_fams': len(rep.by(gdj_w, 'family')),
        'dj_whole_disagreements': len(dj_whole_diffs),
        'gdj_g_vs_d_whole': round(rep.mean(gdj_w, lambda q: q.gap('g', 'd', 'vri', 'base', True)) * 100, 2),
        'gdj_g_vs_j_whole': round(rep.mean(gdj_w, lambda q: q.gap('g', 'j', 'vri', 'base', True)) * 100, 2),
    }

    # 3. Endings comparison on paths
    endings = {}
    for y in 'ksmdje':
        sel = [q for q in rep.panel(rows, 'g' + y, whole=True) if q.ready]
        endings[y] = {
            'n': len(sel),
            'families': len(rep.by(sel, 'family')),
            'stem_vri': round(rep.mean(sel, lambda q: q.gap('g', y, 'vri', 'base', False)) * 100, 2),
            'whole_vri': round(rep.mean(sel, lambda q: q.gap('g', y, 'vri', 'base', True)) * 100, 2),
        }
    metrics['endings_paths'] = endings

    # 4. Edict IV direct comparison (Levman bridge, verified from results/word-agreement.tsv)
    wa = read_tsv(RES / 'word-agreement.tsv')
    iv_rows = [
        r for r in wa
        if r.get('study') == 'IV' and r.get('policy') == 'plain' and r.get('sample') == 'content'
        and r.get('part') == 'base' and r.get('variant') == 'basic' and r.get('edition') == 'vri'
        and r.get('first') == 'False' and r.get('support') == 'gksm' and r.get('weight') == 'family'
    ]
    metrics['edict_iv_gksm'] = iv_rows

    # 5. Geographic controls, transport, Brier models, donor transfer, target lock, pooling
    metrics['transport'] = [
        r for r in read_tsv(RES / 'transport-places.tsv')
        if r['policy'] == 'plain' and r['sample'] == 'outside' and r['target'] == 'place'
        and r['support'] == 'available' and r['floor'] == '1'
    ]
    cm = read_tsv(RES / 'choice-models.tsv')
    metrics['choice_content'] = [r for r in cm if r['analysis'] == 'primary' and r['model'] in ('votes', 'sites', 'liquid', 'spelling', 'both')]
    metrics['choice_grammar'] = [r for r in cm if r['analysis'] == 'grammar' and r['model'] in ('votes', 'sites', 'spelling', 'both', 'spelling+G')]
    metrics['admissible'] = read_tsv(PKG / 'outputs' / 'admissible.tsv')
    metrics['stone_results_vri'] = [r for r in read_tsv(PKG / 'outputs' / 'stone-results.tsv') if r['edition'] == 'vri' and r['rule'] in ('all', 'free')]
    metrics['pooling'] = [r for r in read_tsv(PKG / 'outputs' / 'pooling.tsv') if r['source'] == 'paths' and r['ending'] == '0' and r['edition'] in ('vri', 'bjt', 'rte')]

    # 6. VRI Nikāyas + Vinaya diagnostic counts (including rukkh- vs. vrachh-/vacch-)
    royal = read_tsv(PKG / 'inputs' / 'royal.tsv')
    g_tp = [r['raw'] for r in royal if r['site'] == 'g' and 'tp' in r['raw'].lower() and r['clear'] == '1']
    sutta_vin = (
        [
            p for p in sorted(VRI_DIR.glob('*.xml'))
            if p.name.startswith(('vin01m', 'vin02m', 's0101m', 's0102m', 's0103m',
                                  's0201m', 's0202m', 's0203m', 's0301m', 's0302m',
                                  's0303m', 's0304m', 's0305m', 's0401m', 's0402m',
                                  's0403m', 's0404m'))
        ]
        if VRI_DIR.exists() else []
    )
    if sutta_vin:
        c = Counter()
        prefix_counts = Counter()
        for p in sutta_vin:
            txt = p.read_text(encoding='utf-16', errors='ignore')
            txt = re.sub(r'<note[^>]*>.*?</note>', ' ', txt, flags=re.S)
            txt = re.sub(r'<[^>]+>', ' ', txt).lower()
            for w in re.findall(r'[a-zāīūṭḍṇṅñṃḷ]+', txt):
                if w in (
                    'bhikkhave', 'bhikkhavo', 'seyyathā', 'seyyathāpi', 'pure',
                    'sve', 'suve', 'attā', 'cattāro', 'putto', 'puttā', 'mitto',
                    'mittā', 'dhuvaṃ', 'dhuvo', 'khanti', 'uṭṭhānaṃ', 'paṭipatti',
                    'sammā', 'atthāya', 'hitāya', 'sukhāya', 'rukkho', 'rukkhaṃ', 'rukkhā',
                ):
                    c[w] += 1
                if w.startswith('palibodh'): prefix_counts['palibodh-'] += 1
                if w.startswith('paribodh'): prefix_counts['paribodh-'] += 1
                if w.startswith(('tādis', 'yādis', 'etādis')): prefix_counts['tādis/yādis/etādis'] += 1
                if w.startswith(('tāris', 'yāris', 'etāris')): prefix_counts['tāris/yāris/etāris'] += 1
                if re.search(r'(ātp|catp|itpā)', w): prefix_counts['-tp-'] += 1
                if w.startswith(('chudak', 'chuddak')): prefix_counts['chud(d)ak-'] += 1
                if w.startswith('khuddak'): prefix_counts['khuddak-'] += 1
                if w.startswith('rukkh'): prefix_counts['rukkh-'] += 1
                if w.startswith('vrach'): prefix_counts['vrach-'] += 1
        metrics['vri_diagnostics'] = {
            'vri_files': len(sutta_vin),
            'girnar_clear_tp_tokens': len(g_tp),
            'girnar_tp_examples': sorted(set(g_tp)),
            'word_counts': dict(sorted(c.items())),
            'prefix_counts': dict(sorted(prefix_counts.items())),
        }
    else:
        prev = OUT_DIR / 'summary_metrics.json'
        if prev.exists():
            metrics['vri_diagnostics'] = json.loads(prev.read_text(encoding='utf-8')).get('vri_diagnostics', {})
        else:
            metrics['vri_diagnostics'] = {
                'vri_files': 0,
                'note': 'VRI XML directory not present in standalone bundle; see precomputed summary_metrics.json',
                'girnar_clear_tp_tokens': len(g_tp),
                'girnar_tp_examples': sorted(set(g_tp)),
            }

    # 7. Emit line-by-line epigraphic audit sheet for peer-review inspection
    audit_rows = []
    by_slot = {q.slot: q for q in rows}
    for (slot, site), reason in sorted(ANOMALIES.items()):
        q = by_slot.get(slot)
        audit_rows.append({
            'audit_section': '13_epigraphic_anomalies',
            'slot': slot,
            'family': q.family if q else '',
            'site': site,
            'girnar_reading': q.rock.get('g', '') if q else '',
            'comparator_reading': q.rock.get(site, '') if q else '',
            'pali_vri_targets': ','.join(sorted(q.targets('vri').keys())) if q else '',
            'ruling': reason,
        })
    for q in gdj:
        audit_rows.append({
            'audit_section': '30_kalinga_shared_stems',
            'slot': q.slot,
            'family': q.family,
            'site': 'd_vs_j',
            'girnar_reading': q.rock.get('g', ''),
            'comparator_reading': f"D={q.rock.get('d','')} | J={q.rock.get('j','')}",
            'pali_vri_targets': ','.join(sorted(q.targets('vri').keys())),
            'ruling': 'Dhauli == Jaugaḍa' if rep.spelling(q.rock['d']) == rep.spelling(q.rock['j']) else 'DIFF',
        })
    audit_path = OUT_DIR / 'epigraphic-audit.tsv'
    with audit_path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(
            f,
            fieldnames=['audit_section', 'slot', 'family', 'site', 'girnar_reading', 'comparator_reading', 'pali_vri_targets', 'ruling'],
            delimiter='\t',
            lineterminator='\n',
        )
        w.writeheader()
        w.writerows(audit_rows)

    out_path = OUT_DIR / 'summary_metrics.json'
    out_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"Wrote {out_path} and {audit_path} ({len(audit_rows)} audited rows)")
    print("\n=== UPDATED 13-ANOMALY AŚOKAN DECOMPOSITION (VRI, paths) ===")
    print(f"{'Site':5s} {'RawN':>4s} {'ClnN':>4s} {'Fam':>3s} {'Raw':>7s} {'Clean':>7s} {'NoNas':>7s} {'3C+NN':>7s} {'All+NN':>7s}  3C+NN_WTL     Edge+NN_WTL")
    for y in 'ksmdje':
        d = decomp[y]
        print(f"{y:5s} {d['raw_n']:4d} {d['clean_n']:4d} {d['clean_families']:3d} {d['raw_vri']:+7.2f} {d['clean_base']:+7.2f} {d['clean_nonasal']:+7.2f} {d['clean_three_nonasal']:+7.2f} {d['clean_edge_nonasal']:+7.2f}  {str(d['clean_three_nonasal_wtl']):13s} {str(d['clean_edge_nonasal_wtl'])}")
    print("\n=== EDICT IV GKSM ===")
    for r in iv_rows:
        print(' ', r.get('site'), 'exact=', r.get('exact'), 'dist=', r.get('distance'), 'share=', r.get('share'))
    print("\n=== VRI rukkh- & vrach- ===")
    print(' ', metrics['vri_diagnostics']['prefix_counts'])


if __name__ == '__main__':
    main()
