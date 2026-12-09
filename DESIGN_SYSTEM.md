# DESIGN_SYSTEM (v2, 9 Dec 2026)

Source of truth: `pipeline/design.py`. Direction set by the owner: clean and quiet, at least the level of america.gov.

- **Type**: Inter (variable, self-hosted, 48 KB) for everything in the interface; Source Serif 4 (self-hosted) only for the wording of laws. Large headlines with tight tracking; no uppercase labels.
- **Colour**: white background, near-black ink `#0b0c0e`, greys for secondary text and hairlines, forest green `#1b5e3b` for the mark, links and positive states; amber and red only for priority levels.
- **Mark**: green rounded square with a white tick, beside "Nigeria Law Check" in Inter 600. Also used as the favicon.
- **Layout**: search-first homepage (headline, one large search box, suggestion chips), then three entry cards, a short varied list of what needs fixing, tool cards, subjects as chips, a quiet row of figures. Generous white space; 1180 px max width.
- **Components**: rounded cards with hairline borders and line icons in a soft green tile; finding rows with title, status dot and a small "Priority n" tag; statute text in a soft grey panel in serif; pill tabs; dark pill buttons.
- **Statuses**: a coloured dot plus plain words (grey Machine-detected, green Machine cross-checked, amber Disputed, red Creates an offence).
- **Performance**: two font files, one stylesheet, no frameworks; search index loads on first keystroke.
