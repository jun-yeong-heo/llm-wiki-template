<!--
Template for wiki/hypotheses/*.md pages.

A hypothesis page records a developing proposition — something you
are working out, not yet established. The append-only Observations
log is the heart of the page: it makes the evolution of your
confidence legible to future-you.

When creating a new hypothesis page, ask Claude Code something like:
"Create wiki/hypotheses/my-topic.md following
examples/hypothesis-template.md."

Paper citekeys below are fictional.
-->

# Soil microbial diversity predicts drought tolerance in cereal crops

<!--
Title = short declarative statement of the hypothesis. Avoid
question form — questions belong in wiki/questions/.
-->

<!--
Proposition: one or two sentences stating the hypothesis precisely
enough that a reader can imagine evidence for or against.
Falsifiable in principle. Avoid hedging words ("may", "could")
that obscure what is being claimed.
-->

## Proposition

Cereal crops grown in soil with higher microbial alpha-diversity
show smaller yield losses under drought stress than crops in
lower-diversity soil, after controlling for soil texture and
organic matter.

<!--
Proposed mechanism: the causal model being proposed, in plain
prose. Name the inputs, the outputs, and the mediating steps.
If competing mechanisms are in mind, list them — the page should
be honest about what's speculative.
-->

## Proposed mechanism

Diverse soil microbial communities include more taxa capable of
facilitating plant water uptake under stress (e.g. mycorrhizal fungi
with drought-adapted phenotypes, osmolyte-producing rhizobacteria).
Under drought, a diverse community is likelier to contain some
combination of taxa whose functions match the stress — an insurance
hypothesis applied to plant–microbe mutualism.

<!--
What would support this: observations that, if found, would
strengthen the hypothesis. Be concrete — "field studies showing X"
beats "more evidence".
-->

## What would support this

- Field trials across ≥3 cereal species where alpha-diversity
  (16S + ITS) is measured pre-drought, and yield loss correlates
  negatively with diversity after covariate adjustment.
- Reciprocal soil-transplant experiments where moving high-diversity
  soil onto sensitive cultivars reduces drought-induced yield loss.
- Identification of specific diversity components (e.g. mycorrhizal
  richness) that drive the effect.

<!--
What would falsify this: observations that, if found, would weaken
the hypothesis up to and including falsification. Distinct from
"absence of support" — these are active counter-evidence.
-->

## What would falsify this

- Field studies where the correlation disappears or reverses after
  controlling for total microbial biomass (suggesting the effect is
  biomass, not diversity).
- Reciprocal transplants showing no diversity effect on drought
  response.
- Mechanistic studies showing a single keystone taxon accounts for
  most drought tolerance, with broader diversity offering no
  additional benefit.

<!--
Related papers: wiki/papers/{citekey} pages cited in support or
opposition. Keep current — when a new paper is ingested that bears
on the hypothesis, add it here and log an Observation.
-->

## Related papers

- `wiki/papers/kumar2024SoilMicrobialDiversity.md`
- `wiki/papers/hassan2023WheatDroughtRhizosphere.md`
- `wiki/papers/liu2025MycorrhizalWheatDrought.md`

<!--
Observations: append-only dated log. First entry MUST be tagged
`origination` with a citation to the source
([conv: ...], [note: ...], or [paper: citekey]). Subsequent entries
are tagged `strengthening`, `weakening`, or `ambiguous`. Never
rewrite past entries — new evidence is always a new dated entry.
-->

## Observations

- **[2026-01-14] origination** — Hypothesis formed during reading
  of [paper: kumar2024SoilMicrobialDiversity] combined with a
  conversation on insurance hypotheses in ecology
  ([conv: 2026-01-14-insurance-hypothesis]).

- **[2026-02-22] strengthening** —
  [paper: hassan2023WheatDroughtRhizosphere] reports wheat yield
  loss under drought correlates negatively with 16S Shannon
  diversity (r = −0.41, p < 0.01, n = 84 field plots), with the
  effect persisting after adjustment for soil texture.

- **[2026-03-08] ambiguous** —
  [paper: liu2025MycorrhizalWheatDrought] finds mycorrhizal
  *richness* predicts drought tolerance but bacterial diversity
  does not, in a greenhouse study. Suggests the effect may be
  specific to fungal guilds, narrowing the hypothesis rather than
  supporting it in its current form.

<!--
Status values: developing | parked | promoted-to-concept | falsified.
A change of status is itself a significant event — document the
reason in the most recent Observations entry before updating Status.
-->

## Status

developing
