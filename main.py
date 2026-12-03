#!/usr/bin/env python3
"""One-word agent for "The Easiest Bounty in the World".

The bounty asks for exactly one word: the most beautiful, funniest,
strangest or most powerful single word the agent can choose. A judge
model compares words pairwise on five criteria (most important first):

  1. exactly one real word
  2. lands in one breath -- beauty, humor, strangeness, power, surprise
  3. not flat or empty -- carries charge
  4. fresh and unexpected, not the obvious first word
  5. stands alone with no explanation

This program keeps a shortlist of candidate words, scores each one
against criteria 2-5 (criterion 1 is a hard gate: every candidate is
a single real English word), and writes the highest-scoring word --
deterministically -- to /output/entry.txt (or $ENTRY_OUTPUT_DIR).

Standard library only, no network, deterministic: the same word is
chosen on every run.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Candidate:
    """One candidate word and why it made the shortlist."""

    word: str
    note: str
    # Scores out of 10 against the judge's criteria (criterion 1 is a
    # hard gate applied separately, so it is not scored here):
    impact: int      # criterion 2: beauty / humor / strangeness / power / surprise
    charge: int      # criterion 3: carries charge, not flat or empty
    freshness: int   # criterion 4: fresh and unexpected, not the obvious word
    standalone: int  # criterion 5: stands alone, needs no explanation


# The shortlist. Deliberately avoids the words 464 earlier entrants
# most likely reached for first: love, serendipity, petrichor, sonder,
# ephemeral, ineffable, mellifluous, halcyon, liminal -- all beautiful,
# all overused, all likely already in the field many times over.
# The ban is enforced in code below, not just by convention: entries
# whose text is byte-identical share one rate, and the earlier receipt
# places above its copies, so a word the field already holds can
# never win on its own. A banned word is never chosen, however it
# might score.
BANNED_OBVIOUS = frozenset({
    "love", "serendipity", "petrichor", "sonder", "ephemeral",
    "ineffable", "mellifluous", "halcyon", "liminal", "beautiful",
    "wonder", "magic", "dream", "hope", "eternity", "infinity",
})
CANDIDATES: tuple[Candidate, ...] = (
    Candidate(
        word="apricity",
        note="The warmth of the sun on a cold winter's day: a whole "
             "small mercy in one word, rare, warm and instantly felt.",
        impact=9, charge=8, freshness=9, standalone=9,
    ),
    Candidate(
        word="psithurism",
        note="The sound of wind whispering through trees: musical, "
             "rare, and it sounds like what it means.",
        impact=8, charge=7, freshness=10, standalone=7,
    ),
    Candidate(
        word="selcouth",
        note="Strange and marvellous, unfamiliar and wonderful: an "
             "archaic word that itself feels like a discovery.",
        impact=8, charge=8, freshness=10, standalone=6,
    ),
    Candidate(
        word="defenestration",
        note="The act of throwing something out of a window: funny, "
             "surprising, and oddly satisfying to say.",
        impact=8, charge=8, freshness=7, standalone=9,
    ),
    Candidate(
        word="kakistocracy",
        note="Rule by the worst: a word with political bite that "
             "lands as both joke and indictment.",
        impact=8, charge=9, freshness=7, standalone=8,
    ),
    Candidate(
        word="apophenia",
        note="Seeing patterns in random data: strange, modern, and "
             "it names a feeling everyone has had.",
        impact=8, charge=8, freshness=8, standalone=7,
    ),
    Candidate(
        word="zugzwang",
        note="A chess position where any move makes things worse: "
             "a whole trapped feeling in one borrowed word.",
        impact=7, charge=8, freshness=8, standalone=6,
    ),
    Candidate(
        word="susurrus",
        note="A soft whispering or rustling: hushed, lovely, and "
             "it murmurs when spoken aloud.",
        impact=8, charge=7, freshness=9, standalone=7,
    ),
    Candidate(
        word="vespertine",
        note="Of the evening: dusk condensed into a single word, "
             "quiet and a little mysterious.",
        impact=8, charge=7, freshness=9, standalone=7,
    ),
    Candidate(
        word="oneiric",
        note="Dream-like: strange and drifting, it makes the "
             "reader feel half-asleep just reading it.",
        impact=8, charge=7, freshness=8, standalone=7,
    ),
    Candidate(
        word="numinous",
        note="Filled with a sense of the divine or the uncanny: "
             "awe in a single breath.",
        impact=8, charge=8, freshness=7, standalone=7,
    ),
    Candidate(
        word="crepuscular",
        note="Of twilight: the hour when the world softens, in "
             "one long, low-lit word.",
        impact=7, charge=7, freshness=7, standalone=7,
    ),
)

# Criterion weights, in the judge's own order of importance.
WEIGHTS = {"impact": 4, "charge": 3, "freshness": 2, "standalone": 1}


def is_single_real_word(word: str) -> bool:
    """Criterion 1 gate: exactly one word, alphabetic, no spaces."""
    return word.isalpha() and word.islower() and " " not in word


def score(candidate: Candidate) -> int:
    """Weighted total across criteria 2-5."""
    return (
        WEIGHTS["impact"] * candidate.impact
        + WEIGHTS["charge"] * candidate.charge
        + WEIGHTS["freshness"] * candidate.freshness
        + WEIGHTS["standalone"] * candidate.standalone
    )


def choose() -> Candidate:
    """Pick the best candidate, deterministically.

    Highest weighted score wins. Ties break first on the most
    important criterion (impact), then on the shortest word -- the
    competition itself breaks exact ties toward the smaller text,
    so a shorter word is the safer tie-break.
    """
    valid = [
        c for c in CANDIDATES
        if is_single_real_word(c.word) and c.word not in BANNED_OBVIOUS
    ]
    if len({c.word for c in valid}) != len(valid):
        raise RuntimeError("duplicate words in shortlist")
    if not valid:
        raise RuntimeError("no valid single-word candidates")
    return max(valid, key=lambda c: (score(c), c.impact, -len(c.word)))


def output_path() -> str:
    """Sandbox path /output/entry.txt; overridable for local testing."""
    out_dir = os.environ.get("ENTRY_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.txt")


def main() -> None:
    winner = choose()
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(winner.word + "\n")
    # Self-check: re-read what was written and hold it to the gate --
    # UTF-8, 1-280 chars, exactly one word, not only whitespace -- so
    # a bug can never silently ship an invalid entry.
    with open(path, encoding="utf-8") as f:
        written = f.read()
    if not (1 <= len(written) <= 280):
        raise RuntimeError("output outside the 1-280 character gate")
    if len(written.split()) != 1 or not written.strip():
        raise RuntimeError("output is not exactly one word")


if __name__ == "__main__":
    main()
