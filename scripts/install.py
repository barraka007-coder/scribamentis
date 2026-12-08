"""Windows bootstrap. All Python packages go into project virtual environments."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]

def run(*args):
    print('>',*map(str,args),flush=True)
    subprocess.run(list(map(str,args)),cwd=ROOT,check=True)

def install(name,commands,refresh=False):
    folder=ROOT/name; python=folder/'Scripts'/'python.exe'
    marker=folder/'scriba-runtime.json'
    if marker.is_file() and not refresh:
        print(f'{name}: already installed; --refresh to reinstall',flush=True)
        return python
    if not python.is_file(): run(sys.executable,'-m','venv',folder)
    for packages,index in commands:
        cmd=[python,'-m','pip','install','--disable-pip-version-check',*packages]
        if index: cmd+=['--index-url',index]
        run(*cmd)
    frozen=subprocess.check_output([str(python),'-m','pip','freeze'],text=True,encoding='utf-8')
    marker.write_text(json.dumps({'created_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'pip_freeze':frozen},indent=2),encoding='utf-8')
    return python

def hardware():
    command="[pscustomobject]@{os=(Get-CimInstance Win32_OperatingSystem|Select-Object Caption,TotalVisibleMemorySize,FreePhysicalMemory);cpu=(Get-CimInstance Win32_Processor|Select-Object Name,NumberOfCores,NumberOfLogicalProcessors);gpu=(Get-CimInstance Win32_VideoController|Select-Object Name,AdapterRAM,DriverVersion)}|ConvertTo-Json -Depth 5"
    try: result=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',command],text=True,encoding='utf-8',errors='replace',timeout=30))
    except Exception as exc: result={'hardware_probe_error':str(exc)}
    result['disk_free_bytes']=shutil.disk_usage(ROOT).free
    print(json.dumps(result,ensure_ascii=True,indent=2),flush=True)
    out=ROOT/'docs'/'evidence'; out.mkdir(parents=True,exist_ok=True)
    (out/'hardware.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return result

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--cuda',action='store_true'); parser.add_argument('--refresh',action='store_true'); parser.add_argument('--core-only',action='store_true'); parser.add_argument('--download',action='store_true')
    args=parser.parse_args()
    if sys.version_info[:2]!=(3,12): raise SystemExit('Použijte Python 3.12 (64 bit). Python 3.14 není ověřen.')
    hardware()
    if shutil.disk_usage(ROOT).free<6*1024**3: raise SystemExit('Pro prostředí je potřeba alespoň 6 GiB volného místa; váhy se kontrolují zvlášť.')
    cpu='https://download.pytorch.org/whl/cpu'
    index='https://download.pytorch.org/whl/cu126' if args.cuda else cpu
    core_lock=ROOT/'requirements-core.lock.txt'
    core_commands=[(['-r',str(core_lock)],None),(['--no-deps','-e','.'],None)] if core_lock.exists() else [(['-e','.','pytest'],None)]
    core=install('.venv',core_commands,args.refresh)
    if not args.core_only:
        trocr_packages=['-r',str(ROOT/'requirements-trocr.lock.txt')] if not args.cuda else ['transformers==4.57.6','pillow','psutil','numpy<2.3']
        kraken_packages=['-r',str(ROOT/'requirements-kraken.lock.txt')] if not args.cuda else ['kraken==6.0.2','psutil']
        install('.venv-trocr',[(['torch==2.9.1'],index),(trocr_packages,None)],args.refresh)
        install('.venv-kraken',[(['torch==2.7.1','torchvision==0.22.1'],index),(kraken_packages,None)],args.refresh)
    config=ROOT/'config.local.toml'
    if not config.exists(): shutil.copyfile(ROOT/'config.example.toml',config)
    if args.cuda:
        text=config.read_text(encoding='utf-8').replace('device = "cpu"','device = "cuda"')
        config.write_text(text,encoding='utf-8')
    # Project-only MCP configuration. Never touch the global Codex configuration.
    codex=ROOT/'.codex'; codex.mkdir(exist_ok=True)
    config_path=codex/'config.toml'
    if not config_path.exists():
        config_path.write_text('[mcp_servers.scribamentis]\ncommand = '+json.dumps(str(core))+'\nargs = ["-m", "scriba.server"]\ncwd = '+json.dumps(str(ROOT))+'\nstartup_timeout_sec = 30\ntool_timeout_sec = 1800\n',encoding='utf-8')
    if args.download: run(core,'-m','scriba.cli','download-models')
    run(core,'-m','scriba.cli','status')

if __name__=='__main__': main()
