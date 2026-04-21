<!--
Template for wiki/methods/*.md pages.

A methods page tracks a methodological decision, in progress or
after the fact. The purpose is that one year from now, a future
version of you (or a collaborator) can see why a particular tool,
threshold, or paradigm was chosen — without reconstructing the
reasoning from memory.

Create: "Create wiki/methods/my-decision.md following
examples/method-template.md."
-->

# BM25 vs dense retrieval for literature search in a personal KB

<!--
Title = short, neutral framing of the choice. Avoid baking a
preferred answer into the title.
-->

<!--
Question: one or two sentences stating exactly what is being
decided. Phrase as a choice or a comparison, not as an open
problem.
-->

## Question

For retrieval over a personal research wiki of ~2,000 markdown
pages (concept, hypothesis, and paper pages), should the retrieval
layer be BM25, a dense embedding model, or a hybrid? Retrieved
sets feed an LLM synthesis step, so retrieval quality is judged by
downstream synthesis — not by retrieval metrics alone.

<!--
Criteria: the dimensions you are evaluating on. List them before
the evaluation, so the evaluation isn't retrofitted to justify a
pre-chosen answer.
-->

## Criteria

- Recall of relevant pages on exact-term and synonym queries.
- Latency on a single-user laptop (target: <2s per query).
- Offline operability (no external API dependency).
- Ease of maintenance as the wiki grows.
- Compatibility with the re-ranking step in the existing pipeline.

<!--
Running notes: dated entries capturing what you actually did —
experiments, references consulted, surprising findings, tentative
impressions. Dates distinguish "I thought this in week 1" from
"I still think this in week 6".
-->

## Running notes

- **[2026-02-05]** Baseline BM25 (tantivy) on the current
  1,100-page wiki: median query latency 40ms, reasonable recall on
  keyword queries but misses obvious semantic matches (e.g.
  "immune evasion" → "tumor immunoediting").
- **[2026-02-12]** Prototyped dense retrieval with
  bge-small-en-v1.5 (~130M params, CPU). Latency 350ms warm,
  1.2s cold. Better semantic recall but weaker on exact-term
  queries like specific citekeys.
- **[2026-02-20]** Read the qmd README — hybrid BM25 + dense +
  LLM re-rank. Design principle: retrieval should be forgiving;
  re-ranking is where precision comes from.
- **[2026-03-01]** Hybrid prototype (BM25 + dense, naive score
  sum): better on mixed queries, but tuning the score weights
  feels fragile without a held-out query set.

<!--
Alternatives considered: other options that were on the table and
why they were ruled out (or kept alive). This is what makes the
page useful a year later — without it, later readers assume you
never considered the alternative.
-->

## Alternatives considered

- **Pure dense retrieval.** Kept partial: citekey-style queries
  underperform, and the wiki's reader often knows part of the
  exact string they want.
- **Grep / ripgrep.** Fast and reliable for exact matches, but
  offers zero support for semantic queries — a regression from
  the current workflow, not a solution.
- **Adopt qmd wholesale.** Still on the table; revisit once the
  wiki crosses 2,000 pages.

<!--
Decision: fill only when a decision is actually made. Required
fields: the choice, the rationale, and the date. If the decision
is still open, leave a placeholder and mark it clearly.
-->

## Decision

*Not yet finalized.* Leaning toward hybrid (BM25 + dense), but
want to run one more comparison on a held-out query set before
committing.

<!--
Revisit trigger: specific conditions under which this decision
should be reopened. Without these, the decision silently ossifies.
-->

## Revisit trigger

- Wiki exceeds 2,000 pages (scale may shift the tradeoff).
- A locally-runnable re-ranker becomes available that changes the
  hybrid vs. pure-dense calculus.
- Query latency on the chosen approach exceeds 2s median.
