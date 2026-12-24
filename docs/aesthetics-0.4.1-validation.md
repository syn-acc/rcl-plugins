# Aesthetics 0.4.1 validation — 2026-12-24

This update addresses the requested scoreboard, explosion effects, menu type,
game sound balance and minimap control. It requires the API 5 companion
executable. Upgrade both `rcl.exe` and `plugins/modern-ui.rclp`; retain your
existing settings. The full Windows bundle includes both files for a friend to
extract and run. See the [installation instructions](../plugins/modern-ui/README.md).

## Source and scope

The live `og-0.2.9-ui` branch of
[37715/retrocycles](https://github.com/37715/retrocycles) was checked again on
2026-12-24 and remains `7eb28e1d69f1f85f46f11c02a709e96c961b15bc`, tree
`f292c0d56fe78324902e42e62ea4b4214f06950b`. The scoreboard reference is
`sg_LightScoreboard` in `src/tron/gLightHUD.cpp`, compared with the source's
five-team capture. The modern watched-rider turn gain comes from `gCycle.cpp`.
All sound samples remain byte-identical to the recorded source assets.

The [companion source](https://github.com/jamie-legg/armagetronad-rust/tree/b5e6a3c2c2c73c18dc017d46dc36107c3041d6e5) extends the previous API 4 host. Its new hooks expose the native
score table, permit suppression of visual explosions and configure game sound
gain separately from menu feedback. The host still accepts API 2, 3 and 4
packages. An older executable cannot load this API 5 package. No physics,
network prediction, input timing or simulation parameters were changed.

The competitive prototype remains unchanged in `prototypes/rcl-competitive`.
No account, profile, leaderboard, dashboard or queue controls are installed.

## Resulting behaviour

- The scoreboard follows the source panel, ranked team list, colours, player
  marker, spacing and state labels. Score, ping, membership and roster come
  directly from the host's current table, including away players and late joins.
  Team membership uses IDs, so duplicate display names remain distinct. The
  local rider stays visible when more than 20 players are present.
- Neither kills nor deaths are displayed. The protocol supplies no complete
  historical death total for a late join, and points may include other rewards
  or penalties. Nothing is inferred from points or accumulated from partial
  event history. The freed columns give more room to player and team names.
- Unchanged scoreboard drawing is reused. Every exposed value is compared;
  score, name, ping, team and player-state changes invalidate it immediately.
- Visual explosions are suppressed while the plugin is enabled, including
  before a round starts. Death events and wall holes retain their normal
  simulation behaviour. The saved `EXPLOSION` preference is not overwritten,
  and disabling the plugin restores the original rendering decision.
- Menu text is 25% larger than 0.4.0. Both font modes keep a prominent primary
  play label. This requested increase supersedes 0.4.0's source-size comparison;
  compact menu spacing is retained.
- Modern positional game audio gains 6 dB. The source's fourfold watched-rider
  turn gain is applied before spatial limiting. Menu feedback is unchanged.
  Legacy/off and disabling the plugin restore unity gain.
- Camera setup contains a live, saved minimap toggle backed by `HUD_MAP`.
  Server restrictions still take precedence.

## Executable and package checks

The Windows executable was cross-compiled with MinGW and executed in Wine 11
under Xvfb. This is not a claim of physical Windows hardware acceptance.

- Native suite: **105 passed**, **4 ignored**. It includes 438 generated
  damaged-package fixtures. The four package-dependent tests were then run
  explicitly: **4 passed**, including the real-render capture.
- Package checks cover exit, disable/re-enable, restart, effect restoration,
  4,800 advancing replay frames and 240 gameplay frames within the host budget.
- Scoreboard checks cover a late join with nonzero scores and no prior events,
  five ranked teams, duplicate team names, team switching, negative scores,
  away players, match reset, roster removal and 25-player truncation. A further
  240 frames use native font measurements, long names and changing ping.
- The audio test mixes the existing source WAVs: game samples double within
  integer rounding tolerance, menu samples remain byte-identical, and resetting
  restores unity gain. Gain bounds are checked by the native package parser.
- Distribution checks: **6 passed**. Catalogue checks: **69 checks, 0 wrong**.
- The release executable accepts both the 0.4.1/API 5 package and the older
  0.4.0/API 4 package. The exact published 0.4.0 executable rejects 0.4.1 with
  the expected version error. Results are in `compatibility.json`.

Logs and actual rendered images are in
[the evidence directory](evidence/aesthetics-0.4.1/). Five-team scoreboard
captures at 800×600, 1280×800 and 1920×1080 come from the real renderer and the
same test roster as the source comparison; the fixture is test-only.

## Actual screens and controls

`tools/capture_aesthetics.py` records **28 executable scenarios**, each asserting
the expected screen, running plugin and native font. `captures.json` records the
script, resolution, duration and exact executable checksum. The cases cover
both home font modes, settings, display, player controls, camera and HUD setup,
both galleries, browser/loading, all help topics at 800×600, plugin-management
return, gameplay, scoreboard, pause and live preset application. The help note
and diagram move below wrapped copy so enlarged text does not overlap them in
the smaller window. Help was recaptured after that final adjustment.

The minimap cases toggle it from the pause menu, return to the running game and
check saved `HUD_MAP 0` / `HUD_MAP 1`. Their actual images show the map absent and
present respectively. Camera application still asserts live mode 1 / FOV 50;
wall application asserts the saved glass preset and textured-wall mode. The
hover sequence samples the focus marker at 0.05, 0.10, 0.20 and 0.50 seconds and
checks gradual movement. Windows' menu-animation preference remains respected.

Both the distributed package and the host repository's packed copy pass the
release executable's native validator. Source asset hashes and the separate
competitive prototype are covered by the distribution checks.

## Remaining acceptance limits

Physical Windows audio output, high-DPI rendering, GPU frame pacing and input
feel need the target machine. Software-rendered capture timings do not measure
gaming performance. The Rust console retains its native layout and the source
Steam/settings import wizard remains outside this port.

The release is a directly downloadable test bundle. Standard distribution still
requires merging and releasing the host extensions. Syn's online catalogue also
requires maintainer review and signing. Trusted keys, catalogue review state and
signature checks are unchanged.
