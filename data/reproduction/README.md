# Did Pāli originate in western India?

## Guide to the evidence and calculations

This packet reproduces the comparisons in the working paper dated 29 December 2026. It starts with edited readings and corresponding passages. The research archive contains the full texts, source images, discarded readings and programs used to identify the passages. Neither a successful recalculation nor a perfect match between two editions establishes that the underlying reading is correct.

### Running the examples

Use Python 3.10 or later and run the following commands in this directory. The calculations work offline and replace the tables in `outputs`. Only the optional calculation of intervals in `weights.py` needs NumPy. We used NumPy 2.4.4. If it is unavailable, retain the two supplied weights tables. Save an unmodified copy before experimenting with the inputs.

    python3 replicate.py
    python3 geography.py
    python3 challenge.py
    python3 alternatives.py
    python3 weights.py
    python3 verify.py

The last program checks the figures against the observations and compares files with the supplied SHA-256 manifest. Run it before the other programs to check the original download. A difference in the last printed digit can also cause a digest to change on a different system. The separate project calculation, `python3 -m lab.papercheck`, compares 2,376 values across the two implementations, allowing a discrepancy of 0.0000011 for rounding. That check requires the full research archive.

### Where to find each calculation

Each table is a tab-separated text file in UTF-8 with a header. A blank means that a quantity is unavailable or inapplicable. Rates are fractions. Multiply by 100 for percentages. A difference of 0.025 means 2.5 percentage points. The first search is labelled `contexts`, the second `paths`. When a table has both a plain name and a name beginning with `paths-`, the latter contains the results of the second search.

| Paper | Files in outputs | What to look for |
|---|---|---|
| Table 1 | residuals, scores | Filter to gk and positions 1G.19 and 1G.23 for deer. The four individual readings are in inputs/contexts. |
| Figure 3 | weights, scores | The VRI interval comes from varying the weights of families. The short coloured line spans the four editions. |
| Table 2 | coverage, paths-coverage, paths-scores | The columns for the three editions use the second search. Exclude gksm for the two-site comparisons. |
| Figure 4 | paths-residuals | Look for bhṛtaka in IX and XI. The two positions share a single Pāli passage. |
| Table 3 | scores, paths-scores | Use the first search, sample main, edition vri and the modes base, three, cr and four. The text also gives the result of three in the second search. |
| Table 4 | endings | The last column isolates differences due to final o and e. |
| Table 5 | paths-scores, paths-endings, restricted | Use gj. Compare all 84 positions with the subset of 51. Removing mṛga from the latter leaves 40 families. |
| Figure 5 | decision, unlisted, alternative-coverage | The new comparison admits santīraṇaṃ at 6J.10. It changes membership in the sample without altering any text. |
| Table 6 | pooling, alternative-pooling | Use the second search, ending 0 and a blank omit field. The group ksm credits any one northern match. The field all_match requires all three. The bhṛtaka omission removes one family. |
| Figure 6 | controls, sites, geography | The first search supplies the positions labelled common. Score the closer site as one, the farther site as zero and a tie as half. |
| Table 7 | permutation, delete-site | Use the first search, common, base, min_km 0. The alternative cut of 100 km is recalculated at each permutation. |
| Table 8 | coverage, paths-coverage, challenge | Use the open bounds for VRI. The separate deletion analysis holds the passages fixed. |

### How the readings are identified

The keys g, k, s, m, d, j and e stand for Girnār, Kālsī, Shāhbāzgaṛhī, Mānsehrā, Dhauli, Jaugaḍa and Eṟṟaguḍi. In an edition key, vri is the Vipassana Research Institute text, bjt the Sri Lankan Buddha Jayanti text, rte the Royal Thai text and bilara the Mahāsaṅgīti text (MS).

* **places** gives the approximate coordinates and their sources. The distances are great-circle estimates between sites. They cannot be used to reconstruct a journey.
* **positions** records 570 places in the edicts. In 1G.19 the numeral names Major Rock Edict I, G the conventional subsection and 19 our index within it. A family groups related forms for equal weighting. The broad grouping unites further potentially related forms. The two IV flags show whether a family occurs in Edict IV, used in devising the comparison. The tags w and v identify ordinary and religious vocabulary. An embedded position has at least one Pāli comparison taken from inside a longer form.
* **stones** gives 2,140 eligible readings. The form follows the research transcription. The field base gives the letters compared before normalization. Full includes the ending where a comparison is possible, sometimes in the last member of a compound. The token key and link lead to the source. Hultzsch (1925) supplies six series and Sircar (1979) the seventh.
* **targets** gives 631 entries involving 332 Pāli forms. In the pattern, a hyphen separates the comparison base from the ending. Square brackets enclose the rest of a longer word. Vri marks a reading eligible for the original comparison regardless of passage.
* **streams** identifies the ordered text files of the second search. Each hash covers the uncompressed UTF-8 lines of document key, segment key, type and space-separated words, separated by tabs and terminated by LF. Headings and notes were excluded where tagged. Some transcriptions, especially the Thai text, have mixed content. We omitted the two separately presented Pātimokkhas in MS from the continuous Vinaya comparison to avoid counting rules twice. The first search followed each source document, including the two freestanding texts.
* **retrieval** counts distinct sets of four surrounding words, with a space for any central word. Each status has one character per edition, in the order vri, bjt, rte, bilara. A hyphen means absent, 1 unique and x repeated. The 1111 cells supply the 6,851 passages in **contexts**. The central readings have one-based word numbers within the indicated source segments. A context identifier is a digest prefix of the collection and the four surrounding words.
* **paths** gives 44,441 comparisons of words from the same collections. The four indices must correspond in both directions for all six pairs of editions, with a word on each side. We required at least one listed form in at least one edition. A match of indices can be a substitution of one word for another. The reference after @ is zero-based within a segment. The number after the dot in the context identifier is zero-based in the continuous VRI collection. Group and multiplicity refer to VRI’s local context. Original marks an occurrence of a first-search context. Same_reading also requires the four words to be identical to those previously recovered.
* **recovery** counts eligible, aligned and unaligned search terms in each edition and collection. The near condition requires a common word on each side within twelve words in all editions. **uncoupled** counts listed forms in each of the five collections without requiring an alignment.

The reference before the word index identifies a document and element for VRI, a source file and segment for BJT, a volume and page for the Thai text, and a SuttaCentral segment for MS. The printed page number sometimes differs from that in a digital index. References to facsimiles in the paper distinguish them.

### What the program counts

A Pāli passage may serve more than one position in the edicts. For the original comparison all four readings must be on the list for the position. In each edition we take the mean over passages for one position, then the mean over positions for one family, then the mean over families. Each site in a comparison has the same positions, passages and weights. Different pairs of sites need not have the same material. The gksm comparison uses all four inscriptions together.

The basic spelling rule disregards vowel length and doubled consonants and assimilates a nasal sign before a stop or nasal. The mode three groups r with l, s with ś and ṣ, and n with ṇ. The mode cr removes r after a consonant before a vowel. Four applies cr before three. Edge also allows for a stem cut just after the r. Literal retains the original distinctions in the comparison strings.

In **scores** the main comparison gives way in turn to equal weights for positions, larger families, omission of families present in IV, the same omission for larger families and restriction to ordinary words. The 4,999 random sets of family weights in **weights** are drawn from a uniform Dirichlet distribution with seed 281226. They show how much is riding on the weight assigned to particular vocabulary. They give no probability of a geographical origin.

In **coverage**, the open limits allow each missing reading to favour either inscription where the two sites differ. The limited calculation permits only forms already in the dictionary. Both preserve an identified reading of the edition being tested even when another edition prevented inclusion. In **alternative-limits** the same open calculation is made for all positions, those with candidates and those used in the original score.

The **unlisted** table records each extra reading against a particular set of listed forms and bases. An occurrence is counted once per such set per edition and passage, even when several positions share the set. The example is a source reference for inspection, with # before a one-based offset or @ before a zero-based offset. The tests in **alternative-scores** add likely formal variants (A), then changes of inflection, word division or related formations (AB), then doubtful substitutions (ABC). The last group deliberately includes weak or mistaken equations to assess the consequences. X remains unresolved or excluded. No new form was used to find additional passages. Fixed retains the old positions. Expanded allows a newly usable position. The effects by family include any change of denominator. A zero in the words field means a comparison of stems, including where the sample is restricted to forms with comparable endings.

The **sensitivity** table separates repeated contexts, new material, the Vinaya, neighbouring agreements and the animal uses of the deer word. In this table alone literal refers to the literal deer in MN. **Challenge** finds the smallest number of whole families whose removal would erase the lead, or whose scores would have to change to their worst possible values. Individual scores remain ties where the two inscriptions have the same spelling. **Uncoupled** tests the effect of ignoring passage correspondence, with either token or collection weights.

In the geographic tests, common requires Pāli material, all removes that condition. Both retain the prior choice and segmentation of words. For each focal site, the two other inscriptions are compared on evidence present at all three sites. **Orderings** records whether successive pairwise preferences can form a cycle when the words available for each comparison change. **Permutation** holds linguistic observations together and varies the assignment of complete inscriptions to sites. **Delete-site** excludes a site both as a reference and as the inscription being located.

### Sources and permissions

The canonical sources are the [Vipassana Research Institute](https://github.com/VipassanaTech/tipitaka-xml), [Tipitaka.lk](https://github.com/pathnirvana/tipitaka.lk/tree/0e53332d94648a5a9a57c2cf54fa3dfd22556486), the [BUDSIR-derived Thai text](https://github.com/jorgecaa/tipitaka.rte/tree/a8903ac76dcab9d0c643f0e9d508b98631621338) and [SuttaCentral](https://github.com/suttacentral/bilara-data/tree/74cbfe8437f092fdf1e7441e2af7a1ef7d4ffd77/root/pli/ms). The supplied word readings and references are for research. Continuous canonical texts and manuscript images are outside this packet. BJT carries CC BY-ND 4.0 and VRI specifies noncommercial use. Each source retains its own terms. Review permissions before circulating the material externally.
