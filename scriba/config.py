from dataclasses import dataclass
import os
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]

@dataclass
class Config:
    data_dir: Path
    model_dir: Path
    input_roots: list[Path]
    workers: dict[str, Path]
    device: str = 'cpu'
    threads: int = 4
    worker_timeout_sec: int = 1800

    @classmethod
    def load(cls, path=None, *, use_environment=True):
        explicit=path or ((os.environ.get('SCRIBAMENTIS_CONFIG')or os.environ.get('SCRIBA_CONFIG'))if use_environment else None)
        path = Path(explicit or ROOT / 'config.local.toml').resolve()
        if not path.exists():
            if explicit: raise FileNotFoundError(f'Konfigurační soubor neexistuje: {path}')
            path = ROOT / 'config.example.toml'
        raw = tomllib.loads(path.read_text(encoding='utf-8-sig'))
        def resolve(value):
            p = Path(os.path.expandvars(str(value))).expanduser()
            return (path.parent / p).resolve() if not p.is_absolute() else p.resolve()
        data = resolve(os.environ.get('SCRIBAMENTIS_DATA_DIR',os.environ.get('SCRIBA_DATA_DIR', raw['data_dir']))if use_environment else raw['data_dir'])
        models = resolve(os.environ.get('SCRIBAMENTIS_MODEL_DIR',os.environ.get('SCRIBA_MODEL_DIR', raw['model_dir']))if use_environment else raw['model_dir'])
        if data == ROOT or ROOT in data.parents:
            raise ValueError('data_dir musí být oddělený od zdrojového adresáře Scribamentis.')
        return cls(data, models, [resolve(p) for p in raw.get('input_roots', [])] + [data],
                   {k: resolve(v) for k,v in raw['workers'].items()}, raw.get('device','cpu'),
                   int(raw.get('threads',4)), int(raw.get('worker_timeout_sec',1800)))

    def input_path(self, path):
        p = Path(path).expanduser().resolve(strict=True)
        if not p.is_file() or not any(p == r or r in p.parents for r in self.input_roots):
            raise ValueError(f'Vstup je mimo povolené input_roots: {p}')
        return p

    def prepare(self):
        for folder in ('images','results','corrections','jobs','logs','benchmarks','references'):
            (self.data_dir / folder).mkdir(parents=True,exist_ok=True)
        self.model_dir.mkdir(parents=True,exist_ok=True)
