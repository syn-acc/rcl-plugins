#!/usr/bin/env python3
"""Package committed Aesthetics sources, with a complete, verified integration patch.

Does not upload anything. Run after native/distribution/capture checks and commits.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
BASE = 'ba14b0773762a730147ba99f151c52e493a38b30'
REFERENCE = '7eb28e1d69f1f85f46f11c02a709e96c961b15bc'
FILES = {
    'build.rs': 'Build Lua and DirectWrite shims; link dwrite',
    'src/native_font.c': 'DirectWrite font opening, metrics and rasterization',
    'src/native_font.rs': 'Native glyph lifecycle, pixel geometry and bounded atlas cache',
    'src/gl.rs': 'Glyph atlas subimage uploads',
    'src/render.rs': 'Native font cache and independent font sampling',
    'src/text.rs': 'Native metrics, fitting, cursor, alignment and drawing',
    'src/win.rs': 'Per-monitor DPI handling and menu-motion preference',
    'src/menu.rs': 'Menu controls, preserved selection, graphics proxies and navigation',
    'src/menu/skin.rs': 'Plugin menu geometry, typography, motion, help and hit targets',
    'src/browser.rs': 'Skinned browser discovery, selection, search and bookmarks',
    'src/browser/skin.rs': 'Source browser presentation, loading trail and controls',
    'src/cfg.rs': 'Display drafts, camera smoothing and semantic graphics selectors',
    'src/defaults.cfg': 'Opt-in glance settings and fresh 360 FPS default',
    'src/camera.rs': 'Live preference application and source glance offsets',
    'src/audio.rs': 'Game/menu balance and watched-rider turn gain',
    'src/hud.rs': 'Stable player IDs, resource gauges and native font scoreboard fitting',
    'src/main.rs': 'Rendering/input integration, effects, audio, camera and diagnostics',
    'src/plug/pack.rs': 'API 2–6 acceptance and metadata validation',
    'src/plug/look.rs': 'Fonts/sound/layout/preset composition and restoration; wall alpha',
    'src/plug/script.rs': 'Drawing/menu/game APIs, bounded caches and optional API 3 services',
    'src/plug/app.rs': 'Snapshots, draw dispatch, menu rebuilding and live presets',
    'src/plug/mod.rs': 'Lifecycle, callback diagnostics, presets and optional web dispatch',
    'src/plug/http.rs': 'Catalogue API acceptance and optional API 3 HTTP methods',
    'src/plug/credentials.rs': 'Optional API 3 Windows Credential Manager support; unused by Aesthetics',
}
SUPPORT = {
    '.github/workflows/test.yml': ('ci', 'Build, pack, native validation and package acceptance'),
    '.gitignore': ('repository', 'Exclude generated Python cache'),
    'CREDITS.md': ('documentation', 'Source and asset attribution'),
    'PLUGINS.md': ('documentation', 'Complete host API contract'),
    'README.md': ('documentation', 'Compatibility and installation'),
    'docs/DEVLOG.md': ('documentation', 'Change history'),
    'docs/competitive-ui-validation.md': ('historical-evidence', 'Earlier combined preview validation'),
    'src/plug/aesthetics_acceptance.rs': ('test', 'Packed plugin lifecycle, budgets, scoreboard and rendering'),
    'src/plug/test/packages.py': ('test', 'Malformed-package fixture generator'),
    'tools/build_competitive_ui.py': ('historical-tool', 'Earlier combined generator; do not run over current package'),
}


def classify(path):
    if path in FILES:
        return 'client-runtime', FILES[path]
    if path in SUPPORT:
        return SUPPORT[path]
    if path.startswith('plugins/modern-ui/'):
        return 'plugin-copy', 'Bundled package source/asset; tests use this folder; runtime can use standalone .rclp'
    if path.startswith('tools/testdata/competitive-'):
        return 'test-fixture', 'Historical API regression fixture; not installed in the released plugin'
    if path.startswith('tools/competitive_'):
        return 'historical-tool', 'Earlier combined preview tooling; not a runtime dependency'
    if path.startswith('docs/evidence/competitive-ui/'):
        return 'historical-evidence', 'Earlier combined preview capture/log; not final-release acceptance'
    raise ValueError('Unclassified client change: '+path)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(repo, *args, **kwargs):
    return subprocess.check_output(['git', '-C', str(repo), *args], **kwargs)


def textgit(repo, *args):
    return git(repo, *args).decode().strip()


def write_zip(path, files):
    with ZipFile(path, 'w', ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(files.items()):
            item = ZipInfo(name, (2020, 1, 1, 0, 0, 0))
            item.compress_type = ZIP_DEFLATED
            item.external_attr = 0o100644 << 16
            z.writestr(item, data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host', type=Path)
    parser.add_argument('--exe', type=Path)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    host = args.host.resolve()
    info = json.loads((ROOT/'plugins/modern-ui/plugin.json').read_text())
    version = info['version']
    out = args.out or ROOT/f'dist/release-{version}'
    if out.exists() and any(out.iterdir()):
        raise SystemExit('Output must be empty; never overwrite release artifacts implicitly')
    out.mkdir(parents=True, exist_ok=True)
    for repo in [host, ROOT]:
        assert not textgit(repo, 'status', '--porcelain'), 'Uncommitted source: '+str(repo)
    client = textgit(host, 'rev-parse', 'HEAD')
    plugin = textgit(ROOT, 'rev-parse', 'HEAD')
    tree = textgit(host, 'rev-parse', 'HEAD^{tree}')
    subprocess.run(['git', '-C', str(host), 'merge-base', '--is-ancestor', BASE, client], check=True)
    exe = args.exe or host/'target/x86_64-pc-windows-gnu/release/rcl.exe'
    packed = ROOT/f'dist/modern-ui-{version}.rclp'
    with ZipFile(packed) as z:
        package_files = {n:z.read(n) for n in z.namelist()}
    source_files = {str(f.relative_to(ROOT/'plugins/modern-ui')):f.read_bytes()
        for f in (ROOT/'plugins/modern-ui').rglob('*') if f.is_file()}
    assert package_files == source_files, 'Package differs from committed canonical source'
    for name, data in source_files.items():
        assert (host/'plugins/modern-ui'/name).read_bytes() == data, 'Host copy mismatch: '+name
    metadata = {'plugin_version':version, 'plugin_api':info['api'], 'stock_base':BASE,
        'client_source':client, 'client_tree':tree, 'plugin_source':plugin,
        'reference':REFERENCE, 'fresh_max_fps':360,
        'rcl_exe_sha256':sha(exe.read_bytes()), 'plugin_sha256':sha(packed.read_bytes())}
    patch = git(host, 'diff', '--binary', '--full-index', '--no-renames', BASE, client)
    with tempfile.TemporaryDirectory(prefix='aesthetics-index-') as temp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(temp)/'index'))
        git(host, 'read-tree', BASE, env=env)
        git(host, 'apply', '--cached', '--binary', '-', input=patch, env=env)
        assert git(host, 'write-tree', env=env).decode().strip() == tree, 'Patch tree differs'
    changes = []
    for line in textgit(host, 'diff', '--name-status', '--no-renames', BASE, client).splitlines():
        status, path = line.split('\t')
        category, purpose = classify(path)
        entry = {'path':path, 'status':status, 'category':category, 'purpose':purpose}
        for label, commit, missing in [('before',BASE,status=='A'), ('after',client,status=='D')]:
            if missing:
                entry[label] = None
            else:
                data = git(host, 'show', commit+':'+path)
                entry[label] = {'git_blob':textgit(host, 'rev-parse', commit+':'+path),
                    'bytes':len(data), 'sha256':sha(data)}
        changes.append(entry)
    inventory = {'build':metadata, 'patch_sha256':sha(patch), 'patch_reproduces_client_tree':True,
        'counts':dict(sorted(Counter(c['category'] for c in changes).items())),
        'client_changes':changes, 'package_files':[
            {'path':name, 'bytes':len(data), 'sha256':sha(data)} for name,data in sorted(package_files.items())]}
    encode = lambda value:(json.dumps(value, indent=2)+'\n').encode()
    guide = (ROOT/'docs/aesthetics-client-integration.md').read_bytes()
    integration = {'client.patch':patch, 'changes.json':encode(inventory),
        'INTEGRATION.md':guide, 'build.json':encode(metadata)}
    write_zip(out/f'Retrocycles-Aesthetics-{version}-integration.zip', integration)
    (out/'build.json').write_bytes(encode(metadata))
    (out/'modern-ui.rclp').write_bytes(packed.read_bytes())
    name = f'Retrocycles-Aesthetics-{version}-windows-x86_64'
    readme = f'''Retrocycles Aesthetics {version} - Windows x86_64 test bundle

Extract the whole folder and run rcl.exe. The matching API {info['api']} client
and enabled aesthetics package are included. No compilation is needed.
Upgrade an older preview by replacing BOTH rcl.exe and plugins/modern-ui.rclp
while the game is closed. Keep your user.cfg and plugin settings.

New: floor/bike labels work immediately without rewriting imported settings;
fresh client profiles default to 360 FPS. Existing saved caps are preserved.
To change an existing cap: Settings > Visuals > Display > Frame rate limit > 360 > Apply.
Includes the previous scoreboard without K/D, suppressed visual explosions,
larger menu type, modern sound balance and camera minimap toggle.

Plugin management: Settings > Plugins outside a game. Load Again scans local
packages; Find More searches the signed online catalogue. Back/Escape closes
menus without uninstalling. A development plugins/modern-ui/ folder overrides
the package and should be moved aside. Use This Plugin: Off disables the skin.

Jamie/Syn: read INTEGRATION.md. The release includes a complete baseline patch,
per-file inventory and corresponding client source. Stock API 2 and earlier
preview executables must be updated; this package alone cannot supply native
host features. Standard-client release and signed-catalogue publication still
require maintainer integration. No competitive account/profile/queue UI is included.

Validation: Windows executable run under Wine 11. Physical Windows DPI, audio,
GPU frame pacing and mouse feel require target-machine testing. The native
console layout remains; the C++ import wizard is absent. Server restrictions apply.

Client source: https://github.com/jamie-legg/armagetronad-rust/tree/{client}
Plugin source: https://github.com/jamie-legg/rcl-plugins/tree/{plugin}
Evidence: https://github.com/jamie-legg/rcl-plugins/blob/{plugin}/docs/aesthetics-{version}-validation.md

Client and source-derived presentation: GPL-2.0-or-later; see COPYING,
AUTHORS, CREDITS.md and licenses/. Manrope is OFL-1.1.
'''
    bundle = {'rcl.exe':exe.read_bytes(), 'plugins/modern-ui.rclp':packed.read_bytes(),
        'user.cfg':b'RCL_PLUGINS_ON modern-ui\nKEYS_IMPORTED 1\nCAMERA_IMPORTED 1\nFULLSCREEN 0\n',
        'build.json':encode(metadata), 'README.txt':readme.encode(), 'INTEGRATION.md':guide}
    for f in ['AUTHORS', 'COPYING', 'CREDITS.md']:
        bundle[f] = (host/f).read_bytes()
    for source, dest in [('OFL.txt','Manrope-OFL.txt'), ('CREDITS.txt','Modern-UI-CREDITS.txt'), ('LICENSE.txt','Modern-UI-LICENSE.txt')]:
        bundle['licenses/'+dest] = source_files[source]
    write_zip(out/(name+'.zip'), {name+'/'+n:b for n,b in bundle.items()})
    subprocess.run(['git', '-C', str(host), 'archive', '--format=zip',
        f'--prefix=Retrocycles-Aesthetics-{version}-client-source/',
        '-o', str(out/f'Retrocycles-Aesthetics-{version}-client-source.zip'), client], check=True)
    assets = sorted(p for p in out.iterdir() if p.is_file())
    (out/'SHA256SUMS.txt').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in assets))
    print(json.dumps({'build':metadata, 'client_changed_files':len(changes),
        'categories':inventory['counts'], 'package_files':len(package_files)}, indent=2))


if __name__ == '__main__':
    main()
