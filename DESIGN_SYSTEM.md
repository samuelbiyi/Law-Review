# DESIGN_SYSTEM (v4, 9 Dec 2026)

Source of truth: `pipeline/design.py` (CSS3, sidebar, SHELL_JS). Owner direction: premium SaaS dashboard in the style of Keitoto studio's work.

- **Shell**: fixed left sidebar (grouped navigation with line icons, active item tinted green), sticky top bar with global search (⌘K) that opens a results panel, theme switch and a green "Ask the Law" button. On mobile the sidebar opens from a menu button.
- **Themes**: light by default (warm paper `#f7f6f3`, white panels, hairlines `#e6e3dd`); dark charcoal theme via the sun button, remembered in the browser.
- **Colour**: deep Nigerian green `#0e4a33` (a darker, quieter take on the flag green #008751) for the mark, links and data, with a green ramp `#0e4a33 / #3d7a5e / #93b8a5 / #d6e6dd` for charts; black buttons; muted oxblood, ochre and sage only for priority levels; slate and plum as secondary chart series. No gradients, glows or saturated colours.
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
