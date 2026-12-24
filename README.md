# RCL plugins

## Rust client: aesthetics 0.4.2 / API 6

[Download the Windows test bundle](https://github.com/jamie-legg/rcl-plugins/releases/download/modern-ui-v0.4.2/Retrocycles-Aesthetics-0.4.2-windows-x86_64.zip),
or [download the plugin](https://github.com/jamie-legg/rcl-plugins/releases/download/modern-ui-v0.4.2/modern-ui.rclp)
for an API 6 host. Jamie/Syn: [complete client integration handoff](docs/aesthetics-client-integration.md). See [installation and validation limits](plugins/modern-ui/README.md).

The corrected renderer requires a compatible executable. Stock API 2 and the
older API 3/4 previews do not support this package. Versions 0.3.0 and 0.3.1 were
incomplete adaptations; see the [reference audit](docs/aesthetics-reference-audit.md).
The reference remains the latest `37715/retrocycles` source, `7eb28e1d`.

Aesthetics contains no accounts, profiles, leaderboards, dashboards, queues or
web access. The [competitive prototype](prototypes/rcl-competitive/README.md)
is preserved separately. The catalogue remains subject to Syn's normal review
and signing process. `tools/rclp.py` checks API 1 and Rust API 2–6 packages without
changing the catalogue's signature format.

## Original C++ client (API 1)

The instructions below apply to the older API 1 host, including its different
installation directory. They do not describe installation into the Rust client.

A plugin changes how Retrocycles RCL looks, shows something more on screen, or helps you practise. This is everything you need to make one and share it.

## Make one in five minutes

You need the game, a text editor and [Python](https://www.python.org/downloads/) 3.8 or later. Get this repository (the green **Code** button, then **Download ZIP**, and unpack it), open a terminal in its folder and type:

```
python tools/rclp.py new look sea-blue
```

That makes `plugins/sea-blue` with two files in it. Open `plugins/sea-blue/palette.json` and change a colour. Then check and pack it:

```
python tools/rclp.py check plugins/sea-blue
python tools/rclp.py pack plugins/sea-blue
```

`check` names anything that is wrong. `pack` writes `sea-blue-1.0.0.rclp`.

Now try it in the game:

1. On Windows, press Windows+R, type `%APPDATA%\Retrocycles RCL Client` and press Enter. (If you start the game with `--userdatadir`, open that folder instead.)
2. Open `var` in it, and make a folder called `plugins` there if there is none.
3. Copy the package there and rename it to **`sea-blue.rclp`**: the id, without the version.
4. Start the game, open **plugins**, choose yours and switch it on.

After a change, pack it again, copy it over the old one and restart the game.

## Three kinds

| Kind | What it is | Where it works | Start with |
| --- | --- | --- | --- |
| `look` | Colours, pictures, sounds, languages. No code | Wherever the server allows plugins | `new look <id>` |
| `interface` | A script that draws on screen or adds a page | Wherever the server allows plugins | `new interface <id>` |
| `tool` | A script that also sees where the cycles are | Local games only | `new tool <id>` |

The id is 2 to 40 of `a-z`, `0-9` and `-`. It can't be changed once the plugin is shared.

## plugin.json

| Key | What to write |
| --- | --- |
| `id` | the same as the folder's name |
| `name` | what players see, up to 40 characters |
| `version` | three numbers. Every change you share needs a higher one |
| `api` | `1` |
| `kind` | `look`, `interface` or `tool` |
| `author` | you, up to 80 characters |
| `licence` | such as `MIT` for a script or `CC0-1.0` for pictures. Only share what you made or may share |
| `summary` | one line, up to 160 characters |
| `hooks` | what it changes (a look) or when it is called (a script), from the tables below |
| `permissions` | what a script uses, from the table below. `[]` for a look |

## Looks

A look replaces the game's own file of the same path. Put the file in your plugin's folder under that path and name its slot in `hooks`.

| In `hooks` | Files | What they are |
| --- | --- | --- |
| `palette` | `palette.json` | the interface's colours |
| `texture` | `textures/...`, not `textures/ui/` | PNG pictures, such as `textures/floor.png` |
| `sound` | `sound/...` | WAV sounds |
| `language` | `language/*.txt` | a language. The game switches to the one you bring |

The originals are in the game's own folder. Copy one from there and change it, so its size and name are right. Fonts can't be changed.

The usual pale or dark open arena draws no floor, sky or wall pictures, so a look that changes those shows nothing there. They show in the old grid arena: put the line `RCL_CLEAN_ARENA 0` in `autoexec.cfg`, in the same `var` folder as `plugins`. Say so in your `summary`.

A language is a new file, such as `language/welsh.txt`. Its first line is `language Welsh`, and each line after that is the name of a text, a space and the text. The names are in the game's `language/english_base.txt`. A text you leave out stays English. A line that starts with `include` is refused, so take it out if you copied a file that has one.

`palette.json` gives `"#RRGGBB"` for any of: `canvas`, `surface`, `surfaceRaised`, `surfaceSelected`, `borderSubtle`, `borderStrong`, `textPrimary`, `textSecondary`, `accent`, `onAccent`, `danger`. Leave out the ones you don't change.

## Scripts

A script is one file, `main.lua`, in [Lua 5.4](https://www.lua.org/manual/5.4/). It has to be source text: compiled Lua is refused. The game calls the functions you name in `hooks`. This one shows your score:

```lua
function on_frame_hud()
    local me = game.me()
    if me then
        draw.text(40, 40, "score " .. me.score, 24, "#FFFFFF")
    end
end
```

with `"hooks": ["on_frame_hud"]` and `"permissions": ["hud", "game"]`.

### Hooks

| Function | Called | Permission |
| --- | --- | --- |
| `on_load()` | once, when the plugin is switched on | |
| `on_frame_hud()` | every frame of a game. The only place to draw | `hud` |
| `on_round_start()`, `on_round_end()` | as they say | |
| `on_death(name, own)` | when a cycle dies. `own` is true if it was yours | |
| `on_chat_show(name, line)` | before a chat line is shown. `line` is all of it, with the name and colour codes such as `0xFF0000`. Return a text of up to 500 bytes to show that instead, `false` to hide it, or nothing | `chat` |
| `on_menu()` | when the player opens the plugin's page | `menu` |
| `on_settings()` | when the player opens its settings | `menu` |

### `draw`, with the permission `hud`

Positions count from the top left. The screen is 1080 high unless the window is small. A colour is `"#RRGGBB"`, and light text gets a soft shadow. `alpha` goes from 0 to 1 and can be left out. A frame can have 2,000 of these calls.

| Function | |
| --- | --- |
| `draw.width()`, `draw.height()` | the screen's size |
| `draw.text(x, y, text, size, colour, alpha, align)` | `y` is the middle of the line; `align` is `"left"`, `"centre"` or `"right"` |
| `draw.text_width(text, size)` | how wide it would be |
| `draw.rect(x, y, w, h, colour, alpha)` | a filled box |
| `draw.line(x0, y0, x1, y1, width, colour, alpha)` | a line |

### `game`, with the permission `game`

| Function | Gives |
| --- | --- |
| `game.time()` | seconds in the round, or `nil` outside one |
| `game.me()` | `nil`, or a table with `name`, `alive`, `score`, `ping` (in milliseconds) and, while you are alive, `speed`, `rubber` and `brakes` (0 to 1) |
| `game.players()` | a list of tables with `name`, `team`, `score`, `alive`, `own` |
| `game.fps()` | the frame rate |

### `settings`, with the permission `settings`

`settings.get(key, default)` and `settings.set(key, value)` keep up to 64 values between games. A key is up to 32 of `a-z`, `0-9` and `_`. A value is a number, `true`, `false` or a text of up to 200 bytes.

### `menu`, with the permission `menu`

Only inside `on_menu` and `on_settings`, up to 40 rows. Rows with a key change a setting, so they need the permission `settings` too.

| Function | |
| --- | --- |
| `menu.text(label)` | a line of text |
| `menu.button(label, action)` | calls the function `action` |
| `menu.toggle(label, key, default)` | on or off |
| `menu.number(label, key, default, min, max, step)` | a number |
| `menu.choice(label, key, default, { "a", "b" })` | one of several |

A block the player can move:

```lua
function on_settings()
    menu.number("height", "y", 100, 0, 1000, 20)
end

function on_frame_hud()
    draw.text(40, settings.get("y", 100), game.fps() .. " fps", 24, "#FFFFFF")
end
```

with `"hooks": ["on_settings", "on_frame_hud"]` and `"permissions": ["menu", "settings", "hud", "game"]`.

### `practice`, with the permission `practice`

For the kind `tool` only. `practice.cycles()` gives a list of tables with `name`, `own`, `alive`, `x`, `y`, `dx`, `dy` and `speed`.

### And everywhere

- `log(text)` writes a line to the console.
- Text is Latin-1, as everywhere in the game, so a letter such as `é` is one byte (`"\xE9"`) in a script.
- `plugin.id` and `plugin.version` are your own.
- Of Lua's library there are `string`, `table`, `math` and the basic functions such as `pairs`, `pcall` and `tostring`. There is no `io`, `os`, `require`, `load`, `debug`, `package`, `coroutine` or `utf8`, and `string` has no `dump`, `pack`, `packsize` or `unpack`.

## What a plugin can't do

It can't steer, read keys, open files, use the network, or tell you on a server where anyone is.

The game switches a script off, and says why in the console, when it:

- has an error
- takes more than half a millisecond a frame over two seconds, or more than 8 ms in one call (50 ms in `on_load`)
- uses more than 32 MB of memory

A package can be 8 MB, with up to 256 files and 32 MB unpacked.

If the game crashes while it starts with plugins on, it starts the next time with all of them off.

## When it doesn't work

| What you see | Try |
| --- | --- |
| It isn't on the plugins page | Restart the game. The file has to be `var/plugins/<id>.rclp`, with the id from `plugin.json` |
| It is there but does nothing | Is it switched on? A script only draws during a game, and a tool only in a local one |
| It switched itself off | Open the console. It names the plugin and the line of the script |
| `attempt to index a nil value (global 'game')` | The permission is missing in `plugin.json` |

## Share it

1. Fork this repository on GitHub and add your folder `plugins/<id>`. Only the source goes in, not the `.rclp`.
2. Run `python tools/rclp.py check all`.
3. Open a pull request. The same check runs there, and someone reads the plugin before it is merged.

It is then on every player's plugins page. To update it, change the files, raise `version` and open another pull request.

**Ranked servers** may allow only plugins that were reviewed for fair play. Ask for that review in the pull request. It holds for that version only, so an update is reviewed again.
