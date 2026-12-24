"""Catalogue-side checks for the standard Rust client's API 2–6 packages.

The native client's --plugin-check remains the authoritative asset validator.
API 1's validator and catalogue signature format are unchanged.
"""
import json
import re

PERMISSIONS = {'hud','game','chat','settings','menu','sound','web','server','join','config','practice'}
TABLES = {'draw':'hud','game':'game','settings':'settings','menu':'menu','sound':'sound',
          'web':'web','server':'server','practice':'practice'}
TEXT = {'name':40,'author':80,'licence':80,'summary':160}
DEVICES = re.compile(r'(con|prn|aux|nul|com\d|lpt\d)(\..*)?$',re.I)


def problems(files, info):
    wrong=[]
    def bad(message): wrong.append(message)
    if not isinstance(info.get('id'),str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,39}',info['id']) or DEVICES.fullmatch(info['id']):
        bad('"id" has to be 2 to 40 of a-z, 0-9 and -')
    if not isinstance(info.get('version'),str) or not re.fullmatch(r'\d{1,6}\.\d{1,6}\.\d{1,6}',info['version']):
        bad('"version" has to be three numbers')
    for key,limit in TEXT.items():
        value=info.get(key)
        if not isinstance(value,str) or not value.strip() or len(value)>limit or re.search(r'[\x00-\x1f\x7f]',value):
            bad(f'"{key}" needs one line of 1 to {limit} characters')
    permissions=info.get('permissions',[])
    if not isinstance(permissions,list) or len(permissions)>20 or any(not isinstance(p,str) or p not in PERMISSIONS for p in permissions):
        bad('"permissions" contains an unknown API 2–6 permission')
        permissions=[]
    if len(set(permissions))!=len(permissions): bad('duplicate permission')
    hosts=info.get('hosts',[])
    if not isinstance(hosts,list) or len(hosts)>20 or any(not isinstance(h,str) or not re.fullmatch(r'[a-zA-Z0-9.-]+',h) or '/' in h for h in hosts):
        bad('"hosts" must contain host names')
        hosts=[]
    if ('web' in permissions)!=bool(hosts): bad('web permission and hosts must be provided together')
    allowed={'id','version','api','permissions','hosts','needs','actions'}|set(TEXT)
    for key in info:
        if key not in allowed: bad(f'"{key}" is not an API 2–6 manifest field')
    for field in ['needs','actions']:
        if field in info and (not isinstance(info[field],list) or len(info[field])>20): bad(f'"{field}" must be a list of at most 20 items')
    for name,body in files.items():
        if len(name)>100 or not re.fullmatch(r'[A-Za-z0-9_./-]+',name) or any(not p or p.startswith('.') or p.endswith('.') or DEVICES.fullmatch(p) for p in name.split('/')):
            bad(f'{name}: invalid package path')
        if name.endswith('.png') and not body.startswith(b'\x89PNG\r\n\x1a\n'): bad(f'{name}: not a PNG')
        if name.endswith('.wav') and (body[:4]!=b'RIFF' or body[8:12]!=b'WAVE'): bad(f'{name}: not a WAV')
        if name.endswith(('.exe','.dll','.settings','.undo','.pem','.key')) or name=='user.cfg': bad(f'{name}: runtime or private files cannot be packaged')
    names=[name.lower() for name in files]
    if len(names)!=len(set(names)): bad('two files have the same name but for capitals')
    if len(files)>256: bad('more than 256 files')
    if sum(map(len,files.values()))>32000000: bad('more than 32 MB unpacked')
    script=files.get('main.lua')
    if script is not None:
        if len(script)>256000 or script.startswith(b'\x1b') or b'\0' in script: bad('main.lua must be source text of at most 256000 bytes')
        code=re.sub(r'--[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', ' ',script.decode('utf-8','replace'))
        for table,permission in TABLES.items():
            if re.search(r'\b'+table+r'\s*\.',code) and permission not in permissions: bad(f'main.lua uses {table}, which needs "{permission}"')
    for name in ['style.json','arena.json']:
        if name in files:
            try:
                if not isinstance(json.loads(files[name]),dict): bad(f'{name}: expected an object')
            except (ValueError,UnicodeError): bad(f'{name}: invalid JSON')
    return wrong, info
