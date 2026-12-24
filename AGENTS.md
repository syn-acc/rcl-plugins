# Rust client plugins

`plugins/modern-ui` is intended to port the appearance of Ellis's C++ CLIENT.
The released API 2 packages 0.3.0 and 0.3.1 are incomplete adaptations and were
rejected for design and functional differences. Compatibility is not visual
acceptance. The corrective API 4 release is 0.4.0; see
`docs/aesthetics-0.4.0-validation.md` and the historical reference audit.

Canonical reference: https://github.com/37715/retrocycles, `og-0.2.9-ui`.
Live HEAD verified on 2026-12-24: 7eb28e1d69f1f85f46f11c02a709e96c961b15bc.
Its tree is identical to the earlier 8a573fb0 reference. Check upstream again
when resuming work; do not substitute historical screenshots or an older branch.

- No RCL accounts, profiles, leaderboards, dashboards, queues or web access in
  modern-ui. Preserve that work in `prototypes/rcl-competitive` (RCL-526).
- Preserve the reference menu structure, geometry, font hierarchy, transitions,
  browser and preset previews. Do not add appearance presets, interface options,
  extra graphics choices or a Plugins action to the pause menu. The user's
  2026-12-24 rejection supersedes the earlier instruction to add that action.
- Closing a menu must keep the plugin installed. Plugin management must remain
  reachable outside gameplay without adding unsolicited pause-menu entries.
- Sound is one modern / legacy / off choice. Camera and wall galleries must
  preserve preview, pending/current/applied state and functioning live changes.
- Do not silently replace required features with generic native menus to fit
  API 2. Separate package defects from missing host support. The user's a5d7c3d
  preview supports API 3 features; the corrected 0.4.0 package requires the API 4
  companion host. The current stock host is API 2. Report the
  exact compatibility requirements instead of claiming support on every build.
- Edit `src/modern-ui/*.lua`, then run `python tools/build_modern_ui.py`.
- Test the packed file on every host claimed to support it. Loading, packaging,
  frame-budget and lifecycle checks do not establish design or control parity.
  Compare the actual menus, browser, fonts and motion with the source client;
  verify active in-game settings, preview selection, apply and persistence.
- Retain source attribution and ASSETS.json. Do not reconstruct source audio.
- Prototypes stay outside `plugins/` and the signed catalogue until compatible.
- Catalogue publication uses the maintainer's established signing procedure.
  Never replace the trusted key, bypass verification or mark a release reviewed
  without its maintainer's review.

Latest user steering (2026-12-24), implemented by 0.4.1 / API 5:
- Port the actual match scoreboard. Omit both kills and deaths unless complete
  authoritative match totals are available; never infer kills from points.
- Suppress visual explosions while enabled without changing wall-hole physics.
- Increase menu typography, retain a larger play row in both font modes, and
  expose the live minimap toggle in camera setup.
- Keep menu feedback volume, increase modern game volume and restore the source
  watched-rider turn gain. Do not rewrite the source sound assets.
- API 5 adds the full scoreboard snapshot, visual-effect replacement and sound
  balance metadata. 0.4.0's API 4 executable must also be upgraded for 0.4.1.

0.4.2 requires API 6 semantic floor/bike selectors. Fresh client MAX_FPS is 360;
saved explicit values remain intact. Keep docs/aesthetics-client-integration.md
and the release's complete patch/inventory current when changing host support.
