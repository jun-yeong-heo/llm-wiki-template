# Day-to-day Usage

Once setup is complete, the template is a set of conventions more than a
piece of software. This document describes how the pieces are meant to
work together — the rhythms, the shape of a good session, and the
habits that keep the wiki from drifting. Treat it as a starting
orientation, not a prescription.

## The basic loop

The template runs on three overlapping cadences. Each has its own
purpose and its own reason for being the frequency it is — too often
and the overhead eats the benefit, too rare and things get stale.

**Continuous — whenever you encounter a paper.** Save to Zotero via
the browser connector, PDF drag-and-drop, or manual entry.
Auto-export refreshes the JSON file within seconds. Nothing in the
vault itself changes yet; the backlog accumulates harmlessly.

**Weekly — pipeline run + short Claude Code session.** Run the ingest
pipeline to populate `raw/papers/` with the week's new items, then
open a short Claude Code session with a single focused question
about what the new material implies for an active hypothesis or
project. Resist the urge to re-process the whole library — the new
material is what matters.

Daily is too high a cognitive tax (pipeline + session overhead eats
the time saved). Monthly is long enough that you forget why you
saved a particular paper.

**Monthly — lint + structural review.** Ask Claude Code to run its
`lint` workflow. This surfaces stale hypotheses, orphaned paper
pages, concept claims whose cited papers no longer support them,
and similar drift. Also a good moment to skim `wiki/log.md` and
ask whether the wiki is growing in directions you care about — or
bloating with low-signal ingests.

Monthly is short enough that drift is tractable, long enough that
the lint finds real issues rather than noise.

**Quarterly — stance / theses review.** Reread `wiki/stance/`
(research) and `wiki/theses/` (personal). Ask: do I still hold
these positions, or have they quietly decayed into habit? This is
when "promoted to concept" decisions (Principle 7 in
`research/CLAUDE.md`) and large structural changes — splitting
overgrown concept pages, retiring resolved questions, archiving
finished projects — become natural.

Shorter than a quarter shows too much noise; longer and you hold
outdated positions out of inertia.

## The shape of a typical session

A Claude Code session is most productive with a single focused
question and an explicit endpoint. Sessions past ~30 minutes tend to
get shallower, not deeper — context drifts, responses turn
summary-shaped rather than synthesis-shaped. The pattern that works:

1. **Open with a constraint.** Name both the scope (`wiki/concepts/X`
   or `raw/papers/`) and the question. Without a stated scope, the LLM
   defaults to a broader sweep — useful for exploration, but not when
   you want a sharp answer to a specific question. Example: "Looking
   at `wiki/concepts/topic-Y/`, what does the library say about
   causal evidence for claim X?" — not "Tell me about topic Y."
2. **Explore iteratively, going deeper not broader.** Some threads
   will go nowhere — close them explicitly rather than letting them
   blur into the next question.
3. **Close by deciding where the result goes.** Most useful sessions
   generate something worth preserving. Ask the LLM to write it to
   the right place in `wiki/`, or copy the transcript to
   `raw/conversations/YYYY-MM-DD-topic.md` if the reasoning isn't yet
   ready to synthesize.

If a topic genuinely needs more than 30 minutes, split it into two
sessions with a clear handoff between them (a `raw/conversations/`
file, or a `wiki/questions/` entry that the next session picks up).

**Unsaved sessions evaporate.** Claude Code does not automatically
write transcripts to `raw/conversations/`. If a session produced
reasoning worth seeing again, ask it to export the conversation or
copy it manually before closing the session. A surprising amount of
good work is lost this way.

## Common query patterns

Three broad categories cover most queries. Knowing which category
you're in helps scope the prompt.

### Library scan — what's in my library and its shape

Questions about the library itself, independent of any specific
intellectual project. Low synthesis, high retrieval. Useful early in
a session to calibrate what's there, or right after a large ingest as
a sanity check.

- "How many papers did I add in the last three months, and what are
  the dominant topics?"
- "Roughly how many papers in the library touch topic X?"
- "Are any papers in the library relevant to the code repository I'm
  working on right now?"

### Hypothesis development — sharpening your own thinking

Using the library as a sounding board for an idea you're forming.
These are the sessions where the wiki earns its keep.

- "Here is an idea. Does it hold up? Does my library support or
  challenge it? Save the result as a new page in `wiki/hypotheses/`."
- "For this hypothesis, is there any evidence in the library that
  would weaken or falsify it?"
- "What are the strongest competing hypotheses on this question, and
  which of them does my library actually support?"

The pattern is: externalize a half-formed idea, let the LLM
stress-test it against the library, decide explicitly what to keep.
If the LLM agrees too readily, push back or add a standing instruction
for rigorous critique — an agreeable LLM is a useless one here.

### Gap detection — what you don't know you're missing

Probing the negative space around the library. Harder than the other
two, because the LLM has to reason about what *isn't* there.

- "Does my library have the major recent reviews on topic X? If not,
  what should I be reading?"
- "I think there's a missing-link paper in this line of reasoning.
  What kind of paper would it be? Candidates?"
- "Is my library biased toward one viewpoint on this question? Is
  there an opposing position I haven't imported?"

Gap-detection responses should always be treated as suggestions, not
facts. The LLM can hallucinate specific titles and authors. Verify
any concrete citation through Zotero, PubMed, or the source directly
before importing.

## Creating your first wiki page

Most pages should be created by Claude Code in response to a prompt,
not written by hand. Two examples show the shape.

### Your first hypothesis

Suppose you've noticed a possible pattern — "X seems to co-occur with
Y, maybe because of mechanism Z" — and want to record it as a
developing hypothesis.

Prompt:

> I want to record a new hypothesis: X is associated with Y,
> plausibly because of mechanism Z. Create
> `wiki/hypotheses/x-y-association.md` following the required
> structure in `CLAUDE.md`. The `origination` entry should cite this
> conversation. (Or, if the idea originated elsewhere:
> `raw/notes/some-note.md`.) Don't search the library yet — I just
> want the page scaffolded.

The LLM creates the page with the required sections (Proposition,
Proposed mechanism, What would support this, What would falsify this,
Related papers, Observations, Status), and the first Observations
entry is tagged `origination` with the source you named.

What matters next is what *doesn't* happen. The LLM will not promote
this to `wiki/concepts/` on its own, even if evidence accumulates —
Principle 7 explicitly requires human trigger. Every new piece of
evidence, supporting or weakening, is appended as a new dated
Observations entry. Past entries are never rewritten. Over months,
the page becomes a readable history of how your confidence in the
hypothesis actually moved — not a clean narrative invented after the
fact.

### Your first methods decision

Methodological choices — tool A or tool B, threshold α or β,
paradigm P or Q — should become `wiki/methods/` pages so future-you
doesn't redo the same evaluation from scratch.

Prompt:

> I'm deciding between Tool A and Tool B for task T. Create
> `wiki/methods/a-vs-b-for-t.md` as an in-progress decision page.
> I'll add criteria and observations over the next few days;
> eventually I'll make the call and ask you to mark it final.

The resulting page will hold:

- The decision being made, framed as a question.
- Criteria used to evaluate.
- Running notes on tests performed, references consulted,
  tradeoffs observed.
- Eventually, a dated Decision with rationale and the alternatives
  considered.
- A Revisit trigger — conditions under which you'd reopen the
  decision.

The value of these pages is cumulative. A year later, when someone
(or future-you) asks why A over B, the page answers. Without it,
you rely on memory, which by then has probably invented a clean
narrative that wasn't there at the time.

## Annotating from Obsidian

Obsidian is convenient for reading and annotating. The risk is that
it makes every file feel equally editable, when different zones in
fact have different ownership. A few rules keep this clean:

1. **In `raw/papers/*.md`, only edit inside the `## Human
   annotations` section.** The frontmatter and `## Abstract` are
   pipeline-managed; a re-ingest may regenerate them. Anything you
   write outside `## Human annotations` can be silently overwritten.

2. **In frontmatter, only add fields prefixed `human_`** (e.g.
   `human_rating`, `human_reading_status`, `human_tags`). These are
   preserved across re-ingest. Other fields belong to the pipeline.

3. **Avoid editing `wiki/` pages directly; prompt Claude Code
   instead.** The structural rules in `CLAUDE.md` (Observations are
   append-only, Concepts cite specific papers, Hypotheses never
   silently become Concepts) are enforced by the LLM during edits.
   Manual edits can quietly violate these rules, and violations
   compound — later sessions see the edited state as precedent.

4. **Exception for trivial fixes.** A typo, a broken link, an obvious
   factual correction — fix it directly and move on. When in doubt,
   append a one-line entry to `wiki/log.md` noting what changed so a
   future lint pass can verify nothing else was violated.

The self-discipline required is small but real. Most drift in a
system like this comes not from the LLM hallucinating, but from the
human bypassing the rules because a direct edit feels faster.

## Periodic maintenance

### Weekly — re-ingest

After a week's worth of Zotero additions:

```bash
cd YOUR_VAULT_PATH
python research/_pipeline/ingest_papers.py \
    research/_zotero_export_cache/full-library.json \
    --pubmed-email YOUR_EMAIL
```

New items produce `WROTE` lines; already-ingested items produce
`SKIP (exists: ...)`. Use `--overwrite` sparingly. It regenerates
frontmatter and re-resolves abstracts for items whose
`abstract_source` isn't `manual` (human zones are still preserved).
The main cost is processing time — the bigger risk is accidentally
blowing away a manual correction if you meant to set
`abstract_source: manual` but forgot. Safer: run without
`--overwrite` for routine weekly ingests; only use it after a
pipeline change you want reflected library-wide.

### Monthly — lint

From the vault root, in Claude Code:

> Run the lint workflow.

This activates the `Lint workflow` section of the vault's `CLAUDE.md`.
A good response names specific files rather than offering generic
observations — for example:

- Hypotheses missing an `origination` Observation entry, or lacking
  required sections.
- Hypotheses whose `## Status` disagrees with recent Observations
  (status `developing`, but the last four Observations are tagged
  `weakening`).
- Concepts pages with claims whose cited `wiki/papers/` pages don't
  actually say what the claim states.
- Orphan `wiki/papers/` pages not referenced from any concept,
  hypothesis, or project.
- Questions pages open for many months with no recent touches —
  candidates for archiving or promotion to active hypotheses.

The LLM reports; it does not auto-fix. You decide which items to
address (often via a follow-up prompt: "Fix items 1, 3, and 5 from
the lint report") and which to dismiss as acceptable.

### Quarterly — stance / theses review

Reread `research/wiki/stance/` and, if used, `personal/wiki/theses/`.
These pages evolve slowly by design, so re-reading them whole every
few months is the way to catch silent drift. If I encountered this
stance page fresh today, would I still write it this way? If not,
update explicitly — don't leave a stale position standing.

Also a good time to skim `wiki/log.md` across the quarter and notice
which questions recurred, which hypotheses accumulated evidence, which
concepts got touched repeatedly. These patterns often reveal what
your actual research program is, as opposed to what you tell yourself
it is.

## Growing the wiki

### Hypothesis → concept promotion

Principle 7 of `research/CLAUDE.md` is the most load-bearing rule in
the system: a hypothesis never silently becomes a concept. Promotion
is an explicit event, and the LLM will not do it unprompted. Signals
that promotion might be warranted:

- Falsification conditions have not been met, and Observations have
  accumulated in a consistent direction.
- At least three independent sources converge on the same conclusion.
- You have actively looked for disconfirming evidence and not found
  compelling cases.
- **You**, not the LLM, have decided this is now established knowledge
  rather than developing thought.

When all four are true, prompt explicitly: "Promote hypothesis X to a
concept page. Set the hypothesis's status to `promoted-to-concept`
and link the two pages." The LLM writes the concept page with
citations, updates the hypothesis page's status, and logs the
promotion in `wiki/log.md`.

When in doubt, don't promote. An over-promoted concept pollutes
future queries ("the library says X is established") in ways that are
hard to reverse.

### Splitting an overgrown concept page

A `wiki/concepts/` page that has grown past ~30 cited papers and
covers 3 or more distinct sub-topics is a candidate for splitting.
Symptoms:

- Queries about the concept return scattered-feeling responses.
- The page's section headers have started mirroring what ought to be
  separate concept pages.
- You find yourself linking to specific anchors inside the page
  rather than the page as a whole.

Prompt: "Look at `wiki/concepts/X.md`. Propose a split into 2–3
daughter pages with clear scope for each, and list which paragraphs
of the current page move to which daughter." Review the proposal
before executing — splitting a concept page is effectively a
refactor, and the LLM should not execute it unilaterally.

### When to add full-text search (qmd)

Pure index-based scoping — every query starts from `wiki/index.md`
and drills into relevant pages — works up to a few hundred wiki
pages. Signals that you've outgrown it:

- The vault has roughly 1000 or more wiki pages.
- A session's initial "scope the question" step visibly takes several
  seconds because the LLM is scanning many index entries.
- Full-text search ("which page mentions this specific phrase?") has
  become a routine operation rather than a rare one.

At that point, consider adding [qmd](https://github.com/tobi/qmd),
a local CLI combining BM25 full-text search, vector semantic search,
and LLM re-ranking. qmd provides retrieval; it does not replace the
LLM's synthesis layer. The two compose naturally: qmd narrows the
candidate set, the LLM synthesizes across the narrowed set. Don't
add qmd preemptively — the complexity isn't worth it before scale
actually demands it.

---

USAGE is a living document. The specific cadences, session shapes,
and prompts above are a starting point based on one researcher's
practice; your own rhythm will look different. After two or three
weeks of real use, rewrite this document to match how you actually
work. The template's version is a scaffold, not a spec.
