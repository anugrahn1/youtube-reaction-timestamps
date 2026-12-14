---
name: YouTube Reaction Timestamps
description: A chapter-style workspace for finding songs in album reactions.
colors:
  canvas: "#f5f7fa"
  surface: "#ffffff"
  ink: "#172334"
  muted: "#4b5c71"
  line: "#d8e0e9"
  input-line: "#78899c"
  primary: "#2154b5"
  on-primary: "#ffffff"
  primary-hover: "#194492"
  primary-tint: "#edf3ff"
  selection: "#d7e5ff"
  player: "#131b28"
  dark-canvas: "#111822"
  dark-surface: "#1a2533"
  dark-ink: "#edf3fa"
  dark-muted: "#aab9cb"
  dark-line: "#344559"
  dark-input-line: "#72859d"
  dark-primary: "#9dbbff"
  dark-on-primary: "#112643"
  dark-primary-hover: "#bdd0ff"
  dark-primary-tint: "#283d5b"
  dark-selection: "#405d89"
  dark-player: "#0e151f"
typography:
  display:
    fontFamily: "'DM Sans', system-ui, sans-serif"
    fontSize: "clamp(2rem, 4vw, 2.625rem)"
    fontWeight: 700
    lineHeight: 1.12
    letterSpacing: "-0.035em"
  panel-title:
    fontFamily: "'DM Sans', system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.025em"
  guide-title:
    fontFamily: "'DM Sans', system-ui, sans-serif"
    fontSize: "1.1875rem"
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: "-0.022em"
  body:
    fontFamily: "'DM Sans', system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  track-title:
    fontFamily: "'DM Sans', system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 600
    lineHeight: 1.5
  label:
    fontFamily: "'DM Sans', system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 650
    lineHeight: 1.5
  timestamp:
    fontFamily: "ui-monospace, 'SF Mono', Consolas, monospace"
    fontSize: "0.875rem"
    fontWeight: 650
    lineHeight: 1.5
rounded:
  cover: "6px"
  control: "8px"
  panel: "12px"
spacing:
  row: "12px"
  panel: "20px"
  workspace: "28px"
  gutter: "clamp(16px, 4vw, 48px)"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "8px 14px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
  button-primary-disabled:
    backgroundColor: "{colors.line}"
    textColor: "{colors.muted}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "8px 14px"
    height: "44px"
  button-secondary-hover:
    backgroundColor: "{colors.primary-tint}"
    textColor: "{colors.primary}"
  button-panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "6px 10px"
    height: "36px"
  input-url:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.control}"
    padding: "8px 13px"
    height: "44px"
  navigation-link:
    textColor: "{colors.muted}"
    rounded: "{rounded.control}"
    padding: "6px 10px"
    height: "40px"
  navigation-link-current:
    backgroundColor: "{colors.primary-tint}"
    textColor: "{colors.primary}"
  theme-toggle:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "6px 10px"
    height: "36px"
  theme-toggle-pressed:
    backgroundColor: "{colors.primary-tint}"
    textColor: "{colors.primary}"
  workspace-panel:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.panel}"
  album-cover-fallback:
    backgroundColor: "{colors.primary-tint}"
    textColor: "{colors.primary}"
    rounded: "{rounded.cover}"
    size: "48px"
  track-row:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    padding: "9px 20px"
    height: "48px"
    width: "100%"
  track-row-hover:
    backgroundColor: "{colors.primary-tint}"
  track-row-jumped:
    backgroundColor: "{colors.primary-tint}"
  status-message:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "8px 12px"
---

# Design System: YouTube Reaction Timestamps

<!-- impeccable:design-map -->
Name: YouTube Reaction Timestamps
Colors: primary: primary #2154b5; neutral: canvas #f5f7fa; primary: primary-hover #194492; primary: primary-tint #edf3ff; primary: selection #d7e5ff; primary: dark-primary #9dbbff (+18 more in the sidecar)
Fonts: DM Sans (display, panel-title, guide-title, body, track-title, label); ui-monospace (timestamp)
Type sizes: display clamp(2rem, 4vw, 2.625rem), panel-title 1.25rem, guide-title 1.1875rem, body 1rem, track-title 0.9375rem, label 0.875rem, timestamp 0.875rem
Spacing: row 12px, panel 20px, workspace 28px, gutter clamp(16px, 4vw, 48px)
Radius: cover 6px, control 8px, panel 12px
Rules:
- The Blue Cue Rule. Use action blue for primary controls, timecodes, and focus, and use its tint for the row or navigation surface behind them.
- The Timecode Column Rule. Keep the timecode on one line and let the song title wrap.
Don't:
- Don't add drop shadows to workspace panels.
- Don't wrap timecodes or truncate song titles to enforce a uniform row height.
- Don't communicate keyboard focus through tint alone.
Do:
- Do give primary actions a filled blue button and secondary actions an outlined button.
- Do keep timestamp rows at least 48px tall and allow them to grow with their titles.
- Do put the album or timestamp panel first when the workspace stacks at 760px or below.
Components (14): Buttons., Navigation., Workspace panels., Timestamp row., Primary Button, Secondary Button, Panel Button, URL Field, Navigation Link, Workspace Panel, Album Cover Fallback, Timestamp Row, Status Message, Dark Mode Toggle
Full: .impeccable/design-full.md (read a section when you need its detail)
