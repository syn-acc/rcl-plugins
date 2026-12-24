#!/usr/bin/env python3
"""Distribution, asset provenance and scope checks for the separated plugins."""
import hashlib
import json
from pathlib import Path
import subprocess
import struct
import sys
import tempfile
import unittest
import zipfile
from rclp_api2 import problems

ROOT=Path(__file__).resolve().parents[1]
PLUGIN=ROOT/'plugins/modern-ui'


class Distribution(unittest.TestCase):
    def files(self):
        return {str(p.relative_to(PLUGIN)).replace('\\','/'):p.read_bytes()
                for p in PLUGIN.rglob('*') if p.is_file()}

    def test_aesthetics_is_offline_and_has_no_competitive_routes(self):
        files=self.files()
        info=json.loads(files['plugin.json'])
        self.assertEqual(problems(files,info)[0],[])
        self.assertEqual(info['api'],6)
        self.assertNotIn('web',info['permissions'])
        self.assertNotIn('credentials',info['permissions'])
        for forbidden in [b'web.',b'credentials.',b'leaderboards',b':profile',b':board_',b'menu.canvas',b'menu.go']:
            self.assertNotIn(forbidden,files['main.lua']+files['menus.txt'])
        self.assertTrue(all(not n.startswith(('images/flags/','images/medals/')) for n in files))

    def test_original_assets_match_the_recorded_hashes(self):
        for name,entry in json.loads((PLUGIN/'ASSETS.json').read_text())['files'].items():
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256((PLUGIN/name).read_bytes()).hexdigest(),entry['sha256'])

    def test_artwork_stays_within_the_standard_host_pixel_budget(self):
        pixels=0
        for name,body in self.files().items():
            if name.endswith('.png'):
                width,height=struct.unpack('>II',body[16:24])
                self.assertLessEqual(max(width,height),2048)
                pixels+=width*height
        self.assertLessEqual(pixels,32000000)
        self.assertEqual(len(list((PLUGIN/'images').glob('replay-[0-9]*.png'))),0)
        self.assertEqual(len(list((PLUGIN/'images').glob('camera-*.png'))),5)
        self.assertEqual(len(list((PLUGIN/'images').glob('wall-*.png'))),4)
        self.assertIn(b'draw.lines', (PLUGIN/'main.lua').read_bytes())

    def test_competitive_prototype_is_separate_and_not_catalogued(self):
        p=ROOT/'prototypes/rcl-competitive'
        info=json.loads((p/'plugin.json').read_text())
        self.assertEqual(info['id'],'rcl-competitive')
        self.assertEqual(info['api'],3)
        self.assertNotIn('modern-ui',(p/'main.lua').read_text())
        self.assertFalse((ROOT/'plugins/rcl-competitive').exists())
        self.assertTrue((p/'src/hud.lua').is_file())

    def test_api2_rejects_runtime_files_and_missing_permissions(self):
        files=self.files()
        info=json.loads(files['plugin.json'])
        self.assertTrue(problems(dict(files,**{'user.cfg':b'PLAYER_1 example'}),info)[0])
        self.assertTrue(problems(files,dict(info,permissions=[]))[0])
        self.assertTrue(problems(files,dict(info,permissions=['hud','web']))[0])

    def test_package_is_reproducible_and_installs_with_the_plain_id(self):
        with tempfile.TemporaryDirectory() as temp:
            command=[sys.executable,str(ROOT/'tools/rclp.py'),'pack',str(PLUGIN),temp]
            subprocess.run(command,check=True,capture_output=True)
            info=json.loads((PLUGIN/'plugin.json').read_text())
            out=Path(temp)/f"modern-ui-{info['version']}.rclp"
            before=out.read_bytes()
            subprocess.run(command,check=True,capture_output=True)
            self.assertEqual(before,out.read_bytes())
            with zipfile.ZipFile(out) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(json.loads(z.read('plugin.json'))['id'],'modern-ui')
                self.assertEqual(set(z.namelist()),set(self.files()))


if __name__=='__main__': unittest.main()
