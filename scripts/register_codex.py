"""Register Scribamentis; preserve unrelated settings and migrate the owned old key."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

ROOT=Path(__file__).resolve().parents[1]

def owned_entry(entry,root):
    command=entry.get('command');args=entry.get('args')
    if not isinstance(command,str)or Path(command).resolve()!=(root/'.venv/Scripts/python.exe').resolve():return False
    return args==['-m','scriba.server']or(isinstance(args,list)and len(args)==3 and args[:2]==['-X','utf8']and
           isinstance(args[2],str)and Path(args[2]).resolve()==(root/'scripts/mcp_entry.py').resolve())


def rename_registration(text,root):
    parsed=tomllib.loads(text);servers=parsed.get('mcp_servers',{})
    for name in ('scribamentis','scriba'):
        if name in servers and not owned_entry(servers[name],root):raise ValueError(f'Existing {name} server points elsewhere; no changes made.')
    if 'scribamentis'in servers and 'scriba'in servers:raise ValueError('Both registrations exist; reconcile explicitly instead of dropping settings.')
    result=re.sub(r'(?m)^(\s*\[mcp_servers\.)scriba(?=\.|\])',r'\g<1>scribamentis',text)
    if 'scriba'in servers and 'scribamentis'not in tomllib.loads(result).get('mcp_servers',{}):raise ValueError('Unsupported quoted legacy table spelling; preserve config for manual migration.')
    expected=dict(servers)
    if 'scriba'in expected:expected['scribamentis']=expected.pop('scriba')
    if 'scribamentis'not in expected:
        entry={'command':str(root/'.venv/Scripts/python.exe'),'args':['-X','utf8',str(root/'scripts/mcp_entry.py')]};expected['scribamentis']=entry
        result+='\n[mcp_servers.scribamentis]\ncommand = '+json.dumps(entry['command'])+'\nargs = '+json.dumps(entry['args'])+'\n'
    match=re.search(r'(?m)^\s*\[mcp_servers\.scribamentis\][ \t]*$',result)
    if not match:raise ValueError('Supported application table not found; no changes made.')
    end=re.search(r'(?m)^\s*\[',result[match.end():]);stop=match.end()+end.start()if end else len(result);block=result[match.end():stop]
    expected['scribamentis']=dict(expected['scribamentis'])
    # Canonicalize a moved project's own paths, including a former junction.
    canonical={'command':str(root/'.venv/Scripts/python.exe')}
    if expected['scribamentis'].get('args',[])[:2]==['-X','utf8']:
        canonical['args']=['-X','utf8',str(root/'scripts/mcp_entry.py')]
    cwd=expected['scribamentis'].get('cwd')
    if cwd and Path(cwd).resolve()==root.resolve():canonical['cwd']=str(root)
    for key,value in canonical.items():
        if expected['scribamentis'].get(key)!=value:
            encoded=json.dumps(value)
            block,count=re.subn(r'(?m)^'+key+r'\s*=.*$',lambda match:key+' = '+encoded,block)
            if count!=1:raise ValueError('Cannot safely canonicalize own transport field: '+key)
            expected['scribamentis'][key]=value
    for key,value in [('startup_timeout_sec',30),('tool_timeout_sec',1800)]:
        if key not in expected['scribamentis']:block+='\n'+f'{key} = {value}'+'\n'
        expected['scribamentis'].setdefault(key,value)
    result=result[:match.end()]+block+result[stop:]
    actual=tomllib.loads(result);others=dict(parsed);others.pop('mcp_servers',None);actual_others=dict(actual);actual_others.pop('mcp_servers',None)
    if actual_others!=others or actual.get('mcp_servers',{})!=expected:raise ValueError('Unrelated or existing server settings changed; no changes made.')
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--unregister',action='store_true');args=parser.parse_args()
    if args.unregister:
        subprocess.run(['codex','mcp','remove','scribamentis'],check=True)
        print('Remove the user skill folder separately if it is no longer needed.')
        return
    codex_root=Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))
    path=codex_root/'config.toml';text=path.read_text(encoding='utf-8-sig')if path.exists()else''
    result=rename_registration(text,ROOT)
    source=ROOT/'.agents'/'skills'/'scribamentis'/'SKILL.md'
    if not source.is_file():raise ValueError('Canonical Scribamentis skill missing; no registration changes made.')
    backup=path.with_name('config.toml.scribamentis-backup-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    if path.exists():shutil.copyfile(path,backup)
    temp=path.with_suffix('.scribamentis-tmp');temp.write_text(result,encoding='utf-8');temp.replace(path)
    # Discoverable user skill supports use from the separate genealogy project.
    skill_dir=codex_root/'skills'/'scribamentis'
    skill_dir.mkdir(parents=True,exist_ok=True)
    dest=skill_dir/'SKILL.md'
    if dest.exists() and dest.read_bytes()!=source.read_bytes():
        shutil.copyfile(dest,skill_dir/('SKILL.md.before-'+backup.name))
    shutil.copyfile(source,dest)
    legacy=(codex_root/'skills'/'scriba'/'SKILL.md').resolve()
    if not legacy.is_relative_to((codex_root/'skills').resolve()):raise ValueError('Legacy skill path escapes skill root.')
    if legacy.exists():legacy.rename(legacy.with_name('SKILL.md.before-'+backup.name))
    print(json.dumps({'registered':'scribamentis','backup':str(backup),'skill':str(dest),'restart_required':True}))

if __name__=='__main__':main()
