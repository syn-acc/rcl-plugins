#!/usr/bin/env python3
"""python tools/test_rclp.py: what rclp.py has to let through and what it has to stop."""
import io, json, os, shutil, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
LOOK = {'id': 'a-look', 'name': 'A', 'version': '1.0.0', 'api': 1, 'kind': 'look', 'author': 'a', 'licence': 'MIT',
        'summary': 's', 'hooks': ['palette'], 'permissions': []}
SCRIPT = dict(LOOK, kind='interface', hooks=['on_frame_hud'], permissions=['hud'])
PALETTE = b'{"accent": "#112233"}'
MAIN = b'function on_frame_hud() draw.text(1, 1, "game.me", 9, "#FFFFFF") end -- practice.cycles'
RUST = {'id':'rust-ui','name':'Rust UI','version':'1.0.0','api':2,'author':'a',
        'licence':'MIT','summary':'s','permissions':['hud']}
PNG = b'\x89PNG\r\n\x1a\n'


def files(info, **more):
    return dict({'plugin.json': json.dumps(info).encode()}, **{k.replace('__', '/').replace('_dot_', '.'): v for k, v in more.items()})


def look(**more):
    return files(dict(LOOK, **more), palette_dot_json=PALETTE)


def language(text):
    return files(dict(LOOK, hooks=['language']), language__mine_dot_txt=text)


def script(main=MAIN, **more):
    return files(dict(SCRIPT, **more), main_dot_lua=main)


# what it is, its files, a part of what has to be said about it ('' for nothing)
CASES = [
    ('a Rust API 2 skin', files(RUST, main_dot_lua=MAIN), ''),
    ('a Rust API 5 skin', files(dict(RUST,api=5), main_dot_lua=MAIN), ''),
    ('a Rust API 6 skin', files(dict(RUST,api=6), main_dot_lua=MAIN), ''),
    ('API 2 needs its draw permission', files(dict(RUST,permissions=[]), main_dot_lua=MAIN), 'needs'),
    ('a look', look(), ''),
    ('a script', script(), ''),
    ('a tool', script(b'function on_load() practice.cycles() end', kind='tool', hooks=['on_load'], permissions=['practice']), ''),
    ('a texture', files(dict(LOOK, hooks=['texture']), textures__floor_dot_png=PNG), ''),
    ('its own table called game', script(b'local game = {} function on_frame_hud() game.x = 1 end'), ''),
    ('no plugin.json', {'palette.json': PALETTE}, 'no plugin.json'),
    ('broken plugin.json', {'plugin.json': b'{'}, 'cannot be read'),
    ('plugin.json that is a list', {'plugin.json': b'[]'}, 'not an object'),
    ('an id with a path', look(id='../evil'), '"id"'),
    ('an id Windows keeps', look(id='con'), '"id"'),
    ('a version with letters', look(version='1.0b'), '"version"'),
    ('another api', look(api=99), '"api"'),
    ('an api that is no number', look(api=True), '"api"'),
    ('no licence', look(licence=''), '"licence"'),
    ('a name too long in bytes', look(name='\u00e9' * 21), '"name"'),
    ('a name on two lines', look(name='a\nb'), 'one line'),
    ('a permission twice', script(permissions=['hud', 'hud']), 'twice'),
    ('a misspelt key', look(permisions=[]), 'permisions'),
    ('an unknown kind', look(kind='mod'), '"kind"'),
    ('an unknown hook', script(hooks=['on_key']), 'on_key'),
    ('an unknown permission', script(permissions=['hud', 'network']), 'network'),
    ('hooks that are a word', look(hooks='palette'), 'list of words'),
    ('a look with a script', dict(look(), **{'main.lua': MAIN}), 'no code'),
    ('a slot without its file', look(hooks=['palette', 'sound']), 'sound'),
    ('a file without its slot', dict(look(), **{'textures/floor.png': PNG}), '"texture"'),
    ('a colour there is none of', files(LOOK, palette_dot_json=b'{"pink": "#112233"}'), 'pink'),
    ('a colour that is a name', files(LOOK, palette_dot_json=b'{"accent": "red"}'), 'accent'),
    ('a picture that is none', files(dict(LOOK, hooks=['texture']), textures__floor_dot_png=b'GIF89a'), 'not a PNG'),
    ('a font', dict(look(), **{'textures/mine.ttf': b'\0\1\0\0'}), 'cannot bring fonts'),
    ('a font in capitals', dict(look(), **{'fonts/mine.FNT': b'x'}), 'cannot bring fonts'),
    ('the slot for fonts', look(hooks=['palette', 'font']), '"font"'),
    ('a language', language(b'# mine\r\nlanguage Mine\r\n\r\ninclude_help\tincludes\r\nmenu include this'), ''),
    ('the list of languages', files(dict(LOOK, hooks=['language']), language__languages_dot_txt=b'language Mine'), 'no use for'),
    ('a language that includes', language(b'language Mine\ninclude mine.txt'), 'may not include'),
    ('the same, further in', language(b'language Mine\r \t include\tmine.txt'), 'may not include'),
    ('the same in quotes', language(b'language Mine\n"include" mine.txt'), 'first word'),
    ('the same after an empty word', language(b'language Mine\n"" include mine.txt'), 'first word'),
    ('the same with an escape', language(b'language Mine\n\\include mine.txt'), 'first word'),
    ('the same before a zero byte', language(b'language Mine\ninclude\0x mine.txt'), 'first word'),
    ('no script', files(SCRIPT), 'no main.lua'),
    ('a compiled script', script(b'\x1bLua' + b'T' * 40), 'source text'),
    ('a script with zero bytes', script(MAIN + b'\0'), 'source text'),
    ('a script too long', script(MAIN + b' ' * 256000), 'longer than'),
    ('a hook without a function', script(b'-- function on_frame_hud()'), 'no function of that name'),
    ('a function that is no hook', script(MAIN + b'\nfunction on_death() end'), 'never called'),
    ('a permission forgotten', script(b'function on_frame_hud() local me = game.me() end'), '"game"'),
    ('a hook without its permission', script(b'function on_chat_show() end', hooks=['on_chat_show']), '"chat"'),
    ('practice in an interface', script(permissions=['hud', 'practice']), 'only a tool'),
    ('a program along with it', dict(script(), **{'evil.exe': b'MZ'}), 'evil.exe'),
    ('a hidden file', None, 'no dot comes first'),
    ('a file outside', None, '../'),
    ('two files but for capitals', None, 'capitals'),
    ('a bomb', None, 'MB unpacked'),
    ('no zip', None, 'cannot be read'),
    ('a damaged zip', None, 'cannot be read'),
    ('another way of packing', None, 'packed in a way'),
]


def package(names, how=zipfile.ZIP_DEFLATED):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', how) as z:
        for name, body in names.items():
            z.writestr(name, body)
    return out.getvalue()


RAW = {'a hidden file': package(dict(look(), **{'.x/palette.json': b'{}'})),
       'a file outside': package(dict(look(), **{'../palette.json': b'{}'})),
       'two files but for capitals': package(dict(look(), **{'Palette.json': PALETTE})),
       'a bomb': package(dict(look(), **{'palette.json': b' ' * 40000000})),
       'no zip': b'hello',
       'a damaged zip': package({'plugin.json': PALETTE * 9}).replace(b'plugin.json', b'plugin.json' + b'\xff' * 6, 1),
       'another way of packing': package(look(), zipfile.ZIP_LZMA)}


def main():
    home = tempfile.mkdtemp()
    wrong = 0

    def run(*args):
        p = subprocess.run([sys.executable, os.path.join(home, 'tools', 'rclp.py'), *args], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, cwd=home)
        return p.returncode, p.stdout

    def judge(what, good, said):
        nonlocal wrong
        wrong += not good
        print(('ok    ' if good else 'WRONG ') + what + ('' if good else '\n' + said))

    def write(folder, names):
        for name, body in names.items():
            at = os.path.join(folder, *name.split('/'))
            os.makedirs(os.path.dirname(at), exist_ok=True)
            with open(at, 'wb') as f:
                f.write(body)

    try:
        for name in ('tools', 'templates'):
            shutil.copytree(os.path.join(HERE, '..', name), os.path.join(home, name), ignore=shutil.ignore_patterns('__pycache__'))
        os.mkdir(os.path.join(home, 'plugins'))
        write(home, {'reviewed.json': b'{"a-look": ["1.0.0"]}'})

        for i, (what, names, part) in enumerate(CASES):
            path = os.path.join(home, 'case%d' % i)
            if names is None:
                write(home, {'case%d' % i: RAW[what]})
            else:
                write(path, names)
            code, said = run('check', path)
            judge(what, (code == 0 and 'nothing to fix' in said) if not part else
                  (code == 1 and part in said and 'Traceback' not in said), said)
        for kind in ('look', 'interface', 'tool'):
            run('new', kind, 'new-' + kind)
            code, said = run('check', 'plugins/new-' + kind)
            judge('the template for a %s' % kind, code == 0, said)
            shutil.rmtree(os.path.join(home, 'plugins', 'new-' + kind))

        write(os.path.join(home, 'plugins', 'a-look'), look())
        write(os.path.join(home, 'plugins', 'bb'), look(id='cc'))
        code, said = run('check', 'all')
        judge('a folder with another name than the id', code == 1 and 'folder' in said, said)
        shutil.rmtree(os.path.join(home, 'plugins', 'bb'))
        write(os.path.join(home, 'plugins', 'rust-ui'), files(RUST, main_dot_lua=MAIN))
        try:
            import cryptography
        except ImportError:
            print('      (signing is not tested: no "cryptography")')
            cryptography = None
        if cryptography:
            run('keygen', 'key.pem')
            code, said = run('keygen', 'key.pem')
            judge('a key is not written over', code != 0, said)

            def listed():
                with open(os.path.join(home, 'list.txt'), 'rb') as f:
                    return json.loads(f.read().split(b'\n', 1)[1].decode())
            code, said = run('publish', 'key.pem')
            judge('publish', code == 0 and listed()['serial'] == 1 and listed()['plugins'][0]['ranked'], said)
            judge('API 1 and API 2 share the catalogue format',
                  [entry['api'] for entry in listed()['plugins']] == [1,2], said)
            write(os.path.join(home, 'plugins', 'a-look'), {'palette.json': b'{}'})
            code, said = run('check', 'all')
            judge('a change without a new version', code == 1 and 'out already' in said, said)
            write(os.path.join(home, 'plugins', 'a-look'), look(version='0.9.0'))
            code, said = run('check', 'all')
            judge('a lower version', code == 1 and 'lower' in said, said)
            write(os.path.join(home, 'plugins', 'a-look'), look(version='1.0.1'))
            code, said = run('publish', 'key.pem')
            judge('an update is not reviewed by itself', code == 0 and listed()['serial'] == 2 and not listed()['plugins'][0]['ranked'], said)
    finally:
        shutil.rmtree(home, ignore_errors=True)
    print('%d wrong' % wrong)
    return 1 if wrong else 0


sys.exit(main())
