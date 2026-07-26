# Knowledge Structure

The agent grounds answers on markdown files in `knowledge_base/`. In production
you would replace these with an export or connector to your real sources.

## Current sample files
| File | Purpose |
|---|---|
| `approved_software_catalogue.md` | Source of truth for approval + licensing status |
| `software_request_process.md` | ServiceNow request steps, prerequisites, turnaround |
| `product_comparisons.md` | Neutral product comparison guidance |

## Authoring guidelines
- One topic per section. Use `##` headings; the splitter respects markdown.
- State status explicitly: Approved / Approved (limited) / Under review / Not approved.
- Include a "Last confirmed" date so the currency guardrail has a reference.
- Never include real project names, client names, or ticket numbers.
- Name files clearly — the filename becomes the citation title
  (e.g., `approved_software_catalogue.md` -> "Approved Software Catalogue").

## Re-indexing
After editing any KB file:
```bash
python -m app.build_index
```
The index is written to `app/index/` (git-ignored, rebuildable).

## Priority / ordering
Prefer the catalogue for approval/licensing status, the process file for
how-to-request, and comparisons for product trade-offs. Keep the catalogue authoritative.
