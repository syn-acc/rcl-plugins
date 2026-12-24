# Aesthetics 0.4.2 validation — 2026-12-24

This release fixes the initial floor/bike labels and changes the companion
client's fresh FPS cap to 360. It requires API 6. Upgrade **both** `rcl.exe` and
`plugins/modern-ui.rclp` from an earlier preview; keep existing user settings.
The [release](https://github.com/jamie-legg/rcl-plugins/releases/tag/modern-ui-v0.4.2)
includes both files in the Windows bundle.

The [complete Jamie/Syn integration handoff](aesthetics-client-integration.md)
distinguishes all native client work from package contents. Its accompanying
release ZIP provides the exact stock-to-release patch, a complete file inventory
and the build commits/checksums. This is cumulative from stock, not just a list
of changes since 0.4.1.

## Source and behaviour

Both live branches were checked again on 2026-12-24:

- Rust stock main: `ba14b0773762a730147ba99f151c52e493a38b30`, API 2.
- C++ reference `og-0.2.9-ui`: `7eb28e1d69f1f85f46f11c02a709e96c961b15bc`,
  tree `f292c0d56fe78324902e42e62ea4b4214f06950b`.

`sr_ClassicGraphicsMenu` in the reference's `src/render/rClassicGraphics.cpp`
maps every nonzero floor detail to textured and every nonnegative bike texture
mode to textured. The previous package only listed `0/2` and `-1/9729`, so
stock `3/9987` fell through to raw numbers. API 6's `.FLOOR_STYLE` and
`.BIKE_FINISH` expose the two semantic choices and preserve the source's
entry-filter restoration behaviour. Opening the menu changes no real setting.
Temporary filter snapshots/proxies are excluded from saved configuration.

The client defaults `MAX_FPS` to 360. It still applies explicit saved/imported
settings afterward, including `0` for unlimited. Existing players can choose
Settings → Visuals → Display → Frame rate limit → 360 → Apply. This default
also applies with the plugin disabled; it is a client change. VSync and hardware
can limit the actual frame rate below the cap. No frame-limiter algorithm,
physics, network prediction or game-input scheduling was changed.

All 0.4.1 presentation features remain: complete score snapshots with no K/D,
visual-only explosion suppression, larger text and Play hierarchy, source audio
balance and minimap control. The competitive prototype and original sound/visual
asset bytes are unchanged.

## Executable and package checks

The release executable was built with Rust 1.95.0 and MinGW-w64 for
`x86_64-pc-windows-gnu` and run under Wine 11/Xvfb. Its checksum is
`62531526d640658b01242d92c0b1484263ebe2c2603fc25b65dfd23ee1312743`.
The final package checksum is
`f4a99de0723a9312e24699672933535e1254fc4f5509a9617822d2d15a676911`.

- Native suite: **107 passed**, **5 ignored**; 438 malformed-package fixtures.
- All five package-dependent acceptance tests run explicitly: **5 passed**,
  including real DirectWrite/OpenGL scoreboard rendering at three resolutions.
- Distribution/provenance/scope/reproducibility: **6 passed**.
- Catalogue: **70 checks, 0 wrong**, including API 6 and older format support.
- Original floor details 0–3 crossed with filters -1, 0, 9728, 9729, 9984 and
  9987: initial named selection, no setting mutation on open, repeated changes,
  filter preservation and reopen fallback are tested through the menu controls.
- Fresh default 360 and saved caps 0/60/144/240/500 are tested independently.
- Packed tests cover discovery from an empty plugin folder, enable/restart,
  disable/re-enable, effect restoration, replay/gameplay drawing budgets and
  authoritative score data, including late joins and duplicate team names.
- The final executable accepts the canonical package and the host repository's
  packed copy. It also accepts the earlier 0.4.0/API 4 and 0.4.1/API 5 packages.
  The published 0.4.1 executable rejects 0.4.2 with the expected version error.

The PE import table contains Windows system DLLs, including DirectWrite; it
requires no new third-party DLL bundled beside the executable.

## Actual copy-and-enable workflow

`tools/test_aesthetics_install.py` tests seven stages with an isolated profile:

1. Start the candidate client with no plugin or enablement setting.
2. While it is open, copy the single `.rclp` after its startup scan; enter
   Plugins, use **Load Again**, select Retrocycles Aesthetics and enable it.
3. Restart and verify the source home screen and native Manrope remain active.
4. Disable through the UI and verify stock font/appearance return and the file stays.
5. Restart disabled and verify it remains off.
6. Re-enable through native plugin management.
7. Restart enabled again.

Every stage asserts the actual main-screen state, whether the plugin/native
font are active, the 360 default, and unchanged original floor/bike values.
There is no `plugins/modern-ui/` development folder, preview profile, companion
asset directory or preset configuration. The package is the only installed
plugin file. Logs, scripts, images and artifact hashes are recorded in
`install/install.json` and the adjacent evidence files.

## Screens and controls

`tools/capture_aesthetics.py` records **32 scenarios**, including the previous
28-case matrix and four new cases:

- Initial graphics menu with untouched stock values: both labels are textured,
  while diagnostics still show detail 3 and bike filter 9987.
- Clear/solid imported settings: correctly named immediately.
- Grid detail 1 and nearest-filter bike 9728: correctly named and preserved.
- Display menu without any saved FPS cap: **360 fps**, already applied.

The remaining matrix covers both font modes, home/main menu, settings, player,
display, camera, HUD, galleries, source browser/loading, help topics, management
return, gameplay, scoreboard, pause, live camera/wall application, glass walls
and minimap off/on. Hover timing checks gradual focus motion. Camera application
asserts live mode/FOV; wall/minimap cases check saved settings and rendered state.
All capture records identify the same final executable checksum.

Logs and images are in [the evidence directory](evidence/aesthetics-0.4.2/).
The full 0.4.1 evidence remains available for the unchanged scoreboard/audio and
prior source-comparison details. The final 0.4.2 executable reruns the native
functional checks and renders the complete matrix.

## Integration and acceptance limits

The integration manifest accounts for **439 changed client paths**:
24 runtime/build files, 61 plugin-copy paths (including deletions), 2 dedicated
test files, 1 CI file, 1 repository file, 4 documentation files, 9 historical
tools, 300 historical test fixtures and 37 historical evidence files. Each path
has its status, purpose and old/new hashes. The final package's complete contents
are separately inventoried. Patch verification reconstructs the exact client
Git tree from the stock baseline using an isolated index.

Physical Windows DPI, audio output, GPU frame pacing and input feel still need
target-machine acceptance; software-rendered timing is not a gaming benchmark.
The native console layout and absent C++ import wizard remain as documented.
Server plugin/camera/minimap restrictions still apply.

GitHub publication does not update Syn's standard client or signed catalogue.
Maintainers must merge/release the complete host support, then review and sign
the catalogue package for online discovery. Once that client is released, the
tested single-package copy/rescan/enable workflow supplies the same experience.
Until then, friends need the full matching Windows bundle.
