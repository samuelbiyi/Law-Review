# DESIGN_SYSTEM (v3, 9 Dec 2026)

Source of truth: `pipeline/design.py` (CSS3, sidebar, SHELL_JS). Owner direction: premium SaaS dashboard in the style of Keitoto studio's work.

- **Shell**: fixed left sidebar (grouped navigation with line icons, active item tinted green), sticky top bar with global search (⌘K) that opens a results panel, theme switch and a green "Ask the Law" button. On mobile the sidebar opens from a menu button.
- **Themes**: dark by default (`#0a0c0f` background, `#111419` panels, hairline `#1f252d` borders); light theme via the sun button, remembered in the browser.
- **Colour**: emerald accent `#34d399` (dark) / `#0f8f5f` (light); blue and violet only as chart series; amber and red only for priority.
- **Type**: Inter for the interface (tabular numbers), Source Serif only for statute wording.
- **Components**: KPI tiles with a soft radial glow, panels with titles and one-line subtitles, column and donut charts drawn as SVG from real data, gradient bars, dense tables with right-aligned numbers, status pills with dots, priority tags, segmented tabs, dashed empty states.
- **Rules**: every chart shows real counts from the corpus; nothing decorative or invented.
