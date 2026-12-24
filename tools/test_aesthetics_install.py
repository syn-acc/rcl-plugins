#!/usr/bin/env python3
"""Exercise copy, local rescan, enable, restart, disable and re-enable in the real client.

Run under Xvfb with --wine on Linux. Uses an isolated profile; no user's settings.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    parser.add_argument('--wine')
    parser.add_argument('--out', type=Path, default=ROOT/'dist/install-api6')
    args = parser.parse_args()
    profile = args.out/'profile'
    if profile.exists():
        raise SystemExit('Use a new output directory: the install profile must start empty.')
    (profile/'plugins').mkdir(parents=True)
    shutil.copyfile(args.exe, profile/'rcl.exe')
    (profile/'user.cfg').write_text('KEYS_IMPORTED 1\nCAMERA_IMPORTED 1\nFULLSCREEN 0\n')
    version = json.loads((ROOT/'plugins/modern-ui/plugin.json').read_text())['version']
    package = ROOT/f'dist/modern-ui-{version}.rclp'
    results = []

    def sequence(keys, start=2.0):
        events = []
        for key in keys:
            events.extend([f'{start:.3f} k{key}', f'{start+.025:.3f} n{key}'])
            start += .22
        return events, start

    def run(name, events, duration, enabled, copy_at_ready=False):
        command = ([args.wine] if args.wine else []) + [str((profile/'rcl.exe').resolve()),
            '--menu', '--shot', name+'.bmp', str(duration), '--size', '1280x720']
        if events:
            command += ['--script', ';'.join(events)]
        log = args.out/(name+'.log')
        with log.open('wb') as stream:
            process = subprocess.Popen(command, cwd=profile, stdout=stream, stderr=subprocess.STDOUT)
            try:
                if copy_at_ready:
                    deadline = time.monotonic()+90
                    while not (profile/'ready.bmp').exists():
                        if process.poll() is not None or time.monotonic()>deadline:
                            raise RuntimeError('The empty client did not reach its copy checkpoint')
                        time.sleep(.01)
                    # Atomic copy after startup scan; discovery must use Load Again.
                    shutil.copyfile(package, profile/'modern-ui.copy')
                    (profile/'modern-ui.copy').replace(profile/'plugins/modern-ui.rclp')
                if process.wait(timeout=120):
                    raise RuntimeError(name+': client failed')
            finally:
                if process.poll() is None:
                    process.kill(); process.wait()
        status = log.read_text(errors='replace').splitlines()
        assert 'capture screen main scores=false' in status, (name, status)
        assert f'capture native-font={str(enabled).lower()}' in status, (name, status)
        assert ('capture plugin modern-ui running' in status) == enabled, (name, status)
        assert 'capture preferences fps=360 floor=3 floor-filter=9987 bike=9987' in status
        assert not (profile/'plugins/modern-ui').exists(), 'A development folder masked the package'
        if copy_at_ready or enabled:
            assert (profile/'plugins/modern-ui.rclp').read_bytes() == package.read_bytes()
        for bitmap in profile.glob('*.bmp'):
            Image.open(bitmap).save(args.out/(bitmap.stem+'.png')); bitmap.unlink()
        results.append({'case':name, 'plugin_running':enabled, 'script':events,
            'exe_sha256':hashlib.sha256(args.exe.read_bytes()).hexdigest(),
            'plugin_sha256':hashlib.sha256(package.read_bytes()).hexdigest()})
        (args.out/'install.json').write_text(json.dumps(results, indent=2)+'\n')
        print('passed '+name, flush=True)

    dismiss, _ = sequence([13], .4)
    run('empty-client', dismiss, 3, False)
    events = dismiss + ['1.5 =ready.bmp']
    keys, at = sequence([40]*6+[13], 3)
    events += keys + [f'{at+.3:.3f} =before-rescan.bmp']
    # Empty list: Find More, Load Again. Rescan preserves focus on Load Again,
    # now below the newly discovered plugin and Find More.
    keys, at = sequence([40,13,38,38,13,13,27,27], at+.7)
    run('copy-rescan-enable', events+keys, at+1.3, True, copy_at_ready=True)
    run('restart-enabled', [], 3, True)
    keys, at = sequence([40,13]+[40]*3+[13,13,13,27,27,27])
    run('disable-keeps-package', keys, at+1.3, False)
    run('restart-disabled', dismiss, 3, False)
    keys, at = sequence([40]*6+[13,13,13,27,27])
    run('reenable', dismiss+keys, at+1.3, True)
    run('restart-reenabled', [], 3, True)


if __name__ == '__main__':
    main()
