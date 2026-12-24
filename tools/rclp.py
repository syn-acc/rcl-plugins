#!/usr/bin/env python3
"""Tools for RCL plugins. Needs Python 3.8 or later.

  rclp.py new <kind> <id>          a new plugin from a template, in plugins/<id>
  rclp.py check <folder or .rclp>  says what is wrong with it, if anything
  rclp.py pack <folder> [<out>]    checks it and writes <out>/<id>-<version>.rclp

For whoever keeps the list (needs "pip install cryptography"):
  rclp.py keygen <private.pem>     makes a signing key and prints its public half
  rclp.py publish <private.pem>    packs plugins/ into packages/, writes list.txt
"""
import hashlib, io, json, os, re, shutil, struct, sys, zipfile, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = 1
MOST_PACKAGE = 8000000
MOST_UNPACKED = 32000000
MOST_FILES = 256
MOST_SCRIPT = 256000
KINDS = ('look', 'interface', 'tool')
SCRIPT = 'main.lua'
# a hook, and the permission it needs
HOOKS = {'on_load': None, 'on_frame_hud': 'hud', 'on_menu': 'menu', 'on_round_start': None, 'on_round_end': None,
         'on_death': None, 'on_chat_show': 'chat', 'on_settings': 'menu'}
PERMISSIONS = ('hud', 'game', 'chat', 'menu', 'settings', 'practice')
# a slot of a look, and the files it brings
SLOTS = {'palette': r'palette\.json', 'texture': r'textures/(?!ui/).+\.png', 'sound': r'sound/.+\.wav',
         'language': r'language/(?!languages\.)[^/]+\.txt'}
COLOURS = ('canvas', 'surface', 'surfaceRaised', 'surfaceSelected', 'borderSubtle', 'borderStrong',
           'textPrimary', 'textSecondary', 'accent', 'onAccent', 'danger')
# what the game's tables are called in a script, for a look at whether it asked for them
TABLES = {'draw': 'hud', 'game': 'game', 'menu': 'menu', 'settings': 'settings', 'practice': 'practice'}
EXTRA = r'(README|LICENCE|LICENSE)(\.txt|\.md)?'
TEXT = {'name': 40, 'author': 80, 'licence': 80, 'summary': 160}
DEVICES = re.compile(r'(con|prn|aux|nul|com\d|lpt\d)(\..*)?$', re.I)
TAG = b'RCL plugins 1 '


def folder_files(folder):
    files = {}
    for at, folders, names in os.walk(folder):
        folders[:] = [f for f in folders if not f.startswith('.')]
        for name in names:
            path = os.path.join(at, name)
            if not name.startswith('.'):
                with open(path, 'rb') as f:
                    files[os.path.relpath(path, folder).replace(os.sep, '/')] = f.read()
    return files


def package_files(data):
    """what is in a .rclp, without trusting a word of it"""
    files, total = {}, 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if len(z.infolist()) > MOST_FILES:
            raise ValueError('more than %d files' % MOST_FILES)
        for info in z.infolist():
            if info.is_dir():
                continue
            if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise ValueError('%s is packed in a way the game does not read' % info.filename)
            with z.open(info) as f:
                body = f.read(MOST_UNPACKED - total + 1)
            total += len(body)
            if total > MOST_UNPACKED:
                raise ValueError('more than %d MB unpacked' % (MOST_UNPACKED // 1000000))
            if info.filename in files:
                raise ValueError('%s is in it twice' % info.filename)
            files[info.filename] = body
    return files


def script_problems(script, kind, hooks, permissions):
    if script is None:
        return ['there is no %s' % SCRIPT]
    wrong = []
    if len(script) > MOST_SCRIPT:
        wrong.append('%s is longer than %d bytes' % (SCRIPT, MOST_SCRIPT))
    if script[:1] == b'\x1b' or b'\0' in script:
        return wrong + ['%s has to be source text' % SCRIPT]
    # comments and texts are not code; this is a reminder for the maker, the game itself is what stops a script
    code = re.sub(r'--\[(=*)\[.*?\]\1\]|--[^\n]*|\[(=*)\[.*?\]\2\]|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', ' ',
                  script.decode('utf-8', 'replace'), flags=re.S)
    for hook in hooks:
        if hook not in HOOKS:
            continue
        if not re.search(r'\bfunction\s+%s\s*\(|(?<![.\w])%s\s*=[^=]' % (hook, hook), code):
            wrong.append('"hooks" has "%s", but %s has no function of that name' % (hook, SCRIPT))
        if HOOKS[hook] and HOOKS[hook] not in permissions:
            wrong.append('%s needs "%s" in "permissions"' % (hook, HOOKS[hook]))
    for hook in HOOKS:
        if hook not in hooks and re.search(r'\bfunction\s+%s\s*\(' % hook, code):
            wrong.append('%s has %s, which is never called unless "hooks" has it too' % (SCRIPT, hook))
    for table, permission in TABLES.items():
        if permission not in permissions and re.search(r'(?<![.\w:])%s\s*\.\s*[a-z]' % table, code) and \
                not re.search(r'\blocal\s+%s\b' % table, code):
            wrong.append('%s uses %s, which needs "%s" in "permissions"' % (SCRIPT, table, permission))
    if 'practice' in permissions and kind != 'tool':
        wrong.append('only a tool can have the permission "practice"')
    return wrong


def palette_problems(body):
    try:
        palette = json.loads(body.decode('utf-8'))
    except ValueError as e:
        return ['palette.json cannot be read: %s' % e]
    if not isinstance(palette, dict):
        return ['palette.json is not an object: { ... }']
    return ['palette.json: there is no colour called "%s", only: %s' % (n, ', '.join(COLOURS)) for n in palette if n not in COLOURS] + \
        ['palette.json: "%s" has to be a colour such as "#33AAFF"' % n for n, c in palette.items()
         if not isinstance(c, str) or not re.fullmatch(r'#[0-9A-Fa-f]{6}', c)]


def language_problems(name, body):
    # the game also takes a quoted or an escaped word, so only plain words may come first
    for number, line in enumerate(re.split(rb'\r\n|\r|\n', body), 1):
        word = line.split(None, 1)[:1]
        if not word or word[0][:1] == b'#':
            continue
        if word[0] == b'include':
            return ['%s, line %d: a language file may not include another' % (name, number)]
        if not re.fullmatch(rb'[A-Za-z0-9_-]+', word[0]):
            return ['%s, line %d: the first word may only have letters, digits, _ and -' % (name, number)]
    return []


def problems(files):
    """(what is wrong, plugin.json or None)"""
    wrong = []
    if 'plugin.json' not in files:
        return ['there is no plugin.json at the top'], None
    try:
        info = json.loads(files['plugin.json'].decode('utf-8'))
        if not isinstance(info, dict):
            raise ValueError('it is not an object: { ... }')
    except ValueError as e:
        return ['plugin.json cannot be read: %s' % e], None

    if type(info.get('api')) is int and info['api'] in (2, 3, 4, 5, 6):
        from rclp_api2 import problems as api2_problems
        return api2_problems(files, info)

    id, version = info.get('id'), info.get('version')
    if not isinstance(id, str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,39}', id) or DEVICES.match(id):
        wrong.append('"id" has to be 2 to 40 of a-z, 0-9 and -')
    if not isinstance(version, str) or not re.fullmatch(r'[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}', version):
        wrong.append('"version" has to be three numbers, such as "1.0.0"')
    if info.get('api') is True or info.get('api') != API:
        wrong.append('"api" has to be %d' % API)
    kind = info.get('kind')
    if kind not in KINDS:
        wrong.append('"kind" has to be one of: %s' % ', '.join(KINDS))
    for key, most in TEXT.items():
        if not isinstance(info.get(key), str) or not info[key].strip():
            wrong.append('"%s" is missing' % key)
        elif len(info[key].encode('utf-8', 'replace')) > most:
            wrong.append('"%s" is longer than %d characters (one with an accent counts as two or more)' % (key, most))
        elif re.search(r'[\x00-\x1f\x7f]', info[key]):
            wrong.append('"%s" has to be one line of plain text' % key)
    hooks, permissions = info.get('hooks'), info.get('permissions')
    for key, value, known in (('hooks', hooks, SLOTS if kind == 'look' else HOOKS), ('permissions', permissions, PERMISSIONS)):
        if not isinstance(value, list) or not all(isinstance(one, str) for one in value):
            wrong.append('"%s" has to be a list of words: [ ... ]' % key)
            return wrong, info
        if len(set(value)) < len(value):
            wrong.append('"%s" has the same word twice' % key)
        for one in value:
            if one not in known:
                wrong.append('"%s" has "%s", which is none of: %s' % (key, one, ', '.join(known)))
    for key in info:
        if key not in ('id', 'version', 'api', 'kind', 'hooks', 'permissions') + tuple(TEXT):
            wrong.append('"%s" is not something plugin.json has' % key)

    if kind == 'look':
        if permissions:
            wrong.append('a look plugin has no code, so "permissions" has to be []')
        for slot in hooks:
            if slot in SLOTS and not any(re.fullmatch(SLOTS[slot], name) for name in files):
                wrong.append('"hooks" has "%s", but there is no file for it' % slot)
    elif kind in KINDS:
        wrong += script_problems(files.get(SCRIPT), kind, hooks, permissions)

    for name, body in files.items():
        if len(name) > 100 or not re.fullmatch(r'[A-Za-z0-9_./-]+', name) or \
                any(not part or part[0] == '.' or part[-1] == '.' or DEVICES.match(part) for part in name.split('/')):
            wrong.append('%s: a file name is at most 100 letters, digits, _, - and dots, and no dot comes first or last' % name)
        elif name == 'plugin.json' or re.fullmatch(EXTRA, name) or (name == SCRIPT and kind != 'look'):
            pass
        elif kind != 'look':
            wrong.append('%s: a script plugin is plugin.json and %s only' % (name, SCRIPT))
        elif name.endswith(('.lua', '.luau')):
            wrong.append('%s: a look plugin has no code' % name)
        elif name.lower().endswith(('.ttf', '.fnt', '.ttc', '.otf')):
            wrong.append('%s: a look cannot bring fonts' % name)
        else:
            slot = [s for s in SLOTS if re.fullmatch(SLOTS[s], name)]
            if not slot:
                wrong.append('%s: the game has no use for a file there' % name)
            elif slot[0] not in hooks:
                wrong.append('%s: "hooks" has to have "%s" for it' % (name, slot[0]))
        if name.endswith('.png') and body[:8] != b'\x89PNG\r\n\x1a\n':
            wrong.append('%s is not a PNG picture' % name)
        if name.endswith('.wav') and (body[:4] != b'RIFF' or body[8:12] != b'WAVE'):
            wrong.append('%s is not a WAV sound' % name)
        if re.fullmatch(SLOTS['language'], name):
            wrong += language_problems(name, body)
    if 'palette.json' in files:
        wrong += palette_problems(files['palette.json'])
    lower = [n.lower() for n in files]
    if len(set(lower)) != len(lower):
        wrong.append('two files have the same name but for capitals')
    if len(files) > MOST_FILES:
        wrong.append('more than %d files' % MOST_FILES)
    if sum(map(len, files.values())) > MOST_UNPACKED:
        wrong.append('more than %d MB unpacked' % (MOST_UNPACKED // 1000000))
    return wrong, info


def load(path):
    """(files, plugin.json, its problems) of a folder or a package"""
    try:
        if os.path.isdir(path):
            files = folder_files(path)
        else:
            if os.path.getsize(path) > MOST_PACKAGE:
                return {}, None, ['it is larger than %d MB' % (MOST_PACKAGE // 1000000)]
            with open(path, 'rb') as f:
                files = package_files(f.read())
    except (OSError, ValueError, RuntimeError, EOFError, struct.error, zlib.error,
            zipfile.BadZipFile, zipfile.LargeZipFile) as e:
        return {}, None, ['it cannot be read: %s' % e]
    wrong, info = problems(files)
    return files, info, wrong


def packed(files):
    """the same files give the same package"""
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(files, key=lambda n: (n != 'plugin.json', n)):
            info = zipfile.ZipInfo(name, (2000, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, files[name])
    return out.getvalue()


def stop(path, wrong):
    print('%s: %d to fix' % (path, len(wrong)))
    for one in wrong:
        print('  - ' + one)
    sys.exit(1)


def pack(path):
    files, info, wrong = load(path)
    data = b'' if wrong else packed(files)
    if len(data) > MOST_PACKAGE:
        wrong = ['the package is larger than %d MB' % (MOST_PACKAGE // 1000000)]
    if wrong:
        stop(path, wrong)
    return data, info, files


def new(kind, id):
    source, target = os.path.join(ROOT, 'templates', kind), os.path.join(ROOT, 'plugins', id)
    if kind not in KINDS:
        sys.exit('the kind is one of: %s' % ', '.join(KINDS))
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,39}', id) or DEVICES.match(id):
        sys.exit('the id has to be 2 to 40 of a-z, 0-9 and -')
    if os.path.exists(target):
        sys.exit('there is a %s already' % target)
    shutil.copytree(source, target)
    place = os.path.join(target, 'plugin.json')
    with open(place, encoding='utf-8') as f:
        text = f.read().replace('my-plugin', id).replace('My plugin', id.replace('-', ' ').capitalize()[:32])
    with open(place, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('made %s' % target)


def everything():
    """every plugin of the repository, checked against its folder, the list and the reviews"""
    plugins, wrong = [], []
    home = os.path.join(ROOT, 'plugins')
    for id in sorted(os.listdir(home)):
        if os.path.isdir(os.path.join(home, id)):
            files, info, bad = load(os.path.join(home, id))
            if not bad and info['id'] != id:
                bad = ['its "id" is %s, so its folder has to be too' % info['id']]
            if not bad:
                data = packed(files)
                kept = os.path.join(ROOT, 'packages', '%s-%s.rclp' % (id, info['version']))
                if len(data) > MOST_PACKAGE:
                    bad = ['the package is larger than %d MB' % (MOST_PACKAGE // 1000000)]
                elif os.path.exists(kept):
                    with open(kept, 'rb') as f:
                        data = f.read()
                    if package_files(data) != files:
                        bad = ['version %s is out already and is not this: give it a higher "version"' % info['version']]
                plugins.append((info, data))
            wrong += ['%s: %s' % (id, one) for one in bad]
    old = {p['id']: p for p in listed()['plugins']}
    for info, _ in plugins:
        was = old.get(info['id'])
        if was and [int(n) for n in was['version'].split('.')] > [int(n) for n in info['version'].split('.')]:
            wrong.append('%s: version %s is out, and %s is lower' % (info['id'], was['version'], info['version']))
    return plugins, wrong


def listed():
    try:
        with open(os.path.join(ROOT, 'list.txt'), 'rb') as f:
            return json.loads(f.read().split(b'\n', 1)[1].decode('utf-8'))
    except FileNotFoundError:
        return {'serial': 0, 'plugins': []}


def point(key):
    n = key.public_key().public_numbers()
    return (n.x.to_bytes(32, 'big') + n.y.to_bytes(32, 'big')).hex()


def keygen(path):
    from cryptography.hazmat.primitives import serialization as s
    from cryptography.hazmat.primitives.asymmetric import ec
    key = ec.generate_private_key(ec.SECP256R1())
    with open(path, 'xb') as f:
        f.write(key.private_bytes(s.Encoding.PEM, s.PrivateFormat.PKCS8, s.NoEncryption()))
    print(point(key))


def publish(path):
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
    with open(path, 'rb') as f:
        key = serialization.load_pem_private_key(f.read(), None)
    plugins, wrong = everything()
    if wrong:
        stop('plugins', wrong)
    with open(os.path.join(ROOT, 'reviewed.json'), encoding='utf-8') as f:
        reviewed = json.load(f)
    entries = []
    os.makedirs(os.path.join(ROOT, 'packages'), exist_ok=True)
    for info, data in plugins:
        with open(os.path.join(ROOT, 'packages', '%s-%s.rclp' % (info['id'], info['version'])), 'wb') as f:
            f.write(data)
        entry = {k: info[k] for k in ('id', 'version', 'api', 'kind', 'permissions') + tuple(TEXT) if k in info}
        entry.update(size=len(data), sha256=hashlib.sha256(data).hexdigest(),
                     ranked=info['version'] in reviewed.get(info['id'], []))
        entries.append(entry)
    text = json.dumps({'serial': listed()['serial'] + 1, 'plugins': entries}, indent=1).encode('ascii')
    r, t = decode_dss_signature(key.sign(TAG + text, ec.ECDSA(hashes.SHA256())))
    with open(os.path.join(ROOT, 'list.txt'), 'wb') as f:
        f.write(TAG + (r.to_bytes(32, 'big') + t.to_bytes(32, 'big')).hex().encode() + b'\n' + text)
    print('listed %d, %d of them for ranked servers; signed by %s' %
          (len(entries), sum(e['ranked'] for e in entries), point(key)))


def main(args):
    if args[:1] == ['new'] and len(args) == 3:
        new(*args[1:])
    elif args == ['check', 'all']:
        plugins, wrong = everything()
        if wrong:
            stop('plugins', wrong)
        print('%d plugins, nothing to fix' % len(plugins))
    elif args[:1] == ['check'] and len(args) == 2:
        data, info, _ = pack(args[1])
        print('%s %s: nothing to fix, %d KB' % (info['id'], info['version'], (len(data) + 1023) // 1024))
    elif args[:1] == ['pack'] and len(args) in (2, 3):
        data, info, _ = pack(args[1])
        out = os.path.join(args[2] if len(args) == 3 else '.', '%s-%s.rclp' % (info['id'], info['version']))
        with open(out, 'wb') as f:
            f.write(data)
        print('wrote %s' % out)
    elif args[:1] == ['keygen'] and len(args) == 2:
        keygen(args[1])
    elif args[:1] == ['publish'] and len(args) == 2:
        publish(args[1])
    else:
        sys.exit(__doc__)


main(sys.argv[1:])
