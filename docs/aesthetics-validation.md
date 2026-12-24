# Aesthetics 0.3.0 validation

Checked on 2026-12-24 for RCL-525. The installable artifact is `modern-ui.rclp`,
API 2. It contains no executable or user configuration and uses no HTTP or
credential permissions. The separate API 3 prototype is not part of it.

## Standard client

Visual captures used the unchanged published Windows Rust client
`0.2.9-r_20261223_d2e5e852` under Wine 11 / Xvfb. Executable SHA-256:
`4154edd1f4aadba7780e1d80a6162afe53b5fa58c502678efc0755b8dff5a69c`.

[Captured states](evidence/aesthetics-api2/captures.json): main menu at 1280x720
and 800x600, settings, presets, return to the plugin page, disabled, re-enabled,
practice and the original scoreboard. All nine native capture processes exited
successfully. The final gameplay capture verifies readable HUD text with the
stock host's font metrics.

The host's `--plugin-check modern-ui.rclp` validates the packed artifact.
Use the exact plugin ID as the filename; the host rejects a versioned filename.

Two acceptance tests were compiled into a separate checkout of upstream
`ba14b0773762a730147ba99f151c52e493a38b30`, using unchanged production code:

- Open the plugin's help/settings pages, return, disable, find it in the installed
  list, re-enable and restart. Plugins remains in the main menu both inside and
  outside a game, with the skin enabled or disabled.
- Run 4,800 menu frames and 240 gameplay frames with the native runtime limits
  enforced. Retain the native scoreboard. No script is switched off.

`tools/native_api2.rs` contains those tests and its integration instructions.
`tools/capture_aesthetics.py` reproduces the captures with the published binary.
The native command logs are preserved alongside the screenshots.

## Distribution checks

- Catalogue regression suite: 68 checks, zero failures. Covers publishing API 1
  and API 2 entries together using the existing catalogue format.
- Distribution suite: six passing tests covering appearance-only scope,
  unchanged source asset hashes, decoded image budget, prototype separation,
  manifest permission checks and reproducible packing.
- Both generated Lua files match their source generators; all catalogue plugin
  folders pass the checker.
- 162 files and 28,246,016 decoded image pixels, below the native API 2 limits
  of 256 files and 32,000,000 pixels. The package is approximately 2.4 MiB.

The initial direct replay drawing exceeded the stock host's half-millisecond
frame budget. The final package caches 128 plots of the supplied recording and
cross-fades two plots at a time, while rider markers follow the original samples.
The native stress test exercises the final implementation. The supplied replay,
font, textures and retained audio files keep their original bytes and attribution.

## Competitive preservation and limitations

`prototypes/rcl-competitive` is a separate API 3 prototype. Its original page
source, HUD source, images and provenance are retained, and `api3-host.patch`
preserves the previous custom host changes. The full historical source snapshot
is attached to the release as `competitive-api3-source.zip`, SHA-256:
`c523a271a5cc64b023dbf4e1ea3a8966d54f178a2334cd14c95d478a66799a3e`.
It contains no local account credentials or runtime configuration.
The separated prototype passes `--plugin-check rcl-competitive.rclp` with that
preserved API 3 host. Its account flows and online services were not retested
as part of this appearance-only release.

The old combined preview's tests are historical evidence only; see
`prototypes/previous-validation.md`. No queue implementation is claimed.

These checks do not replace testing on a physical Windows system, other GPUs or
audio hardware. The standard host still owns menu geometry, its opening title,
the server browser and scoreboard. Exact C++ or custom API 3 presentation parity
is not claimed. Server plugin policies continue to apply.

The upstream maintainer must merge and publish the signed catalogue before this
appears in **Find Plugins**. This submission does not change `list.txt`,
`reviewed.json`, catalogue keys or signature verification.
