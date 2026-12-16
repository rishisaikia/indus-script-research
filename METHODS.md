# Methods and table key

## Selection

The unit is a distinct sequence per target site and transcription. A single-line component can enter even when another side is damaged. For G, require a completion flag, both end markers, one line of three-digit sign codes, and no 000 or 999. For IM, discard gaps and doubtful positions and retain single-line components. Unknown, Other sites and West Asian finds are excluded. Use the order given in each file. A catalogue flag is no guarantee of a legible original.

Use 7–11 distinct signs with no repetitions in a test line. Reject a target if a contiguous window anywhere at another named site has exactly that sign inventory in any order. Deduplicate all usable training sequences of any length from the opposite city. No translations, dates, object categories or sign crosswalks enter the score. The training and test sets swap roles geographically, so the two directions are dependent.

## Score

Let C(a,b) count transitions including a common boundary symbol 0 at both ends. Let T count all transitions and f(b) count all arrivals at b. The directed weight is

    w(a,b) = round(100000000 × ln(1 + C(a,b) × (T + 1000) / (α × (f(b) + 1))))

This is the order-dependent part of a first-order Markov log score with a smoothed unigram prior. For a fixed multiset of signs, the remaining marginal terms cancel. The primary score uses α = 1. Missing pairs contribute zero. Optimise the sum over every permutation with a subset dynamic program. Only the unique optimum counts. No credit is given for ties or reversals. The C++ routine checks whether the catalogue sequence wins, terminating early if a better or equal prefix reaches the same state. Python independently reconstructs the winner from sorted input, checking each hit indicator. A tied example in the local predictions file is only one of several maximisers.

## Comparisons

- For each of 999 trials per mode, shuffle the source rows independently by column within each length. Mode 1 uses individual columns. Mode 2 shuffles 1–2, 3–4 and subsequent pairs as blocks. Mode 3 leaves the first column as a separately shuffled singleton and pairs 2–3, 4–5 and so on. A trailing unpaired column is shuffled separately. Targets stay fixed and shuffled rows keep their multiplicities. This tests specified alternatives, without modelling independent site histories.
- In the cut4 and cut3 runs, exclude a whole source line if it contains at least four or three distinct target signs anywhere. Refit for each query. For the cut3 shuffles, shuffle the retained training lines separately for each query, allowing new triples to form. These trials have a different dependence structure. Removing sources can also eliminate useful pairs.
- The hard adjacency test allows only directed pairs observed inside training lines and uses no boundaries or frequency weights. A sole possible order can be wrong. For H-39 it gives 231 240 740 390 590 235 745 60 920.
- For each exact city hit of nine or more signs, remove each distinct source sequence in turn and refit. Count how often the unique match is lost. The reference shuffles use C++ std::mt19937 with seeds 51652 (city) and 53051 (cut3). The original study considered the length range after seeing longer examples in a wider analysis. Shuffles are descriptive, not a correction for that search.

## CSVs

- [cases](results/cases.csv) contains the 391 tests with all labels grouped per line. exact, no_ends, cut4 and cut3 are 0/1 unique hits for the full model, the model without boundary scores, and the two source exclusions. paths is the number of hard-rule solutions. path_correct records whether the true order is one of them. critical_deletions is blank where the deletion test did not run.
- [controls](results/controls.csv) counts hits under each rule. mean and maximum summarise shuffled totals. at_least counts trials reaching or exceeding the observed number. The train column counts distinct source lines.
- [h39](results/h39.csv) gives the H-39 transition matrix for the interactive figure. Zero denotes the boundary. Each weight is an integer in units of 10⁻⁸ log points.
- G refers to the ICIT-derived transcription and IM to the Mahadevan transcription. The two spellings of Mohenjo-daro are retained from the input files.

[Source versions, commands and citation](README.md)
