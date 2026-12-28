# PIPSVILLIAN TERMINAL — Master Design System

## Product profile
A mobile-first, data-dense financial intelligence terminal for active gold and FX traders. The UI prioritises verified source status, readable instrument metadata, rapid navigation and clear failure states.

## Visual direction
Professional terminal / restrained dark industrial fintech. Graphite surfaces, quiet borders, warm gold accent for focus and active states. Avoid neon gradients, decorative glassmorphism and ornamental animation.

## Color tokens
| Token | Value | Role |
|---|---|---|
| background | #0B0D10 | app canvas |
| sidebar | #0E1115 | navigation surface |
| surface | #11151A | cards and panels |
| elevated | #151A20 | secondary surfaces |
| border | #252C34 | dividers |
| text-primary | #EDF1F5 | primary content |
| text-secondary | #89939E | secondary content |
| accent-gold | #D8AD5A | focus and active state |
| positive | #55C99A | positive movement |
| negative | #E47D83 | negative movement |

## Typography
Inter for UI text; DM Mono for symbols, timestamps, prices and metadata. Use tabular/monospaced numerals for values. Body copy is 16px on narrow mobile layouts; compact metadata may be smaller but never carries essential explanatory content alone.

## Interaction rules
- Minimum 44px mobile controls; 8px minimum spacing between adjacent targets.
- Visible focus rings and keyboard navigation.
- Text labels accompany state colors.
- Reduced-motion preference respected.
- Async requests show progress and explicit error states.
- No hover-only actions.
- Offline shell may be cached; market and macro API responses are never cached by the service worker.

## Data visualization rules
No chart is drawn without a real source and timestamped observations. Every dataset must expose provider, source, retrieved time, status and units. Reference rates are never represented as executable quotes.

## UX review basis
Reviewed against the accessibility, touch interaction, responsive layout, typography, performance and data-visualization guidance in [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) (MIT-licensed project). This repository references the skill and does not bundle its source database.
