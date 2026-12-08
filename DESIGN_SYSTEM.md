# DESIGN_SYSTEM (v1)

Source of truth: CSS in `pipeline/build_site.py`.

- **Colour**: ivory background `#faf8f3`, paper `#fffdf8`, charcoal ink `#1c1f22`, forest green accent `#1f5a44` (links, marks, statute rule only), amber `#a6660f` and red `#a2392b` reserved for risk levels. Dark mode mirrors these.
- **Type**: editorial serif (Iowan/Palatino/Charter/Georgia system stack, no web-font download) for headings, statute text and figures; system sans for interface; monospace for citations.
- **Wordmark**: green § followed by "Nigeria Law Check" in serif.
- **Components**: rule-topped sections (2px ink rule), finding rows (priority square + serif headline + status pill), statute block (paper, green left rule), status pills (Machine-detected grey, Machine cross-checked green, Disputed amber, Offence red), honest empty state (grey left rule).
- **Statuses**: wording fixed by SCORING_METHODOLOGY.md.
- **Performance**: no web fonts, no frameworks, one CSS file, search index loaded only on first keystroke. Built for low-end Android and slow connections.
- **Accessibility**: skip link, visible focus, semantic headings, en-GB, colour never the only signal (pills carry text).
