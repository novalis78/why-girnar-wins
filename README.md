# Why Girnār Wins: Negative Controls and the Limits of Locating Pāli Through Aśokan Epigraphy

**Author:** Lennart Lopin ([Buddhist Research Institute](https://buddhism.institute))  
**ORCID:** [0009-0001-2751-2060](https://orcid.org/0009-0001-2751-2060)  
**Funding:** Euler’s Identity, LLC in support of the Buddhist Research Institute  
**Target venue:** *Journal of the Oxford Centre for Buddhist Studies* (JOCBS)  
**Repository:** [https://github.com/novalis78/why-girnar-wins](https://github.com/novalis78/why-girnar-wins)

---

## Overview

This repository contains the complete standalone data, scripts, line-by-line epigraphic audit table, publication figures, and manuscript source for *Why Girnār Wins: Negative Controls and the Limits of Locating Pāli Through Aśokan Epigraphy*.

Key verified findings reproduced here:
1. **Known-location negative controls:** The same Aśokan similarity profile that selects Girnār for Pāli misplaces Bhārhut (1,109 km), Kanaganahalli (855 km), and Amarāvatī (1,174 km) to Girnār; in hold-out proximity tests across Aśoka’s seven Major Rock series, Kālsī fails 12/15 trials, and Brāhmī accuracy collapses to chance (50.0%) when Jaugaḍa alone is omitted.
2. **Epigraphic decomposition:** Symmetrically removing 13 verified carver errors/mismatches and neutralising three eastern/scribal consonant distinctions (*r/l*, *s/ś/ṣ*, *n/ṇ*) plus optional pre-stop/pre-glide anusvāra omission turns Girnār’s stem advantage over Kālsī (`+19.8` → `−2.3` pp), Eṟṟaguḍi (`+9.6` → `−1.2` pp), and Jaugaḍa (`+3.9` → `−5.2` pp) negative, while postconsonantal *Cr* neutralisation flips Shāhbāzgaṛhī (`−1.8` pp).
3. **Kaliṅga cliff-weathering control:** Across all 30 stems and 17 complete words preserved undamaged at both Dhauli and Jaugaḍa, the two Kaliṅga rocks disagree **zero times** (`+15.30` pp and `+11.15` pp against Girnār).
4. **Content vocabulary vs. grammar:** Under out-of-sample edict-and-family hold-out cross-validation, anonymous spelling rules beat site identity on content stems (`0.5180` vs. `0.5913` Brier; adding site labels gains `0.0011`), whereas site identity decisively beats spelling rules on grammatical items (`0.6986` vs. `0.7453` Brier; Girnār alone accounts for `0.0420`).

---

## Quick Verification

Requires **Python ≥ 3.10** (standard library only — zero external packages needed for data verification):

```bash
python3 reanalyze.py
```

Running `python3 reanalyze.py` recomputes all Aśokan decompositions, Kaliṅga matched-coverage controls, Edict IV comparisons, non-royal transfers, choice-model summaries, and northern union-pooling checks directly from `data/`, writing `summary_metrics.json` and `epigraphic-audit.tsv`.

*(Diagnostic counts across the 27 external VRI Tipiṭaka XML files are preserved in `summary_metrics.json` and automatically recomputed when run inside a local Chaṭṭha Saṅgāyana XML tree.)*

---

## Repository Contents

| Path | Description |
| --- | --- |
| `reanalyze.py` | Standalone verification and 13-anomaly epigraphic decomposition pipeline |
| `epigraphic-audit.tsv` | Line-by-line referee audit sheet (13 excluded anomalies + 30 shared Kaliṅga stems) |
| `summary_metrics.json` | Machine-verified numerical outputs cross-checked against all manuscript tables |
| `data/reproduction/` | Core Aśokan parallel corpus (`paths.tsv`, `positions.tsv`, `targets.tsv`, `royal.tsv`, `stones.tsv`, `places.tsv`), `replicate.py`, `direct.py`, and precomputed outputs (`permutation.tsv`, `delete-site.tsv`, `pooling.tsv`, `admissible.tsv`, `stone-results.tsv`, `sites.tsv`) |
| `data/results/` | Non-royal transfer (`transport-places.tsv`), Edict IV (`word-agreement.tsv`), out-of-sample choice models (`choice-models.tsv`, `choice-resample.tsv`, `choice-cases.tsv`), `-dṛśa` census (`doublets-forms.tsv`), and donor inflections (`inflect-predictions.tsv`) |
| `figures/` | All four publication figures (`fig1_controls`–`fig4_facsimiles`) in vector PDF and 300-DPI PNG |
| `manuscript/` | XeLaTeX source (`why-girnar-wins-jocbs.tex`), typeset reference PDF (`why-girnar-wins-jocbs.pdf`), and Word build script (`build_docx.py`) |
| `make_figures.py` | Matplotlib publication figure pipeline |

---

## Licence

- **Code (`*.py`, `*.tex`):** MIT License
- **Data tables, audit sheets, and figures:** Creative Commons Attribution 4.0 International (CC BY 4.0)
