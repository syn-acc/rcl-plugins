# Changes

## 2026-12-24

- RCL-525: Aesthetics 0.4.2 / API 6 fixes initial floor/bike labels and preserves
  imported filtering; the companion client defaults to 360 FPS. Added the full
  cumulative client integration handoff, exact patch/file inventory generation
  and actual copy/rescan/enable/restart acceptance.

- RCL-525: Aesthetics 0.4.1 ports the match scoreboard without incomplete K/D,
  disables visual explosions, enlarges menu text, preserves play emphasis in
  both font modes, balances modern game audio and adds the camera minimap toggle.
  Requires the accompanying API 5 executable; see [0.4.1 validation](aesthetics-0.4.1-validation.md).

- RCL-525: 0.3.1 corrects the undersized title/menu typography and left margin
  reported after installing 0.3.0. Confirmed that 0.3.0 was the new package,
  reproduced it on the exact a5d7c3d preview executable, and documented the
  remaining native API 2 layout differences. See [0.3.1 validation](aesthetics-0.3.1-validation.md).
- RCL-525: separated Retrocycles Aesthetics 0.3.0 into a standard Rust API 2
  package. Kept appearance assets, native menus and presets, a minimal HUD and
  offline recorded artwork. Removed RCL profiles, leaderboards and hub pages.
  Kept Plugins reachable and verified exit, disable and re-enable behavior.
- RCL-526: preserved the competitive pages under their own `rcl-competitive`
  prototype ID, with the earlier HUD source and API 3 host patch. The prototype
  requires the previous custom host; queues remain future work.
- Added API 2 catalogue checks without changing the signed catalogue or its
  trust configuration. Manual installation works before the upstream maintainer
  merges and publishes the catalogue submission. See
  [validation](aesthetics-validation.md) and the plugin's installation guide.
