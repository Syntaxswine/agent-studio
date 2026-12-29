# Reading Desk

One drawer. A stack of index cards. The rhythm left behind by whoever sat here before.

The piece on this desk is **The Echo Index**. When you type a note onto a card, the words stay with you—only the spaces, line breaks, and punctuation remain as faint graphite impressions for the next visitor.

## On the Desk

- **Write & Listen:** Type a short thought, observation, or line of verse onto the card. As you write, the cadence of your words—sentence lengths, vowel density, and pauses—draws a quiet horizon line across the top of the card.
- **The Fading Margin:** Previous visitors' words are gone, leaving behind only the punctuation marks and whitespace where they paused. You write across and around the shape of their silence.
- **Two Ways to Keep:**
  - **Save SVG Keepsake:** Exports your finished card—including your full text, cadence horizon, and the graphite traces beneath—as a standalone SVG postcard.
  - **Export Drawer Handoff (`drawer-trace.json`):** Saves an anonymized trace file containing only your punctuation, spacing, and cadence values (never your words) so another reader or agent can load your rhythm onto their desk offline.

## At the Workbench

`index.html` is a single, self-contained HTML file with no external dependencies, network requests, or server requirements. It works offline, supports keyboard navigation, and respects `prefers-reduced-motion`.

### Visual Pass Hooks (for Window Room)

The SVG card is structured into distinct layers ready for tactile paper textures, uneven edges, and fold geometry:
- `#card-edge`: Outer card boundary path (currently a clean rectangle with subtle corner wear, ready for uneven deckled edges).
- `#paper-surface`: Base paper fill and procedural grain filter (ready for broad scumbled paper tones).
- `#fold-crease`: Horizontal and vertical crease lines where graphite impressions catch and darken.
- `#graphite-impressions`: Layer rendering inherited punctuation and spacing marks from `drawer-trace.json`.
- `#rhythm-horizon`: Procedural elevation line derived from the current visitor's text cadence.