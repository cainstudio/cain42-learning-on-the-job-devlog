# CAIN-42 development log, 16 December 2026: learning on the job

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

This is an internal study. External verification of CAIN-42: [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review, 165 checks across 100 repositories) · [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of the frozen KSR-81R engine; run output not public yet). Neither covered this study.

> **Development results only.** One or two seeds per setting, no frozen plan, no significance tests. Designs were changed after looking at results. Nothing here is a confirmed claim.

**CAIN's program search solved more tasks when it learned, from programs it had already found, which operations to try first. Feeding its own improved finds back in, the recursive loop, did not clearly beat learning from a solver that never improves.**

## Learning on the job
CAIN works through 300 program-finding tasks and updates itself every 25, using only its own finished work. Learning needs no extra searches. Every version gets the same limit per task. Tasks are chains of text or grid operations that share hidden building blocks; in "layered" worlds, some blocks are made of smaller ones.

Tasks solved, out of 300 per column (`lik.py`, `lik2.py`):

| Version | Text, seed 1 | Text layered, seed 1 | Grids, seed 1 | Grids layered, seed 1 | Text, seed 2 | Text layered, seed 2 |
|---|---|---|---|---|---|---|
| Never learns | 22.3% | 22.0% | 40.3% | 36.3% | 30.3% | 30.0% |
| **Learns what to try first** | 29.0% | 32.0% | 56.0% | 43.0% | 56.0% | 48.0% |
| Also builds its own functions | 26.0% | 31.7% | 54.0% | 32.7% | 48.0% | 37.0% |
| Same, but learns from the non-learning solver's finds | 26.3% | 35.7% | 53.0% | 41.0% | 54.7% | 43.3% |
| Taught with the true programs | 58.0% | 42.7% | 57.7% | 57.7% | 60.7% | 47.3% |

What we take from this, as hypotheses to test:
- **Learning what to try first helped in all six columns.**
- **The recursive loop did not help.** Row 3 learns from its own improving finds and row 4 does not. Row 4 was ahead in five of six columns.
- **Building its own functions did not help on top** of learning what to try first. The version without functions led in all six.
- **There is often room left.** True programs teach much better in some settings (58% against 26-29% on text, seed 1), so the quality of CAIN's own finds may be the bottleneck.
- **Fixes for learning from its own finds did not help** (see the final pilot below).

### Final pilot (added later on 16 December)
The pilot was stopped after 11 of 30 planned worlds to free the server. Averages over complete worlds, all development:

| Version | Shared structure, 8 worlds | Nothing shared, 3 worlds |
|---|---|---|
| Never learns | 35.7% | 46.4% |
| **Learns what to try first** | **51.8%** | 47.4% |
| Also builds its own functions | 45.8% | 44.6% |
| Same, but learns from the non-learning solver's finds | 50.3% | 51.7% |
| Own finds, hard finds count more | 41.6% | 41.4% |
| Own finds, half the budget on unlearned search | 43.1% | 43.8% |
| Own finds, hard finds count more, half the budget unlearned, old failures retried | 43.1% | 46.0% |
| Taught with the true programs | 57.6% | 55.9% |

Learning what to try first was ahead of never learning in all 8 worlds with shared structure. The last three "own finds" rows also build functions; retries used extra operations. Other variants are in `onjob/results/lik2_final_summary.txt`.

### How we got there
1. **V13's learning, taken apart** (`run.py`, `pilot1`): the algebraic laws CAIN discovers for itself took solved tasks from 9.5% to 38.5% on text and from 20.5% to 43.0% on grids, for about 2,500 operations. V13's learned function library cost about 39,000 more. It helped on grids (55.0%) and hurt on text (29.0%).
2. **Functions slow the search down** (`online2.py`, `pilot2`): each added function taxes every later search in V13's engine. A learned library doubled success on the hardest grid tasks and lost as much on easier ones.
3. **Counting that cost** (`online3.py`, `pilot3`) stopped most of the damage, but then almost no functions were admitted. Where tasks share nothing (text, one seed), the gain was about 1 point, as it should be.
4. **A search ordered by learned likelihood** (`lik.py`) gave the table above.

## META-1: can CAIN evolve its own learning rule?
We screened changes to the seven settings of [SEQREC-1](https://github.com/cainstudio/cain42-seqrec-1-self-training)'s learning rule, using only its practice data.

| Rule | Runs | Mean score (right minus wrong) | Beat the human-set rule on the same seed |
|---|---|---|---|
| Human-set rule | 16 | 201.5 (seed spread 14.1) | - |
| Small mutations of it | 15 | 193.9 | 4 of 15 |
| Random rules | 16 | 149.9 | 2 of 16 |

**No sign of useful room above the human rule**, so we stopped after 47 of 48 runs and did not run the evolution step (`evolve.py`).

## Limits
- The task worlds are synthetic and were built to contain shared structure. Gains here say little about natural tasks.
- Programs are single chains of one-argument operations. The operations come from V13's engine.
- About 4-25% of tasks got a program that fits the four examples but fails the hidden ones. CAIN cannot see this while learning.
- Some world draws were too poor to give 300 distinct tasks; the generator then redraws. One early layered run was stopped and discarded for this reason.

## Check it
```
python3 -B verify.py          # file hashes and published tables, seconds
python3 -B onjob/recheck.py   # regenerates the tasks and replays every program behind the main table, several minutes
```
The replay uses the same operation definitions as the study, so it is not an independent implementation.

## Next
[ONJOB-1](https://github.com/cainstudio/cain42-onjob-1-learning-study) tests learning what to try first, and the recursive loop, on 20 fresh seeds and a new domain. Its plan was published before any of those seeds ran.
