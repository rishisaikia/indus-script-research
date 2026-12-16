# Recovering Indus sign order across two sites

**Rishi Saikia · Research note 01 · 16 December 2026 · Exploratory, not peer reviewed**

[Interactive study](https://rishisaikia.github.io/indus-script-research/) · [Research note (PDF)](docs/indus-sign-order.pdf) · [Every case](results/cases.csv) · [Controls](results/controls.csv) · [Methods](METHODS.md)

Can a model trained on inscriptions found at Mohenjo-daro recover the full order of a line found at Harappa when supplied only its signs? I tested 7–11 distinct signs per line. An exact match had to be the sole highest-ranked arrangement. The experiment tests catalogue order. It supplies no sign meanings.

| Transcription | Target | Exact | Best of 999 position shuffles | Excluding sources with ≥3 target signs |
|---|---|---:|---:|---:|
| ICIT-derived | Harappa | 15/50 | 5 | 3/50 |
| ICIT-derived | Mohenjo-daro | 17/163 | 10 | 4/163 |
| Mahadevan | Harappa | 12/45 | 4 | 3/45 |
| Mahadevan | Mohenjo-daro | 21/133 | 9 | 3/133 |

Each experiment trained on the opposite city only. The catalogues overlap. The length range was selected after earlier exploration. Repeated groups and related designs can help the model. A control that keeps adjacent pairs together from position one reaches the reverse ICIT-derived result in 98 of 999 trials. The two directions use different training sizes and targets. No prospective blind test or claim of priority is implied.

## Reproduce

Use Python 3.9 or later (standard library), a C++17 compiler and the two pinned digital transcriptions. From the repository root, run the following. The analysis checks both SHA-256 digests before using the files. It ignores suggested translations.

```sh
mkdir -p inputs
curl -fL https://raw.githubusercontent.com/field-cady/indus_valley_script_corpus/30308260d8da50151a79185c9e98404db9da331a/inscriptions.csv -o inputs/inscriptions.csv
curl -fL https://raw.githubusercontent.com/paragorth/Indus-/d62ec82d58642038640da25a97177d7a1fddc9d9/data/im77/im77_corpus_lines.csv -o inputs/im77.csv
python3 -B analysis/run.py inputs/inscriptions.csv inputs/im77.csv
```

The run writes to the ignored generated directory, including locally reconstructed orders, ties and all shuffle trials. It checks 1,173 exact-match indicators across 391 cases with a separate solver, then compares the deterministic results with the published tables. Set CXX to a compiler executable if needed. The reference run used Apple clang 21 and libc++. Standard libraries can produce different shuffle draws. The website runs locally with `python3 -m http.server 8000 --directory docs` and no build step.

## Provenance

- **G** denotes the [field-cady ICIT-derived export](https://github.com/field-cady/indus_valley_script_corpus/tree/30308260d8da50151a79185c9e98404db9da331a), via Lipi. Object numbers follow the supplied data. The study does not adopt the contributor’s interpretations.
- **IM** denotes a [digital transcription](https://github.com/paragorth/Indus-/tree/d62ec82d58642038640da25a97177d7a1fddc9d9/data/im77) of Iravatham Mahadevan, *The Indus Script: Texts, Concordance and Tables* (1977). IDs and sign coding systems differ across the two sources.
- H-39 and M-671 are compared using Vats, *Excavations at Harappa*, vol. II, no. 104, and Marshall, *Mohenjo-daro and the Indus Civilization*, vol. III, no. 21. Field references were checked against the exports and [Nitin Stephen Koshy’s Marshall table](https://github.com/epachayan/indus-script) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
- Related research includes [Yadav et al., *Segmentation of Indus Texts*](https://www.harappa.com/content/segmentation-indus-texts) and [Rao et al., *A Markov model of the Indus script*](https://doi.org/10.1073/pnas.0906237106).

This is a curated release of the cross-site study. Full input catalogues and scans are omitted. AI assisted with analysis design, programming, checks, writing and site preparation. Agreement between implementations is an internal check. Questions, methodological critiques and corrections with object references are welcome in [Issues](https://github.com/rishisaikia/indus-script-research/issues).

## Citation and reuse

Saikia, R. (2026). *Recovering Indus sign order across two sites* (Version 1.0.0). Zenodo. [https://doi.org/10.5281/zenodo.25281575](https://doi.org/10.5281/zenodo.25281575)

[Versioned source and results](https://github.com/rishisaikia/indus-script-research/tree/v1.0.0)

[Licence terms](LICENSE) cover the original note and figures under CC BY 4.0 and code under MIT. Third-party materials retain their own terms.
