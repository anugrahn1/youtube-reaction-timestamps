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

## Overview

**Creative North Star “The Usual”**

Finding a song should feel as direct as opening a video chapter. Take the legibility of timecodes from YouTube chapters and the row spacing and title hierarchy from Spotify track lists. Cool surfaces and blue actions carry across light and dark themes.

The track list and player belong together. Album information anchors the list, the timestamps line up vertically, and long song titles wrap where they need to. The guide carries the same type and colors into a narrower, numbered reading layout.

**Key Characteristics**

- Cool canvas with bordered work surfaces in both themes.
- Blue monospaced timecodes and wrap-friendly song titles.
- A side-by-side player and track list that stack with the album and timestamps first.

## Colors

Blue identifies the actions and timecodes. Cool neutrals give album art and video room to carry their own colors.

### Primary

- **Action Blue** (`#2154b5`) fills primary actions and colors timestamps, focus outlines, and selected navigation.
- **Deep Blue** (`#194492`) darkens the primary button on hover.
- **Blue Tint** (`#edf3ff`) marks interactive rows on hover or keyboard focus, the last jump in the embedded player, current navigation, and missing album art.
- **Selection Blue** (`#d7e5ff`) sits behind selected text.

### Neutral

- **Canvas** (`#f5f7fa`) sits behind the header and work panels. **Surface** (`#ffffff`) fills panels, inputs, and secondary controls.
- **Ink** (`#172334`) carries headings, song titles, and text input. **Muted Ink** (`#4b5c71`) carries metadata, helper copy, and row numbers.
- **Divider** (`#d8e0e9`) separates rows and frames panels. **Control Border** (`#78899c`) gives fields and secondary buttons a stronger edge.
- **Player Backdrop** (`#131b28`) fills the video frame behind the embed.

### Dark mode

A navy canvas sits behind lighter blue-gray surfaces. Pale blue marks actions and timecodes, with deep navy text on filled buttons. Use the dark token with the same role name.

### Named Rules

**The Blue Cue Rule.** Use action blue for primary controls, timecodes, and focus, and use its tint for the row or navigation surface behind them.

## Typography

DM Sans carries the interface with a `system-ui, sans-serif` fallback. Timecodes use the monospace stack. Timecodes and track numbers use tabular numerals.

### Hierarchy

- **Display** (32–42px, 700, 1.12 line-height, −0.035em tracking) sets the page title with balanced wrapping and a 24ch measure.
- **Panel title** (20px, 700, 1.2 line-height, −0.025em tracking) labels the workspace panels. **Guide title** (19px, 700, 1.5 line-height, −0.022em tracking) labels a numbered step.
- **Body** (16px, 400, 1.5 line-height) covers descriptions and input text. **Track title** (15px, 600, 1.5 line-height) fits longer names into the flexible column.
- **Control label** (14px, 650, 1.5 line-height) identifies inputs and buttons. **Timestamp** (14px, 650, 1.5 line-height) is monospaced and blue.

### Named Rules

**The Timecode Column Rule.** Keep the timecode on one line and let the song title wrap. Reserve an 8ch column for the clock so minute and hour formats can share the same alignment.

## Layout

The 64px header and workspace share a centered container up to 1140px wide with a 16–48px gutter. The guide uses the same gutter and caps its reading column at 760px. Lead text stays within 66ch and guide paragraphs within 67ch.

Above 760px the player sits to the left of the album or timestamp panel in a 1.06:1 grid with a 28px gap. At 760px and below the album or timestamp panel stacks above the player. At 480px and below the header can wrap and URL actions stack under their fields. The panel inset drops to 14px, the workspace gap to 20px, and the track column gap to 9px.

Track rows have a 48px minimum height and can grow to fit long titles. The player keeps its 16:9 frame.

## Elevation & Depth

A cool canvas, raised surface colors, and 1px borders establish hierarchy without shadows. The video frame is darker than the player panel in either theme.

## Shapes

The 12px panel radius clips the player and track list to their frames. Controls and status boxes use 8px corners. Album art and its fallback share a 48px square with 6px corners. Track rows span the panel edge to edge with straight dividers.

## Components

- **Buttons.** Primary actions change blue on hover and use Divider and Muted Ink when disabled. Outlined secondary actions pick up blue text, border, and tint on hover. Buttons start at 44px high, or 36px in panel headers. The 2px blue focus outline sits 3px outside. Copy feedback updates the label and icon in place.
- **URL fields and status.** Use a visible label, a 44px-minimum field, a 1px control border, muted placeholder text, and a blue caret. Put progress and error text in a nearby bordered status box. Inside the album panel, processing copy uses blue.
- **Navigation.** The clock and music note mark leads the brand link. Navigation links use muted labels, 40px minimum height, and blue text on blue tint for hover and the current page. The Dark mode toggle sits after the navigation links, uses the pressed state to signal the active theme, and remembers the choice. Light is the default.
- **Workspace panels.** Album and player panels share a surface color, a divided header, and a wrapping header-action group. The album identity uses a square cover or a blue disc on a tinted square. The player uses a dark 16:9 frame with the video title in a separate caption below.
- **Timestamp row.** Use one full-width button with a track number, timecode, flexible song title, and trailing chevron. The row tints on hover, keyboard focus, and after it starts an in-app jump. The keyboard outline sits 3px inside the row. The chevron moves 3px over 160ms in the same states, with the transition removed for reduced-motion preferences. Bring the embedded player into view when it sits below the selected row and extends past the viewport.

## Do's and Don'ts

### Do

- **Do** give primary actions a filled blue button and secondary actions an outlined button.
- **Do** keep timestamp rows at least 48px tall and allow them to grow with their titles.
- **Do** put the album or timestamp panel first when the workspace stacks at 760px or below.

### Don't

- **Don't** add drop shadows to workspace panels.
- **Don't** wrap timecodes or truncate song titles to enforce a uniform row height.
- **Don't** communicate keyboard focus through tint alone. Keep the 2px blue outline.
