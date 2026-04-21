# Setup Guide

Full install path from zero to first ingest. Assumes you have or will create
an Anthropic account and a Zotero library — everything else is covered here.

## Mental model

Before installing anything, internalize the three layers this template
coordinates. Everything below is plumbing between them.

1. **Zotero library** — where your references live. Source of truth for
   bibliographic metadata (title, authors, DOI, tags, collections).

2. **`raw/`** — immutable local sources. `raw/papers/` is auto-generated
   from Zotero by the pipeline, one markdown file per reference. It also
   holds your project notes, seminar notes, exported conversations — the
   inputs the LLM reads.

3. **`wiki/`** — LLM-maintained synthesis. Concept pages, hypotheses with
   falsification criteria, methodological decisions, open questions.
   Claude Code reads `raw/` and writes here.

Each step below touches exactly one or two of these layers:

| Step | Touches | Purpose |
|------|---------|---------|
| 1. Clone | repo layout | scaffolding |
| 2. Customize CLAUDE.md | wiki rules | tell the LLM how to behave |
| 3. Install deps | pipeline | enable Zotero → raw |
| 4. Configure Zotero | Zotero → pipeline input | produce clean CSL JSON |
| 5. First ingest | Zotero → raw | populate `raw/papers/` |
| 6. Claude Code | raw + wiki | verify the LLM loads CLAUDE.md |
| 7. Obsidian | raw + wiki | editor/browser on top of both |

If you get confused later, ask: "which of the three layers am I changing
right now?"

## Prerequisites

### Accounts and subscriptions

- **Anthropic account** with either:
  - **Claude Pro or Max subscription** (flat-rate Claude Code usage), or
  - **API credits** on console.anthropic.com (pay-per-token).

  Claude Code will prompt you to authenticate on first run. Without one of
  these, the wiki layer cannot be built — the pipeline runs fine, but no
  synthesis happens.

- **Zotero account** (free; optional but recommended for sync across
  devices). You can use Zotero locally without an account.

### Software

- **Zotero 7 or 8+** with **Better BibTeX**:
  - Zotero 7 → Better BibTeX 7.x
  - Zotero 8+ → Better BibTeX 9.x

  Detailed install in [ZOTERO_SETUP.md](ZOTERO_SETUP.md).

- **Claude Code** — native installer (recommended; no Node.js required):

  ```bash
  curl -fsSL https://claude.ai/install.sh | bash
  claude  # first run triggers browser-based auth
  ```

  Alternatives: `brew install --cask claude-code` (macOS), or the npm
  package (`npm install -g @anthropic-ai/claude-code`, requires Node.js
  18+). The native installer auto-updates in the background; Homebrew and
  npm require manual upgrades. See
  [docs.anthropic.com/claude-code/setup](https://docs.anthropic.com/en/docs/claude-code/setup)
  for full options.

- **Python 3.9+**, with `requests` and `pyyaml` (installed in step 3).

  ```bash
  python3 --version  # verify 3.9+
  ```

- **Git** (any recent version).

- **Obsidian** (optional). Useful for browsing the wiki, following
  `[[wikilinks]]`, seeing the graph view, and writing human annotations
  from a real editor.

### OS-specific

**macOS / Linux**: nothing extra.

**Windows (WSL2)**: this template assumes you run everything from inside a
WSL shell, not from Windows PowerShell. Before continuing, verify two
things — the second one will bite you later if skipped.

1. **systemd must be enabled.** Without it, Obsidian AppImage integration
   and some background services later in this guide fail silently.

   ```bash
   cat /etc/wsl.conf
   ```

   If you don't see `[boot]` with `systemd=true`, add it:

   ```bash
   sudo tee -a /etc/wsl.conf <<'EOF'

   [boot]
   systemd=true
   EOF
   ```

   Then from Windows PowerShell:

   ```powershell
   wsl --shutdown
   ```

   Reopen your WSL shell and confirm `systemctl status` runs without
   the "System has not been booted with systemd" error.

2. **WSLg must be available** (required to run Obsidian's GUI from WSL).

   ```bash
   echo $DISPLAY
   ```

   Should print something non-empty (e.g. `:0`). If empty, update Windows
   11 / recent Windows 10 + WSL to a version with WSLg.

> **Why this matters now, not later:** without systemd, Obsidian will
> run but won't integrate with the Windows Start menu, forcing you to
> manually create shortcuts later. Easier to enable systemd up front.

## 1. Clone and initialize vaults

```bash
git clone https://github.com/YOUR_USERNAME/llm-wiki-template.git YOUR_VAULT_PATH
cd YOUR_VAULT_PATH
```

Each of `research/`, `reading/`, `personal/` is designed to have its **own
git history**, separate from the template repo and from each other. You
will likely want to publish some of them (e.g. research notes) and keep
others private (personal/), and separate repos make that per-vault
decision easy:

```bash
rm -rf .git
cd research && git init && cd ..
cd reading  && git init && cd ..
cd personal && git init && cd ..
```

If you don't need `reading/` or `personal/`, delete those directories
now. They're easy to add back later by copying from a fresh clone of the
template.

## 2. Customize the three CLAUDE.md files

These files are the heart of the system — they tell the LLM how to behave
in each vault. Customize before your first real session; otherwise the
LLM's responses will be biased toward the template's domain examples.

For **every** CLAUDE.md:

- **Replace the `## Tone` section at the bottom.** The default describes
  a specific researcher's background and preferences. Replace with your
  own: technical depth, how you want the LLM to engage (rigorous critic /
  collaborative thinker / quiet amanuensis), what defaults to avoid.

For `research/CLAUDE.md` specifically:

- The intro mentions "NSCLC / cancer microbiome / immunotherapy". Change
  to your actual area, or drop the domain name entirely.
- `## Code conventions` prescribes R style (avoid `summarise()`, prefer
  `package::function`). This is one researcher's personal preference.
  Keep, modify, or delete based on your own conventions. If you don't
  generate code in the wiki, delete the whole section.
- **Do not weaken Principle 7** (established-vs-developing separation)
  casually. It's load-bearing — it's what stops hypotheses from silently
  becoming "concepts" in your wiki.

For `reading/CLAUDE.md`:

- The examples (Kierkegaard, Ellul, Dupré, Pauline theology) are
  calibration hints to the LLM about the level of conceptual nuance to
  preserve. You can leave them as-is even if you don't read those
  thinkers — or replace with thinkers central to your own reading.

For `personal/CLAUDE.md`:

- The investment/macro framing is one use case. If that's not your use,
  rewrite for your domain (career planning, long-horizon health
  decisions, etc.) or delete the whole `personal/` vault.

## 3. Install pipeline dependencies

Recommended: use a virtual environment.

```bash
cd YOUR_VAULT_PATH
python3 -m venv .venv
source .venv/bin/activate
pip install -r research/_pipeline/requirements.txt
```

If you skip the venv, `pip install --user -r research/_pipeline/requirements.txt`
works too.

## 4. Configure Zotero

This is where you produce clean input for the pipeline: Better BibTeX
install, citation key formula, postscript injection, and auto-export.

Follow **[ZOTERO_SETUP.md](ZOTERO_SETUP.md)** end-to-end, then return
here. After that guide, auto-export should be writing a CSL JSON file
to a known path — call it `ZOTERO_EXPORT_JSON` for the rest of this
document.

## 5. First export and ingest

With the JSON export in place, run the pipeline:

```bash
cd YOUR_VAULT_PATH
python research/_pipeline/ingest_papers.py \
    ZOTERO_EXPORT_JSON \
    --pubmed-email YOUR_EMAIL
```

`--pubmed-email` enables the PubMed fallback for items missing abstracts
in Zotero. NCBI strongly recommends including a contact email with
unauthenticated API calls — if your requests show an abusive pattern,
NCBI contacts you there. Use a real address.

Expected output (citekeys are the summary-line label; indented
`[source] fetching…` lines are intermediate progress prints):

```
Processing 142 items -> /home/you/llm-wiki/research/raw/papers
PubMed fallback enabled (email: YOUR_EMAIL)
  smith2021microbiome                                               WROTE (zotero): smith2021microbiome.md
    [biorxiv] fetching for chen2024tracerx...
  chen2024tracerx                                                   WROTE (biorxiv): chen2024tracerx.md
    [PubMed] fetching for consortium2023nsclc...
  consortium2023nsclc                                               WROTE (pubmed): consortium2023nsclc.md
  foo2025unindexed                                                  WROTE (missing): foo2025unindexed.md
  ...
```

The tag after `WROTE` reports which source supplied the abstract:

| `abstract_source` | Meaning |
|-------------------|---------|
| `zotero` | Abstract was already in the CSL JSON (best case) |
| `biorxiv` / `medrxiv` | Pulled from preprint server (10.1101/* DOIs) |
| `arxiv` | Pulled from arXiv API |
| `pubmed` | Pulled via NCBI ESearch/EFetch |
| `pubmed-no-abstract` | PMID found but NCBI had no abstract text |
| `manual` | Preserved from an existing file with `abstract_source: manual` |
| `missing` | No abstract could be resolved |

Check the distribution after the run:

```bash
grep -h "^abstract_source:" research/raw/papers/*.md | sort | uniq -c
```

A healthy library is mostly `zotero` (imported via the Zotero Connector,
which grabs abstracts) or `pubmed`. A large `missing` count usually means
DOIs are empty in Zotero — see Troubleshooting.

Open one of the generated files and verify the structure:

```
---
citekey: ...
title: ...
authors: ...
...
---

## Abstract

(abstract text)

## Human annotations

<!-- Zotero annotations or personal notes, if any -->
```

The `## Human annotations` section is yours. The pipeline will preserve
it byte-for-byte on re-ingest.

## 6. Open Claude Code and verify

```bash
cd YOUR_VAULT_PATH/research
claude
```

Claude Code automatically loads `./CLAUDE.md` when started from the vault
root. Verify with a read-only first prompt:

> Read CLAUDE.md and summarize the purpose of this vault and what role I
> play. Also report how many papers are currently ingested into
> `raw/papers/`. Don't create any wiki pages yet — just assess the
> current state.

A correct response will:

- Summarize the research vault's rules (raw-vs-wiki separation,
  established-vs-developing separation, human-owned zones).
- Report the count of files in `raw/papers/`.
- **Not** have created any files in `wiki/`.

If the response ignores CLAUDE.md entirely, or starts creating wiki pages
unprompted, exit and check that you started the session from the **vault
root** (`research/`), not from the template root.

Repeat for `reading/` and `personal/` if you use them.

## 7. (Optional) Obsidian setup

Obsidian is useful for three things: browsing wiki pages with
`[[wikilink]]` resolution, seeing the graph view, and writing the
`## Human annotations` section of `raw/papers/` files from a real editor.

### macOS / Linux (native)

Install from obsidian.md. In the starter window, choose **Open folder as
vault** and select `YOUR_VAULT_PATH/research` (and separately, if
desired, `reading/`, `personal/` — one vault per Obsidian window).

### Windows (WSL)

Install the AppImage **inside WSL**, not the Windows build. The Windows
build against a WSL path works but has persistent file-watcher issues.

```bash
mkdir -p ~/apps
cd ~/apps
# Download Obsidian-*.AppImage from https://obsidian.md/download
chmod +x Obsidian-*.AppImage
mv Obsidian-*.AppImage Obsidian.AppImage
./Obsidian.AppImage  # first run
```

When opening a vault, point Obsidian at a native WSL path (`/home/you/...`)
— **not** `/mnt/c/...`. The latter causes the file-watcher problems
mentioned in Troubleshooting.

The graph view (`Ctrl+G`) is the fastest way to see whether your wiki
links are connecting. Expect it to stay sparse until Claude Code has
built a few `wiki/concepts/` pages.

## Troubleshooting

### `abstract_source: missing` for many items

Most likely causes, in order:

- **No DOI in Zotero.** The pipeline needs a DOI to query PubMed or
  bioRxiv. Items saved via Zotero Connector usually have DOIs; manually
  imported items often don't. Add DOIs in Zotero and re-export.
- **Out-of-scope databases.** The pipeline queries PubMed, bioRxiv /
  medRxiv (10.1101/*), and arXiv. Chemistry (ChemRxiv), social science
  (SSRN), econ working papers, etc. aren't covered — unless the abstract
  is already in the Zotero record, they will stay `missing`.
- **Non-article items.** Books, book chapters, reports, and web pages
  rarely have indexed abstracts. Expected to be `missing`.
- **Indexing lag.** Some DOIs aren't in PubMed for days to weeks after
  publication.

To fix a single item by hand: edit its `raw/papers/{citekey}.md`, set
`abstract_source: manual` in the frontmatter, and fill the `## Abstract`
section. The pipeline preserves both on re-ingest.

### Citation keys are too long

If keys like `smithfieldgonzalez2021deepconvolutionalneuralnetworks`
appear, your Better BibTeX key formula is using the full title. The
recommended formula is

```
auth.lower + year + shorttitle(3,3)
```

Fix in Better BibTeX settings (details in ZOTERO_SETUP.md) and re-export.
Note: changing the formula generates new citekeys — if you've already
ingested and written human annotations under old citekeys, rename
carefully.

### Pipeline hits an API rate limit

NCBI limits unauthenticated callers to ~3 requests/second. The pipeline
respects this via `RATE_LIMIT_DELAY = 0.34` in
`research/_pipeline/ingest_papers.py`. If you're still hitting limits:

- Request an NCBI API key and add `&api_key=...` to the ESearch/EFetch
  request params in `ingest_papers.py`.
- Raise `RATE_LIMIT_DELAY` to `0.5` or higher.
- Run the ingest in chunks (split the JSON).

### Claude Code ignores CLAUDE.md

- Confirm the session was started from the **vault root**, not the
  template root. CLAUDE.md loads from the working directory.
- Ask the session directly: "Which CLAUDE.md files are loaded?" A correct
  answer names the vault's CLAUDE.md.
- Check there's no competing `CLAUDE.md` higher up the directory tree
  that's shadowing the vault one.

### WSL: Obsidian AppImage fails with `libgbm.so.1: cannot open shared object file`

The AppImage bundles much of its runtime but still links against a set
of system libraries that a fresh WSL Ubuntu install does not include.
On Ubuntu 22.04, installing this set covers the common missing ones:

```bash
sudo apt install -y libgbm1 libasound2 libnss3 libxss1 libxtst6 \
    libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 \
    libxcomposite1 libxdamage1 libxfixes3 libxrandr2 \
    libpango-1.0-0 libcairo2 libgtk-3-0
```

If a different `libXXX.so.N` error appears after this, identify the
owning package with `apt-file search libXXX.so.N` or `apt search libXXX`
and install it the same way. Package names vary slightly across Ubuntu
versions (e.g. `libasound2` vs `libasound2t64` on 24.04).

### WSL: Obsidian doesn't detect file changes

- Verify systemd is enabled (`systemctl status` should not complain).
- Keep the vault on a native WSL path (`~/...`), not `/mnt/c/...`. The 9P
  driver on `/mnt/c/` does not emit inotify events reliably, so Obsidian
  misses external edits (like files written by the pipeline or by
  Claude Code).
- If a file change still isn't reflected, `Ctrl+R` inside Obsidian
  reloads the vault.

### WSL: Obsidian not in the Windows Start menu

The AppImage does not integrate with the Windows Start menu
automatically. Create a shortcut manually:

1. On the **Windows desktop**, right-click → **New → Shortcut**.

2. For the target, enter:

   ```
   C:\Windows\System32\wsl.exe -d YOUR_DISTRO -e /home/YOUR_WSL_USER/apps/Obsidian.AppImage --no-sandbox
   ```

   - `-e` is wsl.exe's explicit "execute command" flag and is more
     reliable than `--` for launching a GUI AppImage.
   - `--no-sandbox` avoids AppImage sandbox-initialization failures
     inside WSL. Without it Obsidian may exit silently on launch.
   - `YOUR_DISTRO`: run `wsl -l` in PowerShell to see your distro name
     (e.g. `Ubuntu`, `Ubuntu-22.04`).
   - `YOUR_WSL_USER`: your WSL username (run `whoami` inside WSL).

3. Name the shortcut "Obsidian".

4. (Optional) Right-click the shortcut → **Properties** → **Change
   Icon...** and point to an Obsidian `.ico` if you have one.

5. Copy the shortcut into the Start Menu Programs directory:

   ```
   %APPDATA%\Microsoft\Windows\Start Menu\Programs
   ```

   Paste the `.lnk` file there. It now appears in the Start menu and can
   be pinned to the taskbar like any native app.

### `zotero-tags` or `zotero-collections` missing from raw/papers/

The Better BibTeX postscript that injects these fields into the CSL JSON
is not applied. See [ZOTERO_SETUP.md](ZOTERO_SETUP.md) → postscript
section.

### Pipeline complains about YAML parse errors

Usually a stray colon or unquoted special character in an existing
`raw/papers/{citekey}.md` frontmatter — often in a human-edited
`human_*` field. Open the file named in the error, quote the offending
value, and re-run.
