#!/usr/bin/env python3
"""Capture the aesthetics package with the real Windows executable.

Run under Xvfb on Linux, or directly on Windows. Profiles are isolated.
The motion case requires the operating system menu-animation preference enabled.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe',type=Path)
    parser.add_argument('--wine')
    parser.add_argument('--only',nargs='+',help='Capture only these named cases')
    parser.add_argument('--out',type=Path,default=ROOT/'dist/captures-api6')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    profile=args.out/'profile'
    (profile/'plugins').mkdir(parents=True,exist_ok=True)
    shutil.copyfile(args.exe,profile/'rcl.exe')
    version=json.loads((ROOT/'plugins/modern-ui/plugin.json').read_text())['version']
    shutil.copyfile(ROOT/f'dist/modern-ui-{version}.rclp',profile/'plugins/modern-ui.rclp')
    cases={
        'motion':([],[],True,(800,600),'main'),
        'home':([],[],True,(1920,1080),'main'),
        'home-small':([],[],True,(800,600),'main'),
        'settings':([1],[],True,(800,600),'mui_settings'),
        'display':([1,1,0],[],True,(800,600),'display'),
        'fps-default':([1,1,0],[],True,(800,600),'display'),
        'graphics-initial':([1,1,2],[],True,(1280,720),'mui_graphics'),
        'graphics-clear':([1,1,2],[],True,(1280,720),'mui_graphics'),
        'graphics-filtered':([1,1,2],[],True,(1280,720),'mui_graphics'),
        'player':([1,0],[],True,(1280,720),'player'),
        'camera':([1,1,1],[],True,(1280,720),'camera'),
        'cameras':([1,1,1,0],[],True,(1280,800),'plugin:modern-ui:cameras'),
        'walls':([1,1,2,0],[],True,(1280,800),'plugin:modern-ui:walls'),
        'hud-settings':([1,1,1,8],[],True,(800,600),'hud'),
        'browser':([0,0],[],True,(1280,800),'browser'),
        'help':([2],[],True,(1280,800),'plugin:modern-ui:help'),
        'help-small':([2],[],True,(800,600),'plugin:modern-ui:help'),
        'help-turns':([2],[40],True,(800,600),'plugin:modern-ui:help'),
        'help-rubber':([2],[40,40],True,(800,600),'plugin:modern-ui:help'),
        'font-small':([1,1,0],[40,40,40,40,13],True,(800,600),'display'),
        'plugin-return':([1,3],[27,27],True,(1280,720),'main'),
        'practice':([],[],False,(1280,720),'game'),
        'scoreboard':([],[],False,(1280,720),'game'),
        'pause':([],[],False,(1280,720),'main'),
        'minimap-off':([1,1,1],[40]*7+[13]+[27]*4,False,(1280,720),'game'),
        'minimap-on':([1,1,1],[40]*7+[13,13]+[27]*4,False,(1280,720),'game'),
        'settings-large':([1],[],True,(1280,800),'mui_settings'),
        'home-small-font':([],[],True,(800,600),'main'),
        'pause-cameras':([1,1,1,0],[],False,(1280,800),'plugin:modern-ui:cameras'),
        'camera-applied':([1,1,1,0],[40,40,13,40,40,40,13],False,(1280,800),'plugin:modern-ui:cameras'),
        'wall-applied':([1,1,2,0],[40,13,40,40,40,13],False,(1280,800),'plugin:modern-ui:walls'),
        'glass-game':([1,1,2,0],[40,13,40,40,40,13,27,27,27,27,27],False,(1280,800),'game'),
    }
    results=[]
    if args.only:
        unknown=set(args.only)-set(cases)
        if unknown: parser.error('unknown cases: '+', '.join(sorted(unknown)))
        previous=args.out/'captures.json'
        if previous.exists():
            results=[r for r in json.loads(previous.read_text()) if r['name'] not in args.only]
    for name,(path,keys,menu,size,screen) in cases.items():
        if args.only and name not in args.only: continue
        config='RCL_PLUGINS_ON modern-ui\nKEYS_IMPORTED 1\nCAMERA_IMPORTED 1\nFULLSCREEN 0\n'
        if name!='fps-default': config+='MAX_FPS 60\n'
        if name=='graphics-clear': config+='FLOOR_DETAIL 0\nTEXTURE_MODE_2 -1\n'
        if name=='graphics-filtered': config+='FLOOR_DETAIL 1\nTEXTURE_MODE_2 9728\n'
        (profile/'user.cfg').write_text(config)
        if name=='home-small-font':
            with (profile/'user.cfg').open('a') as f: f.write('RCL_PLUGIN_PRESET_MODERN-UI font.small\n')
        events=[]
        at=1.3
        def press(key):
            nonlocal at
            events.extend([f'{at:.3f} k{key}',f'{at+.025:.3f} n{key}'])
            at+=.17
        if name.startswith('pause') or name in ('camera-applied','wall-applied','glass-game','minimap-off','minimap-on'):
            at=2.0
            press(27)
            at+=.3
        for row in path:
            for key in [40]*row+[13]: press(key)
            at+=.2
        for key in keys:
            press(key)
            at+=.2
        if name=='scoreboard': events.append('2.0 d15')
        if name=='browser': events.append('1.75 =browser-loading.bmp')
        if name=='motion':
            events=['0.15 =motion-enter.bmp','0.90 =motion-before.bmp',f'1.00 m{110+(315<<16)}',
                    '1.05 =motion-hover-05.bmp','1.10 =motion-hover-10.bmp','1.20 =motion-hover-20.bmp','1.50 =motion-hover-50.bmp']
        duration=max(6 if name=='practice' else 3,at+1.2)
        if name=='browser':duration=max(duration,10)
        bitmap=profile/f'{name}.bmp'
        command=([args.wine] if args.wine else [])+[str((profile/'rcl.exe').resolve()),'--shot',bitmap.name,str(duration),'--size',f'{size[0]}x{size[1]}']
        if menu: command.append('--menu')
        if events: command.extend(['--script',';'.join(events)])
        # Wine's background processes can retain a captured stdout pipe after
        # the game exits. A file records the same output without waiting for
        # unrelated process handles to close.
        log=args.out/f'{name}.log'
        with log.open('wb') as output:
            response=subprocess.run(command,cwd=profile,stdout=output,stderr=subprocess.STDOUT,timeout=120)
        if response.returncode or not bitmap.is_file(): raise SystemExit(f'{name}: capture failed')
        status=log.read_text(errors='replace').splitlines()
        expected=f'capture screen {screen} scores={str(name=="scoreboard").lower()}'
        if expected not in status or 'capture plugin modern-ui running' not in status or 'capture native-font=true' not in status:
            raise SystemExit(f'{name}: unexpected screen or inactive plugin; see log')
        if name=='camera-applied' and 'capture camera mode=1 fov=50' not in status:
            raise SystemExit('applied preset did not update the active camera')
        if name in ('graphics-initial','graphics-clear','graphics-filtered','fps-default'):
            cap=360 if name=='fps-default' else 60
            floor,bike={'graphics-clear':(0,-1),'graphics-filtered':(1,9728)}.get(name,(3,9987))
            expected=f'capture preferences fps={cap} floor={floor} floor-filter=9987 bike={bike}'
            if expected not in status: raise SystemExit(name+': unexpected initial preferences')
        if name in ('wall-applied','glass-game'):
            cfg=(profile/'user.cfg').read_text()
            if 'wall.glass' not in cfg or 'TEXTURE_MODE_1 9729' not in cfg:
                raise SystemExit('applied wall preset did not persist')
        if name in ('minimap-off','minimap-on'):
            cfg=(profile/'user.cfg').read_text().splitlines()
            wanted='HUD_MAP '+str(int(name=='minimap-on'))
            if wanted not in cfg: raise SystemExit('minimap toggle did not persist: '+name)
        Image.open(bitmap).save(args.out/f'{name}.png')
        bitmap.unlink()
        if name=='browser':
            loading=profile/'browser-loading.bmp'
            if loading.exists():
                Image.open(loading).save(args.out/'browser-loading.png')
                loading.unlink()
        if name=='motion':
            motion=[]
            for frame in sorted(profile.glob('motion-*.bmp')):
                img=Image.open(frame).convert('RGB')
                img.save(args.out/(frame.stem+'.png'))
                if frame.stem.startswith('motion-hover-'):
                    rows=[y for y in range(250,345) for x in range(75,83) if (lambda c:c[0]>180 and c[1]>180 and c[2]<100)(img.getpixel((x,y)))]
                    if not rows:raise SystemExit('motion: focus marker missing')
                    motion.append((frame.stem,sum(rows)/len(rows)))
                frame.unlink()
            ys=[y for _,y in motion]
            # Thresholded raster coverage can shift the centroid by less than one pixel.
            if len(set(ys))<3 or ys[-1]-ys[0]<5 or any(b+1<a for a,b in zip(ys,ys[1:])):
                raise SystemExit(f'motion: expected gradual downward focus movement: {motion}')
            (args.out/'motion.json').write_text(json.dumps(motion,indent=2)+'\n')
        results.append({'name':name,'size':size,'script':events,'duration':duration,'exe_sha256':hashlib.sha256(args.exe.read_bytes()).hexdigest()})
        # Preserve completed cases if a graphics session is interrupted.
        (args.out/'captures.json').write_text(json.dumps(results,indent=2)+'\n')
        print(f'captured {name}',flush=True)
    (args.out/'captures.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__': main()
