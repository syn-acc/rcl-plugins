# Aesthetics 0.4.0 validation — 2026-12-24

This release corrects the rejected 0.3.0/0.3.1 adaptation. It requires the API 4
companion executable; it is not compatible with the current stock API 2 client
or the earlier API 3 preview. Installation and downloads are in the
[plugin README](../plugins/modern-ui/README.md).

## Verified reference

The live default branch of [37715/retrocycles](https://github.com/37715/retrocycles)
was checked again on 2026-12-24: `og-0.2.9-ui` at
`7eb28e1d69f1f85f46f11c02a709e96c961b15bc`. Its complete tree is
`f292c0d56fe78324902e42e62ea4b4214f06950b`, identical to the earlier `8a573fb0`
checkout. The incorrect menus, typography and simplified artwork were defects
in the port. They were not caused by the user installing the wrong reference.

The companion host includes stock Rust `ba14b0773762a730147ba99f151c52e493a38b30`
and the earlier generic presentation extensions. Its source is on
[commit 714c1a6](https://github.com/jamie-legg/armagetronad-rust/tree/714c1a6eb66f83468e72a4740e81c3be55065fef).

## Corrected implementation

- DirectWrite uses the original Manrope font at integer pixel sizes, real rounded
  advances and integer placement. Unfiltered RGBA glyph coverage replaces the
  stretched atlas. Windows DPI awareness is enabled. Repeated launches use unique
  temporary font files and release them on normal exit, preventing silent bitmap
  fallback. Scoreboard cells retain column boundaries with natural letter spacing.
- Source page geometry, text hierarchy, grouping, help delay, entrance rate 9 and
  focus rate 20 are restored. Plain settings pages have stationary rows. Windows'
  menu-animation preference is respected.
- The original recording is sampled as geometry, including ring, rider markers,
  clipped paths and source opacity/widths. Static data is compiled during the
  package build; no startup JSON conversion or cross-fading frame images.
- The browser restores source search, bookmarks, sorting, details and loading
  trail. Sound has only modern, legacy and off. Supplied audio consists entirely
  of existing source assets.
- All five camera and four wall preview images are included. The galleries work
  during a paused game. Selection remains on the same row when Lua callback IDs
  are recycled. Apply synchronizes the active camera; smoothing uses milliseconds
  and source glance offsets are supported. Supplied wall alpha is preserved.
- Independent preset groups preserve manual edits in other groups. Display
  settings have a draft and Apply step. Plugin image textures are not needlessly
  recreated when changing unrelated presets.
- No account, profile, leaderboard, dashboard or queue routes are installed.
  No appearance/interface menu or pause-menu Plugins action is added. Plugin
  management remains reachable under Settings outside games. Competitive work
  remains separately preserved under `prototypes/rcl-competitive` (RCL-526).

## Automated checks

The Windows executable was cross-compiled with MinGW and executed using Wine 11
and Xvfb. These are executable checks, not physical-Windows acceptance.

- Native suite: **105 passed**, including the 438 generated damaged-package
  fixtures. Two package-dependent tests are deliberately ignored in that run.
- Both package-dependent tests were then explicitly run: **2 passed**. They
  exercise 4,800 advancing replay frames, 240 gameplay HUD frames, page exit,
  disable/re-enable and clean restart, using the actual packed file.
- Distribution tests: **6 passed**; catalogue tests: **68 checks, 0 wrong**.
- Package lint and both generators passed. Asset hashes and source provenance
  are checked; the competitive prototype remains isolated.
- The final release executable's native validator accepts both the distributed
  package and the host repository's packaged copy.

Logs are in [the evidence directory](evidence/aesthetics-0.4.0/).
The two ignored tests are not untested: their separate run is
[package-tests.log](evidence/aesthetics-0.4.0/package-tests.log).

## Actual rendering and controls

`tools/capture_aesthetics.py` records 21 scenarios at 800×600, 1280×720,
1280×800 and 1920×1080. Every scenario checks that the expected screen is open,
the plugin is running and **native-font=true**. Captures include home, settings,
display, player, camera setup, both galleries, HUD settings, browser/loading,
help, small text, returning from plugin management, gameplay, scoreboard,
pause, in-game gallery and applied presets. Each scenario's executable checksum
is recorded in [captures.json](evidence/aesthetics-0.4.0/captures.json).
The scoreboard was recaptured after its final spacing correction; other screens
were unchanged by that correction.

The applied-camera capture asserts live **mode 1 / FOV 50**, and shows elevated
as current. Wall captures assert the saved glass preset and textured-wall mode,
then return to gameplay. The supplied texture and preview bytes are checked
against ASSETS.json. These checks do not establish identical driver-level wall
rendering on every machine.

The motion sequence samples actual mouse-hover frames at 0.05, 0.10, 0.20 and
0.50 seconds. The focus marker moves gradually toward the next row. Raster
thresholding permits one pixel of centroid variation. Wine's isolated profile
initially had OS menu animations disabled; they were enabled for this sequence.
The application itself still follows that preference.

At 800×600, the title, primary Play label and help-text foreground bounds match
the current C++ home capture. The measured regions and small raster differences
are recorded in [source-text-comparison.json](evidence/aesthetics-0.4.0/source-text-comparison.json).
This is a bounded comparison, not a claim that every screen is pixel-identical.
Older red-accent/small-font screenshots were not substituted for current source
geometry. The removed profile/leaderboard/account controls are intentional.

## Remaining acceptance limits

- The release is a test bundle. Physical Windows DPI/scaling, GPU frame pacing,
  mouse feel and audio playback still require the target machine. Software GL
  capture timings are not gaming-performance measurements.
- The match scoreboard and console retain the Rust host's native layout, with
  native Manrope and corrected scoreboard letter spacing. The C++ Steam/settings
  import wizard is not ported. No claim of complete client parity is made.
- Standard distribution requires the generic host changes to be merged and
  released. Syn's catalogue also requires maintainer review and signing.
  Catalogue entries, review state, trusted keys and verification are unchanged.
