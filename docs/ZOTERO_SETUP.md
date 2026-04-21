# Zotero + Better BibTeX Setup

This guide produces the input file the ingest pipeline consumes: a Better
CSL JSON export of your Zotero library with `zotero-uri`, `zotero-tags`,
and `zotero-collections` injected via a Better BibTeX postscript.
Auto-export keeps the file fresh.

This is a one-time setup. After completion, the pipeline re-reads the
generated JSON whenever you want `raw/papers/` to reflect Zotero
changes.

## 1. Install Better BibTeX

Pick the version matching your Zotero:

- **Zotero 7** → Better BibTeX **7.x**
- **Zotero 8+** → Better BibTeX **9.x**

Install procedure:

1. Download the `.xpi` from
   [retorque.re/zotero-better-bibtex/installation](https://retorque.re/zotero-better-bibtex/installation/).
   Right-click the link and **Save link as…** — clicking it directly
   may cause the browser to open the XML instead of saving it.
2. In Zotero, open **Tools → Add-ons** (Zotero 7) or **Tools → Plugins**
   (Zotero 8+).
3. Click the gear icon → **Install Add-on from File…** and choose the
   downloaded `.xpi`.
4. Restart Zotero when prompted.

Verify by opening **Edit → Settings → Better BibTeX** — a full settings
panel should appear.

## 2. Configure the citation key formula

The pipeline names `raw/papers/{citekey}.md` using Better BibTeX's
citation key, so a stable, concise formula matters.

Go to **Edit → Settings → Better BibTeX → Citation keys** and set the
formula:

```
auth.lower + year + shorttitle(3,3)
```

**What `shorttitle(N, M)` actually does:** take the first `N`
significant words of the title and capitalize the first letter of the
first `M` of them. It does **not** truncate to `M` characters — that
is a common misreading.

Example, for a paper titled *"Deep Learning for Cancer Genomics
Prediction"*:

- `shorttitle(3,3)` → `DeepLearningCancer`
- First author Smith, year 2024 → final key `smith2024DeepLearningCancer`

### On-conflict behavior

In the same panel:

- **On conflict**: set to **postfixed**. When two items generate the
  same base key, BBT appends `a`, `b`, `c`, … to disambiguate. This
  causes existing keys to grow a suffix when a new conflicting item is
  added — expected behavior.
- **Keep keys unique**: **within each library** (default).

### Regenerating keys after a formula change

Changing the formula on an already-populated library regenerates every
citation key. If you've already ingested papers under the old formula,
the next pipeline run writes to the **new** citekeys and leaves
`raw/papers/{oldcitekey}.md` files orphaned. Delete or rename them
manually — the pipeline doesn't track renames.

**Important:** The pipeline's human-annotation preservation logic
matches files by filename (citekey). A formula change creates new
filenames, so any `## Human annotations` content or `human_*`
frontmatter fields in the old files will **not** automatically migrate.
Before changing the formula on a populated library, back up the old
`raw/papers/` or manually migrate annotations to the new files.

## 3. Install the postscript

Better CSL JSON by default omits Zotero URIs, tags, and collections.
The pipeline expects these. A postscript injects them into each
reference before BBT writes the JSON.

Paste this into **Edit → Settings → Better BibTeX → Export →
Postscript**:

```javascript
if (Translator.BetterCSL) {
  reference['zotero-uri'] = "zotero://select/library/items/" + item.key;
  if (item.tags && item.tags.length > 0) {
    reference['zotero-tags'] = item.tags.map(t => t.tag);
  }
  if (item.collections && item.collections.length > 0) {
    reference['zotero-collections'] = item.collections;
  }
}
```

### What each field does

- `Translator.BetterCSL` — guard so the block runs only on Better CSL
  JSON exports, not on other BBT export formats (BibTeX, etc.).
- `reference` — the CSL JSON output object BBT is about to emit for
  the current item. Mutating it adds or overrides fields in the JSON.
- `zotero-uri` — a `zotero://select/library/items/{key}` protocol URL
  that jumps to the item in the Zotero desktop app. The pipeline stores
  this in frontmatter so you can click back to the source from
  `raw/papers/{citekey}.md`.
- `item.tags` — a list of `{tag, type}` objects (the `type`
  distinguishes manual from automatic tags). We only need the string,
  hence `.map(t => t.tag)`.
- `item.collections` — a list of **collection IDs** (internal
  identifiers), not human-readable collection names.
  **Limitation:** the postscript API doesn't expose a clean way to
  resolve IDs to names, so `zotero_collections` in the pipeline output
  is IDs. Good enough to group related items; not good for labeling.

### Apply the postscript (cache reset required)

BBT caches export output per item. Adding a postscript does **not**
invalidate that cache — previously exported items keep emitting the
pre-postscript JSON until you force a reset. This is the most common
first-time pitfall.

1. In **Edit → Settings → Better BibTeX → Export**, click **Reset
   cache on next start**.
2. Quit Zotero fully and relaunch.
3. Wait for the auto-export to re-run (or trigger it manually — see
   Troubleshooting).

Verify: open the exported JSON and confirm the first item has a
`zotero-uri` field, plus `zotero-tags` / `zotero-collections` when
applicable.

## 4. Set up auto-export

You want a single JSON file that refreshes whenever the library changes.

1. In the Zotero main window, right-click **My Library** in the left
   sidebar → **Export Library…**
   **Not** *Export Items*, which only exports the current selection.
2. **Format**: **Better CSL JSON**.
3. Check **Keep updated**.
4. Choose the output path — see the next section.

After saving, the export appears as an active entry in
**Edit → Settings → Better BibTeX → Automatic Export** with a status
indicator showing it's been scheduled or already completed.

### Storage location by OS

#### macOS / Linux

Save directly inside the vault:

```
YOUR_VAULT_PATH/research/_zotero_export_cache/full-library.json
```

Create the directory first if it doesn't exist:

```bash
mkdir -p YOUR_VAULT_PATH/research/_zotero_export_cache
```

No symlink needed.

#### Windows (WSL)

Zotero runs on Windows, not inside WSL. Writing to a WSL path
(`\\wsl$\...`) from the Windows side works in principle, but behavior
depends on WSL's current state (running / stopped / suspended) and the
Windows/WSL versions involved. Writing to a native Windows path and
exposing it to WSL via a symlink is consistently reliable across all
WSL states.

1. In the Zotero export dialog, save to:

   ```
   C:\Users\YOUR_USER\Documents\zotero-auto-export\full-library.json
   ```

2. Inside WSL, create the cache directory and symlink:

   ```bash
   mkdir -p ~/llm-wiki/research/_zotero_export_cache
   ln -s "/mnt/c/Users/YOUR_USER/Documents/zotero-auto-export/full-library.json" \
         ~/llm-wiki/research/_zotero_export_cache/full-library.json
   ```

3. Verify:

   ```bash
   readlink ~/llm-wiki/research/_zotero_export_cache/full-library.json
   # should print the /mnt/c/... target
   ```

The pipeline reads the WSL path like any native file; Zotero writes to
the Windows path regardless of WSL state. Robust across WSL shutdowns
and distro restarts.

## 5. Filter unwanted auto-tags

Some Zotero plugins attach automatic tags that carry no semantic value
for the wiki — e.g. a Notion-sync plugin that adds a `notion` tag to
every item it touches. The pipeline strips these before writing
frontmatter via a constant near the top of
`research/_pipeline/ingest_papers.py`:

```python
FILTERED_TAGS = {
    "notion",        # Notero plugin auto-tag
}
```

If you use other auto-taggers, add their tag names:

```python
FILTERED_TAGS = {
    "notion",
    "some-other-auto-tag",
}
```

Matching is **case-sensitive** on purpose — avoid accidentally
stripping legitimate tags that only differ in case.

### Caveat: underscore-prefixed tags

Better BibTeX does **not** automatically filter tags whose names start
with `_` (e.g. `_unread`, `_to-reread`), even though some Zotero
workflows treat leading-underscore tags as private/internal. They
appear in the CSL JSON and end up in `zotero_tags` unless explicitly
filtered. Add them to `FILTERED_TAGS` the same way.

## Troubleshooting

### Postscript appears not to apply (`zotero-uri` / `zotero-tags` missing from JSON)

Cause is almost always BBT's per-item export cache serving
pre-postscript output. Fix:

1. **Edit → Settings → Better BibTeX → Export** → **Reset cache on
   next start**.
2. Quit Zotero fully and relaunch.
3. Wait for the auto-export to re-run, or trigger it manually (see
   next entry).

If fields are still missing: confirm the postscript text was actually
saved. Reopen the Export settings panel — the postscript should still
be there. If it's empty or truncated, paste it again and check that
BBT shows no validation error. Some BBT versions require clicking away
from the text area (or restarting Zotero) to persist the change.

### Auto-export status shows `Failed` or doesn't trigger

1. Open **Edit → Settings → Better BibTeX → Automatic Export**.
2. Check the **Status** column for your export entry.
3. `Failed` usually means one of:
   - Target directory doesn't exist (create it).
   - Permission denied on the target path.
   - Path typo in the export configuration.
   - Target filesystem unreachable (e.g. `\\wsl$\...` when WSL is
     down — use the Windows-path-plus-symlink pattern from section 4).
4. To trigger an export manually, select the entry → **Export now**
   button. Watch for errors in the Zotero status bar.
5. **WSL users** — verify the symlink still resolves:

   ```bash
   readlink ~/llm-wiki/research/_zotero_export_cache/full-library.json
   ls -l /mnt/c/Users/YOUR_USER/Documents/zotero-auto-export/
   ```

### Citation key conflicts / keys changing unexpectedly

Short formulas (`auth.lower + year + shorttitle(3,3)`) can collide when
two items share first-author-surname, year, and the first three
significant title words. BBT's **On conflict** setting decides who gets
the changed key:

- **postfixed** (recommended): appends `a`, `b`, `c`, … to disambiguate.
  Both items end up with valid but slightly different keys.
- **pinned**: a manually-pinned key wins; the other item's key changes
  instead. Useful when a particular citekey is referenced in external
  documents you control.

When a key changes *after* a paper has already been ingested, the old
`raw/papers/{oldkey}.md` becomes an orphan — the pipeline creates a new
file under the new key but doesn't rename the old one. Handle it
manually: diff the citekey list in the latest JSON against filenames in
`raw/papers/`, then delete or rename the orphans.

If collisions happen frequently in your library, lengthen the formula
(e.g. `shorttitle(4,4)`) to reduce base-key overlap.

### `zotero-tags` appears as `{tag, type}` objects instead of strings

The postscript's `.map(t => t.tag)` line didn't execute. Either the
postscript wasn't applied (see the first troubleshooting entry) or the
code was edited into a form that breaks the map. Double-check the code
matches section 3 exactly.
