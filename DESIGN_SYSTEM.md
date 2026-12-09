# DESIGN_SYSTEM (v4, 9 Dec 2026)

Source of truth: `pipeline/design.py` (CSS3, sidebar, SHELL_JS). Owner direction: premium SaaS dashboard in the style of Keitoto studio's work.

- **Shell**: fixed left sidebar (grouped navigation with line icons, active item tinted green), sticky top bar with global search (⌘K) that opens a results panel, theme switch and a green "Ask the Law" button. On mobile the sidebar opens from a menu button.
- **Themes**: light by default (warm paper `#f7f6f3`, white panels, hairlines `#e6e3dd`); dark charcoal theme via the sun button, remembered in the browser.
- **Colour**: primary green `#007345` (owner's choice) for the mark, links and data everywhere, with a chart ramp `#007345 / #4f9b7b / #9ac8b4 / #d7eadf`; dark theme uses `#5fbf94`; black buttons; muted oxblood, ochre and sage only for priority levels; slate and plum as secondary chart series. No gradients, glows or saturated colours.
- **Headings and figures**: Source Serif; interface text in Inter.
- **Type**: Inter for the interface (tabular numbers), Source Serif only for statute wording.
- **Components**: KPI tiles in plain panels, panels with titles and one-line subtitles, column and donut charts drawn as SVG from real data, thin solid bars, dense tables with right-aligned numbers, status pills with dots, priority tags, segmented tabs, dashed empty states.
- **Rules**: every chart shows real counts from the corpus; nothing decorative or invented.

## Mobile (own experience, not a squeezed desktop)
- App bar: monogram seal and stacked wordmark, one search button.
- Bottom tab bar within thumb reach: Overview, Laws, Findings, Ask, More. "More" opens a bottom sheet with every other section and the theme switch.
- Search opens full screen with large results and a Cancel button.
- Headline figures, tools and chips scroll sideways with snapping; panels go edge to edge with larger type.
- Provision pages: full-width statute text in a larger serif, and a floating previous/next bar above the tab bar.

## Logo (9 Dec 2026)
- **Mark**: an N whose final stroke rises past the cap height as a tick (the law, checked), drawn as one filled shape with serif-style contrast (thin stems, heavy diagonal). It sits in a hairline frame left open at the top right, where the tick breaks out. Path in `design.MARK_PATH`.
- **Wordmark**: "NIGERIA / LAW CHECK" in Cormorant Garamond 600, uppercase, letter-spacing 0.17–0.18em, stacked.
- **App icon and favicon**: white mark on a `#007345` rounded square (`assets/icon.svg`).


## v4 (9 December 2026, owner direction)
- Dark is the default; light remains available from the theme button.
- Surfaces are glass: translucent panels with backdrop blur, a hairline edge and soft layered shadows instead of plain borders. The page background carries a faint green ambient light and a dot grid so the glass reads.
- Custom duotone icon set (`ICON` in `pipeline/design.py`): a soft filled shape under a fine stroke.
- Motion: content fades up on load; bars, columns, donut segments and timelines draw in; KPI figures count up; everything is switched off under `prefers-reduced-motion`.
- Charts are clickable: decade columns open the laws of that decade, donut segments open the matching list, issue bars open the issue page.
- Timelines: a lifeline strip (commencement, consolidation, amendments, replacement, with news volume behind it) above a vertical event list.

- Headline type is Geist (semibold, tight tracking) throughout; Instrument Serif is retired. Statute text stays in Newsreader.
