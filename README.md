# LLM Wiki for Research

A personal knowledge management system for biomedical researchers using Zotero, 
built on [Andrej Karpathy's LLM Wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).

Instead of retrieving from raw documents at query time (RAG), an LLM agent 
incrementally compiles your Zotero library into a structured, cross-linked 
markdown wiki. Unlike a typical reference manager, this wiki tracks not just 
what you've read, but also your developing hypotheses, methodological 
decisions, open questions, and evolving research stance.

## Who is this for

This template is designed for:

- Researchers whose primary workflow involves Zotero as a reference manager
- Biomedical / life sciences fields where papers are indexed in PubMed
  (the pipeline's metadata fallback uses PubMed, bioRxiv, and arXiv APIs)
- People who want an AI-queryable second-brain over their own literature, 
  not just a tagged bibliography

It's not designed to replace Zotero, Obsidian, or your current workflow. 
It sits on top of them, adding a layer where an LLM agent (Claude Code 
in our setup) reads your library and helps you synthesize, critique, 
and extend your own thinking.

## What this repo contains

A template for a **three-vault structure**:

- `research/` — Zotero-derived references + active project work + your 
  developing hypotheses, methods, questions, and methodological stance
- `reading/` — non-research intellectual reading (philosophy, theology, 
  books), organized by thinker rather than by paper
- `personal/` — long-term personal theses and append-only decision records

Each vault has its own `CLAUDE.md` that defines the operating rules for 
the LLM agent. These are the heart of the system — the rest is plumbing.

Pipeline scripts (`research/_pipeline/`) convert Zotero exports into 
structured markdown files with rich frontmatter, filling in missing 
abstracts from PubMed, bioRxiv, and arXiv as needed.

## Concept in one minute

Three layers, inspired by Karpathy:

1. **Raw** (`raw/`) — immutable source documents. For research, these 
   are per-paper markdown files auto-generated from Zotero with 
   abstracts and metadata. Also raw conversations, notes, and project 
   materials. The pipeline owns generation; you own human annotations.

2. **Wiki** (`wiki/`) — LLM-maintained synthesis. Concept pages that 
   integrate across papers, your hypotheses with falsification criteria, 
   methodological decision logs, open questions. The LLM writes this 
   layer; you curate and direct.

3. **Schema** (`CLAUDE.md`) — the operating manual for the LLM agent. 
   Defines what goes where, ingest workflows, query workflows, and the 
   principles that keep the wiki from devolving into silent drift.

The critical design principle: **established knowledge** (`wiki/concepts/`) 
and **your developing thought** (`wiki/hypotheses/`, `wiki/methods/`, 
`wiki/questions/`) are strictly separated. Content never silently 
migrates from the latter to the former.

## Prerequisites

- **[Zotero 7](https://www.zotero.org/download/)** with 
  **[Better BibTeX](https://retorque.re/zotero-better-bibtex/)** plugin
- **[Claude Code](https://www.anthropic.com/claude-code)** (requires 
  Anthropic account — Pro/Max subscription or API credits)
- **Python 3.9+** with `requests` and `pyyaml` (see `research/_pipeline/requirements.txt`)
- **[Obsidian](https://obsidian.md/)** (optional but recommended for 
  browsing and annotation)
- A command-line environment (macOS/Linux native, or WSL2 on Windows)

If you currently keep references in plain notes rather than Zotero, 
the setup is much easier if you import them into Zotero first. Zotero 
is the most robust open citation tool and has browser extensions 
(Zotero Connector) that make saving from the web painless.

## Quick start

```bash
# 1. Clone this repo
git clone https://github.com/jun-yeong-heo/llm-wiki.git ~/llm-wiki
cd ~/llm-wiki

# 2. Each vault is its own git repo (separate histories).
#    Re-initialize if you want clean histories per vault.
cd research && git init && cd ..
cd reading && git init && cd ..
cd personal && git init && cd ..

# 3. Customize the three CLAUDE.md files to your domain.
#    These are templates written for a cancer microbiome / NSCLC 
#    researcher — you'll want to adjust the "Tone" section and 
#    any domain-specific principles.

# 4. Install pipeline dependencies
pip install -r research/_pipeline/requirements.txt

# 5. Set up Zotero + Better BibTeX (see docs/ZOTERO_SETUP.md)

# 6. Export your Zotero library as Better CSL JSON

# 7. Run the ingest pipeline
python research/_pipeline/ingest_papers.py \
    path/to/your/zotero-export.json \
    --pubmed-email your@email.com

# 8. Open a Claude Code session from research/ and start querying
cd research
claude
```

For detailed setup instructions see [docs/SETUP.md](docs/SETUP.md).

For Zotero and Better BibTeX configuration see 
[docs/ZOTERO_SETUP.md](docs/ZOTERO_SETUP.md).

For day-to-day usage patterns see [docs/USAGE.md](docs/USAGE.md).

## Example wiki pages

These are not real research content — they illustrate the required
sections and conventions. **All paper citations in `examples/` are
fictional and exist only to illustrate structure.** When you create
your first actual page, ask Claude Code to follow the examples.

- `examples/hypothesis-template.md` — structure for `wiki/hypotheses/`
- `examples/method-template.md` — structure for `wiki/methods/`
- `examples/question-template.md` — structure for `wiki/questions/`
- `examples/concept-template.md` — structure for `wiki/concepts/`
- `examples/paper-template.md` — structure for `wiki/papers/` 
  (usually auto-generated by Claude Code on ingest, but template 
  shown for reference)

## Customization

The three `CLAUDE.md` files are written for a specific research domain 
(cancer microbiome, NSCLC, immunotherapy) with a specific methodological 
leaning (Bayesian, compositional data analysis). You should:

1. Update the **Tone** section of each CLAUDE.md to match your domain 
   and preferences.
2. Adjust or remove domain-specific conventions (e.g., the R code 
   conventions mention `summarise()` avoidance, which reflects one 
   personal preference).
3. Consider whether the `reading/` and `personal/` vaults fit your 
   intellectual life. Some people won't want `personal/` (investment / 
   macro tracking); others might want to add a fourth vault for 
   specific long-running projects.

The pipeline itself (`research/_pipeline/ingest_papers.py`) is largely 
domain-agnostic. The main thing you might want to extend is the 
abstract fallback chain — currently PubMed, bioRxiv, arXiv — if you 
work in a field with different preprint servers or databases.

## Why this over NotebookLM / ChatGPT file upload / plain RAG?

These tools re-discover knowledge on every query. Ask them the same 
question twice with one new source in between, and they redo the 
whole retrieval. Nothing compounds.

The LLM Wiki pattern inverts this: the LLM compiles knowledge once 
(at ingest time), maintains it incrementally, and queries against 
the compiled wiki thereafter. The cross-references are already there, 
the contradictions have already been flagged, the synthesis already 
reflects everything you've read.

It also gives you something subtle but important: your library becomes 
**inspectable**. You can read the wiki yourself, check where a claim 
comes from, notice when a paper has been over- or under-weighted in 
synthesis, and intervene. RAG systems treat retrieval as a black box.

## Known limitations

- **Silent drift of summarized content**: If the pipeline summarizes 
  a paper and the summary subtly misrepresents the original (dropped 
  numbers, flattened conditions), and you later query only the wiki, 
  you won't notice. The `CLAUDE.md` files mitigate this with 
  principles (cite everything, preserve quantitative specifics, 
  separate papers from concepts) but drift remains a real risk.
  
- **Scale**: Pure `index.md` based scoping works well up to a few 
  hundred papers. Beyond ~1000 wiki pages you likely want to add a 
  proper search layer (e.g., [qmd](https://github.com/tobi/qmd)).

- **Preprint tracking**: The pipeline identifies bioRxiv preprints 
  that were later published and records the published DOI, but 
  doesn't automatically upgrade metadata when that happens. You'll 
  want to periodically re-ingest preprints whose `published_as` 
  field is populated.

- **Single-user assumption**: This design assumes one person's 
  mental model and research program. Multi-user / team wikis are a 
  different problem.

## Acknowledgments

- [Andrej Karpathy's original LLM Wiki gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) 
  (April 2026) — the core pattern and the reason this exists.
- [Better BibTeX for Zotero](https://retorque.re/zotero-better-bibtex/) — 
  makes structured metadata export from Zotero actually work.
- The Zotero project — the most robust open-source citation manager.

## License

MIT. See [LICENSE](LICENSE).

This is a template. Your wiki content, your research, your synthesis — 
those are yours, and this template makes no claim over them.
