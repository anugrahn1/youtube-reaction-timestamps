# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

People watching YouTube album reactions who want to jump to the part where a particular song starts.

## Product Purpose

YouTube Reaction Timestamps estimates where songs start in a reaction video. The viewer pastes a YouTube link, confirms the suggested album or supplies a YouTube Music album link, then generates timestamps. They can select a song to skip to its estimated start or copy the timestamp list.

## Positioning

The app compares audio from the reaction with audio fingerprints of the album tracks. The tracklist tells it which songs to look for. Matches within the reaction tell it where to place the timestamps.

## Operating Context

The Electron app for macOS is the primary way to use the product. The same interface can run locally in a browser using Docker Compose. The tested desktop build targets Apple Silicon Macs running macOS 14 Sonoma or later. The installer is currently a local build, with signing and notarization for public distribution still pending.

## Capabilities and Constraints

- Audio matching runs locally. The app needs an internet connection to fetch videos, album tracklists, and reference audio.
- Gemini is optional. With a configured key, the app sends the video's title and description to Gemini to suggest an album. Viewers can select an album manually with a YouTube Music URL.
- Results contain the tracks the app matched. Start times are estimates.

## Evidence on Hand

- [README](README.md) documents the workflow, matching pipeline, and a local macOS installer test that covered album lookup, timestamp generation, and backend shutdown on quit.
- [The generator](frontend/src/App.tsx) and [How It Works](frontend/src/components/HowItWorks.tsx) show the current workflow and explain how matches become timestamps.

## Product Principles

- Keep the path from a reaction link to a playable timestamp short.
- Let viewers confirm or correct the album before matching begins.
- Keep audio matching local and manual album selection available without a Gemini key.
