# Retrocycles Aesthetics 0.4.2: client integration for Jamie / Syn

The distributable plugin is `modern-ui.rclp`, API **6**. Its complete tested
experience requires the companion client changes below. Once those changes are
merged and included in a standard Rust client release, a player can copy that
one package into `plugins/`, rescan and enable it. The current stock executable
does **not** yet support this package; copying the file cannot add missing
native rendering or menu APIs to an older executable.

## Exact source and integration artifacts

- Stock Rust baseline, verified 2026-12-24:
  `syn-acc/armagetronad-rust` main,
  **ba14b0773762a730147ba99f151c52e493a38b30**, plugin API 2.
- Complete client implementation:
  [client PR #1](https://github.com/syn-acc/armagetronad-rust/pull/1),
  `jamie-legg/armagetronad-rust`, branch `ellis/aesthetics-parity`, released commit
  **04d702f4950c1be3281c008f9c884a2a12c0c657**.
- Canonical plugin and Lua sources:
  [plugin PR #1](https://github.com/syn-acc/rcl-plugins/pull/1),
  `jamie-legg/rcl-plugins`, branch `ellis/aesthetics-plugin`.
- Visual/source reference: `37715/retrocycles`, `og-0.2.9-ui`,
  **7eb28e1d69f1f85f46f11c02a709e96c961b15bc**; tree
  `f292c0d56fe78324902e42e62ea4b4214f06950b`, checked again 2026-12-24.
- [0.4.2 release](https://github.com/jamie-legg/rcl-plugins/releases/tag/modern-ui-v0.4.2)
  contains the Windows bundle, standalone package, complete client source ZIP,
  `build.json`, checksums and `Retrocycles-Aesthetics-0.4.2-integration.zip`.

`build.json` records the **exact final client/plugin commits and executable / package
SHA-256**. The integration ZIP contains `client.patch` (binary-safe, complete
diff from the stock baseline), this guide, that build record, and `changes.json`.
The inventory accounts for **every** added, modified and deleted client path,
its purpose/category and old/new blob and SHA-256; it also lists every file in
the actual published `.rclp`. Its generation fails on an unclassified path.
The release builder applies the patch to a temporary index of the stock commit
and verifies that the resulting Git tree equals the released client tree.

Merge the **whole client PR**, or apply the **whole patch**. Cherry-picking only
the 0.4.2 label/FPS commit omits API 3–5 dependencies. The release's complete
source archive is a third way to build the same source without reconstructing
the commit history. If stock main advances, merge/rebase and rerun the checks;
the exact patch is pinned to the baseline above.

Example on a clean integration branch at that baseline:

```sh
git switch -c aesthetics-api6 ba14b0773762a730147ba99f151c52e493a38b30
git apply --check /path/to/integration/client.patch
git apply --index /path/to/integration/client.patch
git commit -m "Integrate Retrocycles Aesthetics API 6 host support"
```

## Client changes: every runtime and build file

These are cumulative changes against stock, including previous preview work.
Paths below are in the Rust client repository. Do not reduce this to an API
version-number change: the parser, runtime, native renderer and settings wiring
must travel together.

| File | Required behaviour / dependency |
| --- | --- |
| `build.rs` | Compile `src/native_font.c` alongside the existing Lua shim and link Windows DirectWrite (`dwrite`). Keep `RCL_CC` support. |
| `src/native_font.c` | Open the package's TrueType font through DirectWrite; obtain actual advances and grayscale glyph coverage at integer pixel sizes. |
| `src/native_font.rs` | Install/release package font, use process-private temporary TTF files, cache measured glyphs and bounded OpenGL atlases, render at integer positions. Restore stock font when unloaded. |
| `src/gl.rs` | Load `TexSubImage2D`, needed to upload glyph coverage into the font atlas. |
| `src/render.rs` | Own the native glyph cache; keep font sampling independent of the player's floor/wall/bike filtering. |
| `src/text.rs` | Use the same native advances for measurement, fitting, alignment, cursor and drawing; retain fixed-cell console layout and atlas fallback. |
| `src/win.rs` | Request per-monitor DPI awareness, handle DPI resize, read Windows' menu-animation preference. This applies to the client window even when the plugin is off. |
| `src/menu.rs` | Parse plugin settings/preset rows, headings/gaps and optional corner/canvas controls; preserve selection across callback rebuilds; handle real hit rectangles, numeric input, source resolution choices, display drafts and reachable plugin management. API 6 initializes graphics filter snapshots on entering a menu containing the new selectors. |
| `src/menu/skin.rs` | Render supplied layout geometry: typography independent of row spacing, larger primary Play, footer, scrolling, plain settings, help wrapping, entrance/focus timing, hit testing, Apply/Applied state. Activated by plugin layout metadata. |
| `src/browser.rs` | Activate the alternate browser with the installed layout; preserve selection during discovery, search server/player names, sort, maintain bookmarks including DNS names, route mouse/keyboard actions. |
| `src/browser/skin.rs` | Actual source-style browser layout, loading trail, search/caret, favourites, sort headings, server details, scroll and click targets. This renderer is native code, not solely Lua. |
| `src/cfg.rs` | Temporary display drafts; camera smoothing in milliseconds; API 6 `.FLOOR_STYLE` / `.BIKE_FINISH` projections and per-menu filter snapshots. Save only real preferences, never temporary dot keys. |
| `src/defaults.cfg` | Add opt-in source glance offsets, defaulting off. Change fresh `MAX_FPS` from unlimited (`0`) to **360**. Existing saved/imported caps override this default. |
| `src/camera.rs` | Apply changed mode/FOV to the live camera without cancelling manual zoom/cycling each frame; support custom glance offsets and respect server camera restrictions. |
| `src/audio.rs` | Separate positional game gain from menu/explicit feedback; configurable watched-rider turn gain; restore unity on original/off/unload. No generated replacement samples. |
| `src/hud.rs` | Stable numeric player IDs; expose source resource gauges; fit the native fallback scoreboard with actual glyph widths. The final source scoreboard itself is drawn by Lua. |
| `src/main.rs` | Integrate native font lifecycle, desktop resolution and Apply, browser input, live camera preferences, current score IDs, watched-turn gain, plugin draws between rounds, and visual-only explosion suppression. Adds allowlisted capture diagnostics. |
| `src/plug/pack.rs` | Accept APIs 2–6; validate layout, native font, font metrics and sound-bank data; maintain package bounds. API 3 also raised the file limit to 512 and introduced the optional credentials permission. |
| `src/plug/look.rs` | Load/release native fonts and sound banks; compose layout metadata; preserve glass-wall alpha; validate menu bindings; apply/undo independent preset groups without overwriting manual edits to other groups; determine whether a preset is still current. |
| `src/plug/script.rs` | Provide drawing time/scale/measurement, antialiased line batches/rings/discs, tinted images, bounded drawing reuse, resource gauges, menu context/headings/gaps/preset actions, watched rider/team data and complete current scoreboard snapshots. Also contains older optional canvas/navigation/web/credential APIs; see below. |
| `src/plug/app.rs` | Populate snapshots, including menu/loading/motion/selection and complete score rows; execute new draw commands; preserve images and menu selection across refresh; apply camera presets live; connect settings changes to the correct callbacks. |
| `src/plug/mod.rs` | Lifecycle/callback integration, grouped preset selection, draw regions and hook diagnostics; preserve normal local scanning, enablement, restart and server restriction behaviour. Contains optional API 3 async web request dispatch. |
| `src/plug/http.rs` | Accept API 2–6 entries in the existing signed catalogue. Also contains API 3 form/DELETE request plumbing; Aesthetics does not call it. Keep existing trust/signature verification. |
| `src/plug/credentials.rs` | API 3 plugin-namespaced Windows Credential Manager wrapper (`advapi32`), referenced by the complete branch's runtime. Aesthetics has no credentials permission and does not use it. |

No changes to `Cargo.toml`, `Cargo.lock`, `.cargo/config.toml`, `src/sim.rs`,
`src/net.rs`, `src/wire.rs`, `src/settings.rs` or `src/scene.rs` are part of this
delta. There are no new Rust crates, physics rules, network prediction changes
or game-input scheduling changes. Camera preference handling, per-monitor DPI
and the new FPS default **are client changes** and can affect the perceived
experience. The frame limiter implementation already existed upstream; this
release changes its default, not its scheduling algorithm. VSync, GPU and
display refresh may still limit actual FPS below 360.

### Supporting source files included in the complete patch

| Path/group | Purpose; required at runtime? |
| --- | --- |
| `plugins/modern-ui/**` | Client repository's copy of the package sources/assets, including updated/deleted files. Needed by CI and source tests. The executable does not embed or require this development folder; a runtime distribution can contain only the packed `.rclp`. |
| `src/plug/aesthetics_acceptance.rs` | Package lifecycle, fresh copy/rescan/enable, menu/replay budgets, complete score snapshots and real-render scoreboard tests. Test-only. |
| `src/plug/test/packages.py` | Generate malformed-package fixtures, including the updated 512-file limit. Test-only. |
| `.github/workflows/test.yml` | Build, pack, native validation, fixture generation and explicitly run ignored package acceptance tests. CI does not claim physical GPU/audio acceptance. |
| `tools/testdata/competitive-*` | Historical fixture assets/scripts referenced by API tests; retained to keep the full test suite reproducible. Not installed or executed by the released plugin. |
| `tools/competitive_*`, `tools/build_competitive_ui.py` | Historical combined-preview generators/capture utilities. Not runtime dependencies. Do **not** regenerate these over the corrected modern-ui package. Use the canonical plugin repository's `tools/build_modern_ui.py`. |
| `docs/evidence/competitive-ui/**`, `docs/competitive-ui-validation.md` | Historical preview evidence, not evidence of the final release. Current evidence lives in the canonical plugin repository. |
| `PLUGINS.md`, `README.md`, `CREDITS.md`, `docs/DEVLOG.md`, `.gitignore` | API contract, installation, attribution, release history and generated-file exclusions. |

The machine-readable inventory expands these groups into individual paths,
including deletions. None is silently omitted from the patch.

### API 3 code retained from the separate competitive work

The full host branch also contains generic `menu.canvas`, `menu.region`,
`menu.go/back`, form/DELETE web calls and plugin-owned credential storage.
These APIs and their regression fixtures came from the earlier combined
prototype. They do not install accounts, profiles, leaderboards, a dashboard or
queues. `modern-ui/plugin.json` requests only `hud`, `game`, `settings`, `menu`,
`sound`; it has no web hosts, web permission or credentials permission.

The actual competitive plugin's preserved work is under
`prototypes/rcl-competitive` in the plugin repository, outside `plugins/` and
the catalogue. It is unchanged by 0.4.2. Keeping this distinction avoids losing
the prototype or accidentally publishing it as Aesthetics. Removing unused
generic APIs from the client would be a separate reviewed refactor with its own
test changes; the supplied patch reproduces the exact tested host.

## What lives only in the plugin

All paths below are relative to the package root. `changes.json` lists the
complete file set and hashes, including every preset asset.

| Package content | Responsibility |
| --- | --- |
| `plugin.json` | ID `modern-ui`, version 0.4.2, minimum API 6, offline permissions and attribution. |
| `menus.txt`, `language.txt` | Exact navigation, labels, camera/HUD/minimap controls and new semantic graphics bindings. No appearance-preset hub or pause-menu Plugins item. |
| `style.json`, `presets/font.small/style.json` | Colours, dimensions, spacing and normal/small font hierarchy, including larger Play. |
| `font-native.json`, `fonts/manrope.ttf`, `font.json`, `textures/font*.png` | Font choice, original TTF, metrics and atlas fallback. Native rasterization remains a client responsibility. |
| `main.lua` | Source HUD and scoreboard, galleries, help, and animated recorded artwork. Generated from canonical `src/modern-ui/{hud,scoreboard,pages,replay}.lua`. |
| `data/replay.json`, `images/**` | Original replay and source images/previews. Replay uses geometry, not cross-faded screenshot animation. |
| `textures/**`, `presets/wall.*/**` | Source floor/bike/wall artwork and selectable wall styles, including glass alpha. |
| `presets/camera.*/settings.cfg` | Source camera values; host live-application support is required. |
| `sound/*.wav`, `sound.json`, `presets/sound.*/sound.json` | Source samples, modern/legacy/off bank choice, game gain 2 and watched-turn gain 4. Menu gain is unchanged. |
| `ASSETS.json`, licence/credits/readme/guidance files | Asset provenance, redistribution and installation documentation. |

The plugin requests replacement of the native scoreboard and visible explosion
effects. The host exposes/enforces these replacements and clears them on stop.
The scoreboard uses current synced score/team/ping/state snapshots, including
away players. **Neither kills nor deaths are displayed**: incomplete historical
events and score division cannot provide guaranteed match totals for late joins.
Minimap remains the native `HUD_MAP` feature, exposed by the plugin menu and
subject to the server's restrictions.

## 0.4.2 graphics semantics and FPS migration

The old selector knew only floor `0/2` and bike `-1/9729`; stock defaults `3`
and `9987` therefore fell through to raw numbers. API 6 projects the actual
settings into the source client's two choices:

- `.FLOOR_STYLE`: `0` when `FLOOR_DETAIL == 0`, otherwise `1`; labels clear/textured.
  An explicit selection writes detail `0` or `2`. Textured restores the floor
  filter captured when entering that menu, or 9987 when it was nonpositive.
- `.BIKE_FINISH`: `0` when `TEXTURE_MODE_2 < 0`, otherwise `1`; labels solid/textured.
  Solid writes `-1`; textured restores the positive entry filter or 9987.
- Merely opening/reopening the menu does not normalize or overwrite saved
  graphics settings. Filter snapshots and proxy names are temporary and are
  excluded from `user.cfg`. Cycling choices preserves filtering within that menu,
  matching `sr_ClassicGraphicsMenu` in the reference client.
- `MAX_FPS 360` is a **client default**, also applying with the plugin off.
  A saved or imported `MAX_FPS`, including an explicit `0` for unlimited, wins.
  Existing players who want the new cap select **Settings → Visuals → Display
  → Frame rate limit → 360 → Apply**. Do not delete their profile to obtain the default.

## Build and acceptance

Build the full client checkout using stable Rust's `x86_64-pc-windows-gnu`
target and MinGW-w64 GCC/`ar`. The repository's existing static-CRT configuration
stays in place. On Windows/MSYS2 the compiler is normally
`C:/msys64/mingw64/bin/gcc.exe`; on Linux the verified cross-build is:

```sh
RCL_CC=x86_64-w64-mingw32-gcc cargo build --release --locked --target x86_64-pc-windows-gnu -j 2
RCL_CC=x86_64-w64-mingw32-gcc cargo test --release --locked --target x86_64-pc-windows-gnu --no-run -j 2
python src/plug/test/packages.py target/packages
python tools/plugin.py pack plugins/modern-ui
```

Run the executable/test executable on Windows (or the documented Wine setup).
For native Windows CI, `.github/workflows/test.yml` supplies the complete
commands. Set `RCL_PACKAGES` to the fixture directory for the full suite.
Set `RCL_AESTHETICS` to the exact published package, then explicitly run
`plug::aesthetics_acceptance --ignored --test-threads=1`. Supply
`RCL_AESTHETICS_CAPTURE_DIR` and a graphics context to exercise the optional
real-render scoreboard test; otherwise that test returns without rendering.

DirectWrite and Credential Manager are Windows system components; the new
client support does not require shipping a new third-party DLL. Retain the
normal OpenGL/Windows system requirements. Users do not compile anything.

From the canonical plugin repository:

```sh
python tools/build_modern_ui.py --check
python tools/test_aesthetics.py
python tools/test_rclp.py
python tools/rclp.py pack plugins/modern-ui dist
python tools/test_aesthetics_install.py /path/to/rcl.exe --out dist/install-check
python tools/capture_aesthetics.py /path/to/rcl.exe --out dist/captures-check
```

The final two commands require Pillow; on Linux use `xvfb-run` and `--wine`.
The install test starts with an empty `plugins/` directory and no enablement
config, copies the package **after startup**, uses the UI's **Load Again**, enables
it, restarts, disables, restarts and re-enables. Capture tests inspect all menus,
initial graphics labels, 360-default display, font modes, browser/loading, help,
both galleries, pause, live camera/wall application and minimap off/on. The
native suite checks imported floor/filter combinations, no-change-on-open,
filter restoration, saved FPS overrides, package budgets, audio and score data.

For maintainer acceptance on a real Windows machine, use a new folder with only
the candidate standard `rcl.exe` and then copy the release's `modern-ui.rclp`
into `plugins/`. Do not copy the preview's `user.cfg` or a development folder.
Use Plugins → Load Again → Retrocycles Aesthetics → Use This Plugin: On.
Confirm the same screens, font sizes, smooth motion, preview/apply persistence,
three sound modes, source scoreboard without K/D, absent visual explosions and
live minimap control. Check both 100% and higher DPI, actual audio balance and
mouse/frame pacing. Exit menus and restart; the package must remain installed.
Disable it and verify native appearance/sounds return; enable it again.

The client still follows server plugin/camera/minimap restrictions. The Rust
console retains its native layout with the plugin font, and the C++ Steam/import
wizard is not part of this port. Those are also true of the test bundle: the
handoff aims to reproduce that entire bundle experience, not unimplemented
features. Wine tests do not establish physical Windows GPU, sound or input feel.

## Standard distribution and catalogue

1. Merge/review the complete client changes, run the checks, and release that
   client to players. Preserve the API 6 capability gate and older API 2–5
   package acceptance in both the package loader and catalogue reader.
2. Use the canonical package, not the older stock `plugins/modern-ui/` folder.
   If a development folder with the same ID exists, move it aside: folders take
   precedence over `.rclp` files. The installed filename is exactly
   **`modern-ui.rclp`**, not `modern-ui-0.4.2.rclp`.
3. Local drag-in installation works without catalogue publication. **Load Again**
   rescans the local executable's `plugins/`; **Find More** searches the online
   signed catalogue and does not scan Downloads.
4. For online discovery, merge/review plugin PR #1 and publish API 6 with the
   maintainer's established signing process. The updated catalogue tools accept
   API 6 using the existing catalogue format. Do not replace trusted keys or
   change verification/review state to force visibility.

Publishing this GitHub release alone does not merge/release Syn's standard
client or publish his signed catalogue. Until those maintainer steps happen,
send friends the **full 0.4.2 Windows bundle**. It includes both matching files.
