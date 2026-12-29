#!/usr/bin/env python3
"""
Build a clean, JOCBS-compliant Microsoft Word (.docx) manuscript directly from
why-girnar-wins-jocbs.tex:
  - A4 page size, 1-inch margins
  - 12pt Times New Roman (full Unicode Pāli/Sanskrit diacritics), single-spaced
  - Bottom-of-page native Word footnotes (10pt)
  - High-resolution (300 DPI) embedded PNG figures
  - All 6 tables built cleanly as native booktabs-styled Word tables (zero dropped tables)
"""
import re
import subprocess
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
TEX = HERE / 'why-girnar-wins-jocbs.tex'
OUT_DOCX = HERE / 'why-girnar-wins-jocbs.docx'
OUT_BLIND_DOCX = HERE / 'why-girnar-wins-jocbs-blind.docx'

# Exact structured definitions of Tables 1–5 (matching why-girnar-wins-jocbs.tex verbatim)
TABLES = {
    '@@TABLE_1@@': {
        'caption': 'Table 1. Known-Location Negative Controls: Non-Royal Transfer to Aśokan Rocks and Aśokan Hold-Out Permutations.',
        'cols': 6,
        'rows': [
            ('BANNER', 'Panel A. Non-royal Buddhist inscriptions matched to the seven Aśokan rock profiles'),
            ('HEADER', ['Query monument', 'Settings', 'Winning rock(s)', 'Nearest rock', 'Error (km)', 'Best poss. (km)']),
            ('DATA', ['Bhārhut (central)', '5', 'Girnār', 'Jaugaḍa', '1,109', '684']),
            ('DATA', ['Kanaganahalli (southern)', '5', 'Girnār', 'Eṟṟaguḍi', '855', '193']),
            ('DATA', ['Amarāvatī (southern)', '3', 'Girnār', 'Eṟṟaguḍi', '1,174', '334']),
            ('DATA', ['Junnar (western)', '5', 'Kālsī, Jaugaḍa', 'Girnār', '1,150', '438']),
            ('DATA', ['Kārlē (western)', '5', 'Girnār, Shāh., Māns.', 'Girnār', '436', '436']),
            ('DATA', ['Kuḍā (western)', '6', 'Girnār', 'Girnār', '451', '451']),
            ('DATA', ['Nāśik (western)', '3', 'Girnār', 'Girnār', '383', '383']),
            ('BANNER', 'Panel B. Aśokan hold-out triad proximity tests and site-permutation controls'),
            ('HEADER', ['Test scope', 'Triads', 'Actual accuracy', 'Mean permuted', '≥ Actual', 'Permutations']),
            ('DATA', ['All seven rocks (free)', '105', '71.9%', '50.0%', '178', '5,040']),
            ('DATA', ['All seven (within script)', '105', '71.9%', '59.7%', '45', '240']),
            ('DATA', ['Five Brāhmī rocks only', '30', '70.0%', '50.0%', '2', '120']),
            ('DATA', ['Brāhmī without Jaugaḍa', '12', '50.0%', '50.0%', '—', '—']),
        ],
        'note': 'Notes: Panel A reports all seven non-royal monuments meeting the minimum coverage floor (≥ 3 settings across ≥ 2 feature groups) using unmarked plain readings outside personal names (transport-places.tsv). Removing the single lexical item rāj- (‘king’) eliminates every sole Girnār win across all five surviving sites. Panel B reports the hold-out triad proximity tests (permutation.tsv, delete-site.tsv); ties receive 0.5 credit.',
    },
    '@@TABLE_2@@': {
        'caption': 'Table 2. Step-by-Step Decomposition of Girnār’s Stem Advantage Over Six Aśokan Comparators (VRI, Aligned Corpus; Percentage Points).',
        'cols': 9,
        'rows': [
            ('HEADER', ['Comparator', 'Raw n', 'Clean n (Fam.)', 'Raw', 'Clean', '+NoNas', '+3C & NoN', '+All (Cr)', 'W/T/L (3C+NN)']),
            ('BANNER', 'Brāhmī comparators (north, east, and south)'),
            ('DATA', ['Kālsī', '207', '200 (95)', '+19.8', '+18.6', '+18.3', '−2.3', '+5.4', '12 / 70 / 13']),
            ('DATA', ['Dhauli', '76', '76 (43)', '+20.7', '+20.7', '+20.7', '+1.4', '+6.0', '6 / 32 / 5']),
            ('DATA', ['Eṟṟaguḍi', '182', '180 (89)', '+9.6', '+11.2', '+11.2', '−1.2', '+5.9', '13 / 62 / 14']),
            ('DATA', ['Jaugaḍa', '84', '84 (62)', '+3.9', '+3.9', '+5.5', '−5.2', '+2.3', '7 / 44 / 11']),
            ('BANNER', 'Kharoṣṭhī comparators (northwest)'),
            ('DATA', ['Shāhbāzgaṛhī', '249', '243 (111)', '+15.4', '+16.1', '+15.1', '+6.1', '−1.8', '21 / 81 / 9']),
            ('DATA', ['Mānsehrā', '206', '202 (90)', '+15.9', '+17.8', '+16.4', '+9.3', '+2.9', '22 / 61 / 7']),
        ],
        'note': 'Notes: Values show Girnār’s family-weighted stem match rate minus the comparator’s rate (percentage points; negative values favour the comparator). Clean removes the thirteen symmetric epigraphic anomalies listed in the text. +NoNas neutralises optional pre-stop/pre-glide anusvāra omission. +3C & NoN additionally collapses r/l, s/ś/ṣ, and n/ṇ. +All (Cr) additionally deletes postconsonantal r (including stem-edge r). Under +All (Cr), Shāhbāzgaṛhī ties in family count at 9/93/9 (leading by 1.8 points on weighted rates) and Mānsehrā narrows to 14/69/7.',
    },
    '@@TABLE_3@@': {
        'caption': 'Table 3. Distinctively Girnār Westernisms versus Embedded Easternisms (Māgadhisms) in the Pāli Canon (Four Nikāyas and Vinaya, VRI).',
        'cols': 4,
        'rows': [
            ('BANNER', 'Panel A. Distinctively Girnār / western features rejected by canonical Pāli'),
            ('HEADER', ['Feature', 'Girnār', 'Other rocks', 'Pāli canon (4 Nikāyas + Vinaya)']),
            ('DATA', ['-tv- / -tm- > -tp-', 'ātpa (‘self’), chatpāro (‘four’), -itpā (14 clear)', 'ata-, catāli, -tu/-tva', 'attā (753), cattāro (1,219), -tvā; 0 -tp-']),
            ('DATA', ['-dṛśa > -risa (‘such’)', 'tārise, yārise, etārisaṃ (9/9)', 'tādise, tadiśe (7/7)', 'yādis-/tādis-/etādis- (550 in 4N+V; 879 all VRI); 0 -ris-ᵃ']),
            ('DATA', ['vṛkṣa (‘tree’)', 'vrachhā (II D)', 'lukhāni (D, J, E)', 'rukkh- (473); 0 vrach-']),
            ('DATA', ['kṣ > ch (select)', 'chudaka (‘small’), chāti (‘forbearance’)', 'khudaka, khaṃti', 'khuddak- (50), khanti (2); 0 chuddak-']),
            ('DATA', ['st/sth > sṭ', 'usṭāna (‘exertion’, VI J)', 'uṭhāna (K, J, E)', 'uṭṭhānaṃ (4); 0 usṭ-']),
            ('DATA', ['Unassimilated Cr / Cy', 'putra (‘son’), mitra (‘friend’), dhruva, samya (‘rightly’)', 'puta, mita, dhuva, samma', 'putta (174), mitta (76), dhuva (59), sammā (1,036)']),
            ('DATA', ['prati- dental', 'pratipatī (‘conduct’, IX G)', 'paṭipati (S, J, E)', 'paṭipatti (6)']),
            ('BANNER', 'Panel B. High-frequency embedded easternisms (Māgadhisms) preserved inside Pāli'),
            ('HEADER', ['Feature', 'Eastern Aśokan', 'Girnār', 'Pāli canon (4 Nikāyas + Vinaya, VRI)']),
            ('DATA', ['Voc. pl. -e vs. -o', '-e nom./voc. pl. pattern', '-o', 'bhikkhave (‘monks!’, 25,066) vs. bhikkhavo (143)']),
            ('DATA', ['Eastern se- (< tad-)', 'se (‘that/so’, K, D, J, E)', 'so / taṃ', 'seyyathāpi (‘just as’, 2,034), seyyathā (33)']),
            ('DATA', ['Adverbial -e (< -as)', 'pule (‘formerly’, E I F)', 'purā (G I F)', 'pure (‘formerly’, 115), sve/suve (‘tomorrow’, 27)']),
            ('DATA', ['Eastern l for r', 'l-dialect', 'r-dialect', 'palibodh- (‘impediment’, 36) vs. paribodh- (0)']),
            ('DATA', ['Nom. sg. -e fossils', '-e (K, D, J, E)', '-o', 'DN 2 doctrinal quotes (sukhe dukkhe jīvasattame, ‘pleasure, pain, soul as seventh’)']),
        ],
        'note': 'Notes: Counts verified directly on the 27 VRI XML files comprising DN, MN, SN, AN, and Vinaya (reanalyze.py), with -dṛśa full-canon counts from doublets-forms.tsv. ᵃExtending the search to īdis-/edis-/kīdis- (‘of what kind’) across the entire VRI canon yields 1,102 -d- tokens and just 2 -r- tokens (kīriso, Therīgāthā 387–388, one repeated refrain).',
    },
    '@@TABLE_4@@': {
        'caption': 'Table 4. Out-of-Sample Edict-and-Family Hold-Out Prediction: Anonymous Spelling Features versus Site Identity.',
        'cols': 7,
        'rows': [
            ('HEADER', ['Model information', 'Content Brier ↓', 'Content Log ↓', 'Content Top-1', 'Grammar Brier ↓', 'Grammar Log ↓', 'Grammar Top-1']),
            ('DATA', ['Copy-count baseline', '0.6255', '1.0950', '47.3%', '0.7729', '1.3082', '15.7%']),
            ('DATA', ['Site identity only', '0.5913', '1.0386', '49.0%', '0.6986', '1.1625', '30.1%']),
            ('DATA', ['Six liquid features only', '0.5254', '0.9211', '60.1%', '—', '—', '—']),
            ('DATA', ['Anonymous spelling features', '0.5180', '0.9048', '57.6%', '0.7453', '1.2596', '21.4%']),
            ('DATA', ['Spelling + site identity', '0.5169', '0.9049', '60.5%', '0.6988', '1.1623', '29.3%']),
            ('DATA', ['Site gain over spelling (Δ Brier)', '−0.0011', '(−0.018, +0.015)', '', '−0.0466', '(−0.083, −0.010)', '']),
        ],
        'note': 'Notes: Content stems: 370 slots, 140 families; Grammatical items: 312 slots, 39 families. Lower Brier and log loss indicate better calibrated out-of-sample probabilities (choice-models.tsv; 9,999-draw family resampling intervals in choice-resample.tsv: content −0.0176 to +0.0152; grammar −0.0825 to −0.0096). Girnār identity alone accounts for 0.0420 of the 0.0466 grammatical Brier improvement.',
    },
    '@@TABLE_5@@': {
        'caption': 'Table 5. Northern Pooling Artefacts (90 Shared Positions, 49 Families Outside Edict IV) and Unconstrained Direct Lookup Across Four Modern Pāli Editions.',
        'cols': 9,
        'rows': [
            ('HEADER', ['Site / group (Panel A)', 'VRI', 'BJT', 'Thai', 'Rival (Panel B)', 'Slots', 'Both elig.ᵃ', 'Direct n', 'Direct adv.']),
            ('DATA', ['Girnār alone', '62.7%', '64.7%', '62.7%', 'Kālsī', '207', '5', '201', '+12.5 pp']),
            ('DATA', ['Kālsī alone', '43.3%', '41.1%', '43.3%', 'Shāhbāzgaṛhī', '249', '2', '236', '+13.4 pp']),
            ('DATA', ['Shāhbāzgaṛhī alone', '46.4%', '44.2%', '46.4%', 'Mānsehrā', '206', '3', '192', '+9.0 pp']),
            ('DATA', ['Mānsehrā alone', '41.6%', '39.5%', '41.6%', 'Dhauli', '76', '2', '70', '+9.8 pp']),
            ('DATA', ['Any of K, S, M', '66.5%', '64.3%', '66.5%', 'Jaugaḍa', '84', '5', '82', '+9.2 pp']),
            ('DATA', ['Any of G, K, S', '77.0%', '76.9%', '77.0%', 'Eṟṟaguḍi', '182', '2', '175', '+7.8 pp']),
            ('DATA', ['Any of G, S, M', '72.9%', '72.8%', '72.9%', 'Free non-compound:', '', '', '', '']),
            ('DATA', ['Any of G, K, M', '72.2%', '72.1%', '72.2%', 'Kālsī (free)', '—', '—', '158', '+11.7 pp']),
        ],
        'note': 'Notes: Panel A (pooling.tsv) holds the 90 positions (49 families) shared by G, K, S, and M strictly constant; MS matches VRI throughout. Panel B (admissible.tsv, stone-results.tsv) shows how many aligned slots allowed both inscriptions to win across different Pāli editions (ᵃcolumn ‘Both elig.’), alongside an unconstrained direct lookup of unmodified rock forms in VRI without supplying a manual Pāli target list.',
    },
}


def set_cell_borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in('w:tcBorders')
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)
    for edge in ('left', 'right', 'top', 'bottom', 'insideH', 'insideV'):
        el = tcBorders.find(qn(f'w:{edge}'))
        if el is not None:
            tcBorders.remove(el)
    for edge, spec in [('top', top), ('bottom', bottom), ('left', None), ('right', None)]:
        el = OxmlElement(f'w:{edge}')
        if spec:
            el.set(qn('w:val'), 'single')
            el.set(qn('w:sz'), str(spec))
            el.set(qn('w:space'), '0')
            el.set(qn('w:color'), '181E24')
        else:
            el.set(qn('w:val'), 'none')
        tcBorders.append(el)


def insert_paragraph_after(ref_p, text='', bold=False, italic=False, size_pt=10.5, space_before=4, space_after=4):
    new_p = OxmlElement('w:p')
    ref_p._p.addnext(new_p)
    from docx.text.paragraph import Paragraph
    p = Paragraph(new_p, ref_p._parent)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.05
    if text:
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(size_pt)
        r.bold = bold
        r.italic = italic
    return p


def build_native_table(doc, anchor_p, spec):
    # Replace anchor paragraph with bold caption
    anchor_p.text = ''
    anchor_p.paragraph_format.space_before = Pt(10)
    anchor_p.paragraph_format.space_after = Pt(4)
    r = anchor_p.add_run(spec['caption'])
    r.font.name = 'Times New Roman'
    r.font.size = Pt(10.5)
    r.bold = True

    ncols = spec['cols']
    rows_spec = spec['rows']
    tbl = doc.add_table(rows=len(rows_spec), cols=ncols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Move table XML directly after anchor_p
    anchor_p._p.addnext(tbl._tbl)

    for i, (kind, content) in enumerate(rows_spec):
        row = tbl.rows[i]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement('w:cantSplit'))
        is_first = (i == 0)
        is_last = (i == len(rows_spec) - 1)
        if kind == 'BANNER':
            merged = row.cells[0]
            for c in row.cells[1:]:
                merged = merged.merge(c)
            p = merged.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(content)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(9.5)
            run.bold = True
            run.italic = True
            set_cell_borders(merged, top=12 if is_first else 6, bottom=4)
        else:
            for j, val in enumerate(content):
                cell = row.cells[j]
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.0
                run = p.add_run(val)
                run.font.name = 'Times New Roman'
                run.font.size = Pt(9.5)
                if kind == 'HEADER':
                    run.bold = True
                top_b = 12 if is_first else None
                bot_b = 6 if kind == 'HEADER' else (12 if is_last else None)
                set_cell_borders(cell, top=top_b, bottom=bot_b)

    # Insert table note directly after table
    note_el = OxmlElement('w:p')
    tbl._tbl.addnext(note_el)
    from docx.text.paragraph import Paragraph
    np = Paragraph(note_el, anchor_p._parent)
    np.paragraph_format.space_before = Pt(3)
    np.paragraph_format.space_after = Pt(10)
    np.paragraph_format.line_spacing = 1.02
    nr = np.add_run(spec['note'])
    nr.font.name = 'Times New Roman'
    nr.font.size = Pt(9.0)
    nr.italic = True


def inline_math_to_latex_text(m: re.Match) -> str:
    """Convert inline $...$ expressions to clean Unicode LaTeX text so Pandoc
    emits native Times New Roman text runs instead of Office Math (oMath) boxes."""
    inner = m.group(1).strip()
    special = {
        r'\binom{6}{2}=15': '(6 × 5) / 2 = 15',
        r'7!=5,040': '7! = 5,040',
        r'2!\times 5!=240': '2! × 5! = 240',
        r'p < 10^{-4}': r'\emph{p} < 10\textsuperscript{−4}',
        r'p=0.035': r'\emph{p} = 0.035',
        r'p=0.188': r'\emph{p} = 0.188',
        r'p=0.032': r'\emph{p} = 0.032',
        r'\Delta=-0.001': 'Δ = −0.001',
        r'\Delta=-0.047': 'Δ = −0.047',
        r'\Delta\text{Brier}\ge 0.0145': 'ΔBrier ≥ 0.0145',
        r'e': r'\emph{e}',
        r'n=142': r'\emph{n} = 142',
        r'n=141': r'\emph{n} = 141',
        r'n=122': r'\emph{n} = 122',
        r'n=51': r'\emph{n} = 51',
        r'\cdot': '·',
        r'>\,': '> ',
        r'>': '>',
        r'<': '<',
    }
    if inner in special:
        return special[inner]
    # Bold negative numbers like \mathbf{-2.3}
    bm = re.fullmatch(r'\\mathbf\{([+-]?[0-9.,]+)\}', inner)
    if bm:
        val = bm.group(1).replace('-', '−')
        return r'\textbf{' + val + '}'
    # Plain signed or unsigned numbers like +19.82, -1.8, -0.0176
    nm = re.fullmatch(r'[+-]?[0-9.,]+', inner)
    if nm:
        return inner.replace('-', '−')
    # Fallback cleanup
    return inner.replace('-', '−')


def preprocess_tex_for_pandoc(src: str, blind: bool = False) -> str:
    s = re.sub(r'figures/(fig\d+_[a-z_]+)\.pdf', r'figures/\1.png', src)
    # Resolve all table and figure cross-references cleanly
    ref_map = {
        r'\ref{tab:controls}': '1',
        r'\ref{tab:decomp}': '2',
        r'\ref{tab:innovations}': '3',
        r'\ref{tab:brier}': '4',
        r'\ref{tab:pooling}': '5',
        r'\ref{fig:controls}': '1',
        r'\ref{fig:decomp}': '2',
        r'\ref{fig:brier}': '3',
        r'\ref{fig:facsimiles}': '4',
    }
    for k, v in ref_map.items():
        s = s.replace(k, v)
    # Replace the 5 floating LaTeX tables with clean markers for native Word injection
    idx = [0]
    def repl_table(m):
        idx[0] += 1
        return f'\n\n@@TABLE_{idx[0]}@@\n\n'
    s = re.sub(r'\\begin\{table\}\[[^\]]*\][\s\S]*?\\end\{table\}', repl_table, s)
    assert idx[0] == 5, f'Expected 5 tables, found {idx[0]}'

    # Convert inline $...$ math to pure Unicode text (no OMML boxes in Word!)
    s = re.sub(r'\$([^$\n]+)\$', inline_math_to_latex_text, s)

    # Convert References list into clean hanging-indent paragraphs (no Word bullets)
    ref_m = re.search(r'\\begin\{list\}\{\}\{[\s\S]*?\\setstretch\{1\.08\}%\n\}([\s\S]*?)\\end\{list\}', s)
    if ref_m:
        items = [it.strip() for it in re.split(r'\n\s*\\item\s+', '\n' + ref_m.group(1)) if it.strip()]
        ref_paras = '\n\n'.join(items)
        s = s[:ref_m.start()] + '\n\n' + ref_paras + '\n\n' + s[ref_m.end():]

    s = s.replace(r'\clearpage', '').replace(r'\thispagestyle{plain}', '').replace(r'\FloatBarrier', '')
    s = re.sub(r'\\noindent\\rule\{[^}]*\}\{[^}]*\}', '', s)
    s = re.sub(r'\\vspace\*?\{[^}]*\}', '', s)

    # Convert front-matter title block cleanly into \title / \author / \maketitle
    title_block = re.search(r'% ==================== JOCBS FRONT PAGE ====================[\s\S]*?\\begin\{quote\}', s)
    if title_block:
        if blind:
            author_line = r'\author{[Author and affiliation omitted for blind peer review]}'
        else:
            author_line = r'\author{Lennart Lopin \\ Buddhist Research Institute (https://buddhism.institute) · ORCID: 0009-0001-2751-2060}'
        replacement = (
            r'\title{Why Girnār Wins: Negative Controls and the Limits of Locating Pāli Through Aśokan Epigraphy}' + '\n'
            + author_line + '\n'
            + r'\date{Manuscript prepared for the \emph{Journal of the Oxford Centre for Buddhist Studies}}' + '\n'
            + r'\maketitle' + '\n\n'
            + r'\begin{quote}'
        )
        s = s[:title_block.start()] + replacement + s[title_block.end():]

    if blind:
        s = re.sub(
            r'\\section\*\{Funding and Acknowledgements\}[\s\S]*?(?=\\section\*\{Data Availability)',
            r'\\section*{Funding and Acknowledgements}\n\n[Funding and institutional acknowledgements omitted for blind peer review.]\n\n',
            s,
        )
        s = s.replace(
            r'publicly archived at \url{https://github.com/novalis78/why-girnar-wins} (and bundled in \texttt{jocbs-replication.zip})',
            r'bundled in the anonymised replication archive (\texttt{jocbs-replication.zip}; public repository URL withheld for blind peer review)',
        )
    return s


def style_docx(path: Path, blind: bool = False):
    doc = Document(str(path))
    doc.core_properties.author = '' if blind else 'Lennart Lopin'
    doc.core_properties.last_modified_by = '' if blind else 'Lennart Lopin'
    doc.core_properties.title = 'Why Girnār Wins: Negative Controls and the Limits of Locating Pāli Through Aśokan Epigraphy'
    for sec in doc.sections:
        sec.page_width = Inches(8.27)
        sec.page_height = Inches(11.69)
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(1.0)

    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0x18, 0x1E, 0x24)
    normal.paragraph_format.line_spacing = 1.08
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.space_before = Pt(0)

    for st in doc.styles:
        if hasattr(st, 'font') and st.font is not None:
            st.font.name = 'Times New Roman'
            if st.name == 'Heading 1':
                st.font.size = Pt(13)
                st.font.bold = True
                st.font.color.rgb = RGBColor(0x18, 0x1E, 0x24)
                st.paragraph_format.space_before = Pt(14)
                st.paragraph_format.space_after = Pt(6)
            elif st.name == 'Heading 2':
                st.font.size = Pt(12)
                st.font.bold = True
                st.font.italic = True
                st.font.color.rgb = RGBColor(0x18, 0x1E, 0x24)
                st.paragraph_format.space_before = Pt(10)
                st.paragraph_format.space_after = Pt(4)
            elif st.name == 'Title':
                st.font.size = Pt(16)
                st.font.bold = True
                st.font.color.rgb = RGBColor(0x18, 0x1E, 0x24)
                st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif st.name in ('Author', 'Date', 'Subtitle'):
                st.font.size = Pt(12)
                st.font.italic = True
                st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif 'Footnote' in st.name:
                st.font.size = Pt(10)

    # Style inline Eṟṟaguḍi table already parsed by pandoc
    for tbl in list(doc.tables):
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        nrows = len(tbl.rows)
        for i, row in enumerate(tbl.rows):
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement('w:cantSplit'))
            for cell in row.cells:
                set_cell_borders(cell, top=12 if i == 0 else None, bottom=6 if i == 0 else (12 if i == nrows - 1 else None))
                for p in cell.paragraphs:
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(2)
                    for run in p.runs:
                        run.font.name = 'Times New Roman'
                        run.font.size = Pt(10)
                        if i == 0:
                            run.font.bold = True

    # Replace @@TABLE_1@@..@@TABLE_5@@ markers with crisp native Word tables
    for p in list(doc.paragraphs):
        key = p.text.strip()
        if key in TABLES:
            build_native_table(doc, p, TABLES[key])

    # Format remaining paragraphs, prepend Figure 1–4 labels, style hanging-indent References
    fig_num = 0
    in_refs = False
    for p in doc.paragraphs:
        txt = p.text.strip()
        if p.style and p.style.name in ('Title', 'Author', 'Date'):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if p.style and p.style.name == 'Heading 1' and txt == 'References':
            in_refs = True
            continue
        if in_refs and txt:
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.first_line_indent = Inches(-0.35)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.05
            for run in p.runs:
                run.font.name = 'Times New Roman'
                run.font.size = Pt(11)
            continue
        if p.style and p.style.name == 'Image Caption':
            fig_num += 1
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(10)
            p.paragraph_format.line_spacing = 1.05
            # Prepend bold "Figure N. " run before existing runs
            label_el = OxmlElement('w:r')
            rPr = OxmlElement('w:rPr')
            rFonts = OxmlElement('w:rFonts')
            rFonts.set(qn('w:ascii'), 'Times New Roman')
            rFonts.set(qn('w:hAnsi'), 'Times New Roman')
            rPr.append(rFonts)
            rPr.append(OxmlElement('w:b'))
            sz = OxmlElement('w:sz')
            sz.set(qn('w:val'), '21')  # 10.5pt
            rPr.append(sz)
            label_el.append(rPr)
            t_el = OxmlElement('w:t')
            t_el.set(qn('xml:space'), 'preserve')
            t_el.text = f'Figure {fig_num}. '
            label_el.append(t_el)
            first_run = p._p.find(qn('w:r'))
            if first_run is not None:
                first_run.addprevious(label_el)
            else:
                p._p.append(label_el)
            for run in p.runs:
                run.font.name = 'Times New Roman'
                run.font.size = Pt(10.5)
            continue
        for run in p.runs:
            run.font.name = 'Times New Roman'

    for shape in doc.inline_shapes:
        max_w = Inches(6.1)
        if shape.width > max_w:
            ratio = max_w / shape.width
            shape.width = int(max_w)
            shape.height = int(shape.height * ratio)

    doc.save(str(path))


def build_one(raw: str, out_path: Path, blind: bool = False):
    cleaned = preprocess_tex_for_pandoc(raw, blind=blind)
    with tempfile.TemporaryDirectory() as td:
        tmp_tex = Path(td) / 'jocbs_pandoc.tex'
        tmp_tex.write_text(cleaned, encoding='utf-8')
        subprocess.run([
            'pandoc', str(tmp_tex),
            '--from=latex',
            '--to=docx',
            f'--resource-path={HERE}',
            '-o', str(out_path),
        ], check=True)
    style_docx(out_path, blind=blind)
    label = 'blind-review' if blind else 'named'
    print(f'Built JOCBS {label} Word file: {out_path} ({out_path.stat().st_size:,} bytes)')


def main():
    raw = TEX.read_text(encoding='utf-8')
    build_one(raw, OUT_DOCX, blind=False)
    build_one(raw, OUT_BLIND_DOCX, blind=True)


if __name__ == '__main__':
    main()
