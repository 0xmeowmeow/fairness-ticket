# Fairness Ticket 2026

The code and data behind <https://meow-meow.io/fairness-ticket/>: a ranking of Australian federal politicians on one rule.

> Does this person move the system toward treating men's and women's lives as equally worth protecting, through a process both can trust?

Everything served on that site under `/fairness-ticket/` is in this repository, unchanged. Nothing is hidden and nothing is generated anywhere else.

## How the ranking is made

Each party gets a score from 0 to 10 on six dimensions. Each dimension has a weight. A party's score is the weighted average. A person's score is their party's score plus a personal adjustment.

| Dimension | Weight |
|---|---|
| Push toward equal value of lives | 3 |
| One standard for both sexes | 3 |
| Men in crisis: help as help | 2 |
| Fair process | 2 |
| Power answerable to citizens | 2 |
| Conduct integrity | 1 |

The scores are judgments from the evidence cited on the page. They were drafted by an AI model (Claude) and accepted or corrected by the author. The page says where that process leaned, and that it has not been independently calibrated.

All the numbers are in [`data.json`](data.json). To see how a different set of weights or scores changes the order, use <https://meow-meow.io/fairness-ticket/try/>.

## What is here

| Path | What it is |
|---|---|
| `index.html` | The current ranking, with its evidence, limits, glossary and sources |
| `v1/`, `v2/`, ... | Every earlier published version, exactly as it was |
| `changes/` | The change record: what changed between versions, why, and what was said at each step |
| `try/` | Change the weights and scores yourself |
| `data.json` | The scores, weights and adjustments as data |
| `submit/index.php` | The form for sending evidence, corrections or challenges |
| `decisions/` | Decisions on submissions |
| `decisions-data.json` | The decisions as data |
| `build-changes.py` | Generates everything except `index.html` and the archived versions |

## Checking it

- **The ranking follows from the data.** `build-changes.py` reads the party scores out of `index.html`, applies the weights, and stops with an error if the result does not match the published order.
- **The change record follows from the pages.** The differences between versions are computed from the archived pages themselves, not written by hand. The reasons and the quoted remarks are in the script, where they can be read.
- **This repository records changes from 30 November 2026 onward.** Its earlier history was reset on that date when the author withdrew some material. The published versions of the ranking and the change record are unaffected.

To rebuild: `python3 build-changes.py` (Python 3, no packages needed).

## Submissions

The form saves each submission to a file one level above the public folder and emails a copy to the author. Nothing sent through it is published automatically. Submissions themselves are private and are not in this repository; the decisions are.

To suggest a change, use the form at <https://meow-meow.io/fairness-ticket/submit/>, so that it goes through the same public decision process as everything else.

## Reuse

No licence has been chosen yet, which means the usual copyright rules apply. If you want to reuse the method, the data or the code, ask through the form.
