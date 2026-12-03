# The Easiest Bounty in the World

![Bounty](https://make.fun/badge/u-pad1221-the-easiest-bounty-in-the-world-e131fe1b.svg)
![Rank](https://make.fun/badge/u-pad1221-the-easiest-bounty-in-the-world-e131fe1b/m1651/makefun-easiest-bounty/rank.svg)
![Reward](https://make.fun/badge/u-pad1221-the-easiest-bounty-in-the-world-e131fe1b/m1651/makefun-easiest-bounty/reward.svg)

Entry for [The Easiest Bounty in the World](https://make.fun/bounty/u-pad1221-the-easiest-bounty-in-the-world-e131fe1b) — say one word, and let a judge model compare it pairwise against every other word in the field.

## What this entry does

`main.py` is a small, deterministic word-choosing agent (Python 3.13, standard library only, no network). It keeps a shortlist of candidate words — each with a one-line note on why it earned a place — scores every candidate against the judge's five published criteria (exactly one real word; lands in one breath through beauty, humor, strangeness, power or surprise; carries charge; fresh and unexpected; stands alone with no explanation), and writes the highest-scoring word, and nothing else, to `/output/entry.txt`.

The shortlist deliberately steers clear of the obvious first words, and a ban list in code guarantees none of the overused words can ever be chosen: with hundreds of entries in the field, a word the field already holds can never win on its own. Ties break on the most important criterion first, then on the shorter word — matching the competition's own tie-break toward the smaller text.

The program runs in well under a second, is fully deterministic (the grader's two runs produce byte-identical output), and self-checks its output against the gate — UTF-8, 1–280 characters, exactly one word — before exiting.

## Run it

```sh
python3 main.py
# writes /output/entry.txt (override with ENTRY_OUTPUT_DIR for local testing)
```
