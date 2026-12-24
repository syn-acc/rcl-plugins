# Aesthetics reference audit

RCL-525, 2026-12-24. This records the diagnosis of the rejected 0.3.0/0.3.1
packages. It is not a new release or evidence that the reported defects are fixed.
Implementation and acceptance work remain tracked in RCL-525.

## Live reference verification

The canonical repository is [37715/retrocycles](https://github.com/37715/retrocycles),
default branch `og-0.2.9-ui`. A live `git ls-remote --symref` and fetch returned
`7eb28e1d69f1f85f46f11c02a709e96c961b15bc`, merged 2026-12-23 at 20:04:24 UTC.
The previous reference was `8a573fb04c905761c93d4f35ca70fadcbcff2303`.
Both commits have the complete tree
`f292c0d56fe78324902e42e62ea4b4214f06950b`; `git diff` between them is empty.
An outdated source snapshot does not explain the rejected port.

The current standard Rust host was also checked live:
`syn-acc/armagetronad-rust`, `main`,
`ba14b0773762a730147ba99f151c52e493a38b30` (API 2).
The user's custom preview is `a5d7c3d623d8e1dd920fc2d409d72f15d3be58a0`
(supports API 2 and API 3). These are different capability targets.

## Confirmed differences

| Area | C++ reference | Released adaptation / verified cause |
| --- | --- | --- |
| Extra menus | `src/tron/gGame.cpp`, `sg_LightSettings` and `MainMenu`: player & controls, visuals, one sound selector; pause has resume, settings, team menu, restart/match actions, leave match. | `menus.txt` adds appearance presets, interface options and an unconditional Plugins action. These were introduced by this port, not copied from the reference. The stock host also appends Plugins to the main/pause menu; the custom host can keep management under settings. |
| Geometry | `src/ui/uMenu.cpp` and `rLightSettings.cpp`: separate text heights, compact row spacing, primary play emphasis, page-specific placement and footer layout. | The API 2 adaptation uses one global row multiplier and heading multiplier. Increasing these in 0.3.1 also changes spacing; it does not restore the reference geometry. |
| Sound | `src/render/rClassicAudio.cpp`, `SoundItem`: modern / legacy / off, with live bank/mute switching. | The package routes to the stock `sound` submenu and its quality controls. The former API 3 selector and sound-bank presets were removed. The modern death hitmarker was also removed. |
| Font | `src/render/rLightFont.cpp`: supplied Manrope Medium, native-pixel DirectWrite glyph metrics and rasterization. | The supplied TTF matches exactly, but the generated atlas, baseline, advances, sizing and filtering differ. API 2 estimates advances from alpha coverage. Native small-text paths can use the original small bitmap font. The HUD applies another compensating size multiplier. A matching TTF is not proof of matching text. |
| Motion | `src/ui/uMenu.cpp`: focus easing uses `1-exp(-dt*20)`; entrance easing uses `exp(-age*9)`. | The API 2 package does not activate the custom host's source-derived menu layout/animation renderer. The standard menu animation and interaction remain. Loading/startup presentation was not validated against the reference. |
| Recorded artwork | `src/render/rLightUI.cpp` and `rClassicMenuReplay.h`: sampled recorded paths, antialiased strokes, circular rider heads, ring dashes measured in pixels, 24 Hz updates and a 0.55 clock multiplier. | The original dataset and 0.55 multiplier are retained, but walls became 128 cached 448px plots blended between frames; the ring uses a fixed 72-dash texture and rider heads are rectangles. This changes appearance and movement despite identical input data. |
| Server browser | `src/tron/gServerBrowser.cpp`: custom compact browser, search, favourites and sorting. | The API 2 skin leaves the native Rust browser. In the custom preview, browser styling is gated on the optional menu layout; that layout was stripped from this package, so the preview also uses its default browser. |
| Preset previews | `src/render/rClassicPresets.cpp`: separate camera/wall galleries with actual captures, browsing without applying, and current/pending/applied state. | None of the nine camera/wall preview images are in 0.3.1. Generic preset selectors replaced the galleries. |
| Live camera settings | `src/render/rClassicCamera.cpp`: live FOV changes and explicit preset application. | Both inspected Rust hosts initialize `Cam.fov` and `Cam.mode` from configuration in `Cam::new`. The menu/preset change path writes configuration but does not synchronize those fields on the active camera. Other custom-camera parameters are read during stepping; not every setting is broken in the same way. |
| Wall finish | The supplied legacy, glass and smooth PNGs include their original alpha values. Neon is untextured. | All three packaged texture files match the reference bytes. `src/plug/look.rs` forces every `dir_wall` alpha byte to 255 in both inspected hosts. Glass's source alpha is 47; smooth ranges from 196 to 255. Their rendered finish therefore cannot match the source. This does not by itself prove the cause of every reported missing texture. |
| Extra graphics / missing settings | `rClassicGraphics.cpp`: wall presets, floor clear/textured, bike solid/textured. Visuals also has the source import screen. Camera smoothing is displayed in milliseconds. | The adaptation adds sparks, explosion and a third bike choice, omits the source import screen and exposes the camera turn-rate value directly instead of the source's inverse millisecond control. |

## Evidence and limits

The supplied Manrope file, replay data and three wall PNGs were compared directly
with the fetched source checkout and match byte for byte. The API 2 font atlas
is 1024 by 1024 with 64 by 128 cells; the visible `M` occupies alpha bounds
`(8, 41, 56, 90)`. This illustrates why multiplying menu row height is not a
substitute for preserving the reference's font metrics.

The latest C++ home evidence is
`docs/evidence/classic-ui/personal-hub-polish/800/personal-home.png` in the source
repository. Older `home-spacing` evidence depicts an earlier background and
must not be treated as the current appearance reference. Competitive account,
profile and leaderboard controls in the current reference remain excluded from
the aesthetics plugin by the user's explicit scope.

Previous package/load/lifecycle/frame-budget checks remain evidence of those
specific properties. They do not establish matching visuals, working live
preferences, native Windows input/audio behaviour or acceptance of 0.3.1.
The old native lifecycle test even asserts a Plugins action on the pause menu;
that assertion describes the rejected implementation, not the user's design.

Several required presentation primitives are preserved in the API 3 prototype
and already supported by the user's preview executable. Restoring those is
separate from supplying the necessary generic host support to standard Rust
builds. Neither an API 2 label nor substituting native screens satisfies both
requirements. Competitive source remains preserved separately under RCL-526.


## 0.4.0 corrective implementation

The API 4 work restores native DirectWrite text, source layout/motion, full replay
geometry, browser presentation, source previews, live camera application, preset
group isolation and the three sound choices. It deliberately requires the host
features instead of advertising API 2 compatibility. See
[aesthetics-0.4.0-validation.md](aesthetics-0.4.0-validation.md) for evidence and
remaining native-Windows and upstream acceptance limits.
