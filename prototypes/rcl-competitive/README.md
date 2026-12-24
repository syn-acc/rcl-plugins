# RCL Competitive prototype

This is the beginning of the **separate competitive plugin**, tracked in
RCL-526. It preserves the read-only RCL account/profile, public leaderboard,
performance, match-history and honours work from the previous combined preview.
In-game queues have not been implemented.

Its own ID is **rcl-competitive**, with a separate settings and credential
namespace. The entry page is reached through **Plugins → RCL Competitive
Prototype → Open Page**. It adds no main-menu replacement, skin or HUD override.
It can be developed alongside the aesthetics plugin.

**Experimental: requires the custom API 3 host.** It is intentionally outside
`plugins/`, is not in the signed catalogue, and is not in the aesthetics download.
Do not label it compatible with the current standard API 2 client.

`src/personal.lua` preserves the original personal-page implementation. The
generator changes its plugin routing to the new ID and supplies a standalone
entry page. `src/hud.lua` preserves the previous kill-notice, K/D, feed and
scoreboard work for future integration; it is not loaded by this prototype.
No account credentials, user configuration or test identities are included.

```sh
python tools/build_competitive_prototype.py
python tools/build_competitive_prototype.py --check
```

The host work is preserved in `../api3-host.patch`, against Rust client
`d2e5e852eb0e456a378533c8ac844fea200ad40a`. Original combined source revision:
`a5d7c3d623d8e1dd920fc2d409d72f15d3be58a0`. The full source snapshot is also
retained as `competitive-api3-source.zip` with the aesthetics preview release,
including the original tests and fixtures. `../previous-validation.md` records
checks on that previous combined build; it is historical evidence, not a claim
that this newly separated prototype has passed all those checks.

Future API work and competitive features belong here, not in modern-ui.
