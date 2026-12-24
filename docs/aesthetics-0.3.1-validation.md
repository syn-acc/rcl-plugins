# Aesthetics 0.3.1: menu scale correction

Subsequent user review rejected this package. The
[2026-12-24 reference audit](aesthetics-reference-audit.md) records the verified
source revision and specific design/functional differences. The checks below
do not establish visual acceptance or working live camera preferences.

RCL-525, 2026-12-24. Ellis confirmed the installed version was 0.3.0. The
published package was loading; the appearance complaint was not explained by an
old package. Reproducing 0.3.0 in the exact a5d7c3d preview executable confirmed
that the API 2 adaptation had reduced the menu typography and shifted its margin.

0.3.1 raises the native menu row scale from 0.72 to 1.15, the home heading factor
from 1.65 to 2.4, and restores the source client's 0.22 left edge. Runtime Lua,
HUD, artwork, audio and competitive separation are unchanged. The plugin ID is
still `modern-ui`, API 2; replacing the file upgrades the existing entry.

## Visual checks

- Unmodified standard API 2 client d2e5e852: home at 1280x720 and 800x600,
  settings at 800x600, and the plugin page after leaving and returning.
- The user's exact a5d7c3d preview executable: home, disabled default menu and
  re-enabled appearance at 1280x720. Its capture log reports the modern-ui script
  running. The final re-enable capture was rerun individually after the first
  Xvfb wrapper terminated before finishing the capture sequence.

Screenshots and command logs are under [evidence](evidence/aesthetics-0.3.1/).
These are actual executable captures under Wine/Xvfb, not mockups. Physical
Windows input, GPU and audio testing is not claimed.

## Package checks

The final package is checked by both executables' native `--plugin-check`.
The standard host's exit/disable/re-enable/restart acceptance test runs against
the final artifact. Six distribution checks, all catalogue folders and both
generated-source checks pass. The capture and distribution tools now read the
version from the manifest, avoiding accidental use of the previous package.
The unchanged Lua's animation stress checks remain recorded with 0.3.0.

## Remaining presentation differences

This is a correction to type scale and alignment, not a claim of complete
visual parity. The stock API 2 renderer does not support the previous preview's
per-page positions, independently sized primary rows, adjustable help text or
illustrated preset cards. Its server browser and scoreboard remain native.
Those limits are also stated in the installation guide. Do not describe the
0.3.1 compatibility skin as the complete C++ appearance port.
