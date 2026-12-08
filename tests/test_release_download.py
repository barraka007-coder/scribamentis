import hashlib
import zipfile
from pathlib import Path

import pytest
import scriba.download as downloader
import scriba.models as models
from scriba.config import Config


def _archive(path: Path, files: dict[str, bytes]) -> None:
    with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_STORED) as zf:
        for name, content in files.items():
            zf.writestr(name, content)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _files():
    return {
        'model.safetensors': b'test model weights',
        'config.json': b'{}',
        'generation_config.json': b'{}',
        'preprocessor_config.json': b'{}',
        'tokenizer_config.json': b'{}',
        'special_tokens_map.json': b'{}',
        'vocab.json': b'{}',
        'merges.txt': b'#version: 0.2\n',
        'README.md': b'model card',
        'LICENSE': b'MIT notice',
    }


def _config(tmp_path):
    return Config(tmp_path / 'data', tmp_path / 'models', [], {})


def _spec(archive):
    weight = _files()['model.safetensors']
    return {
        'engine': 'trocr',
        'release_asset': archive.name,
        'release_url': archive.as_uri(),
        'revision': 'v-test',
        'weight_bytes': len(weight),
        'weight_sha256': hashlib.sha256(weight).hexdigest(),
        'asset_bytes': archive.stat().st_size,
        'asset_sha256': _sha(archive),
    }


def test_release_model_download_installs_and_verifies(tmp_path, monkeypatch):
    archive = tmp_path / 'package.zip'
    _archive(archive, _files())
    model_id = 'm14-test'
    monkeypatch.setitem(models.MODELS, model_id, _spec(archive))
    cfg = _config(tmp_path)

    downloader.download_models(cfg, [model_id])

    assert models.available(cfg, model_id)
    assert (cfg.model_dir / model_id / 'README.md').is_file()
    assert (cfg.model_dir / model_id / 'download-manifest.json').is_file()
    assert not (cfg.model_dir / '.downloads' / archive.name).exists()


def test_release_model_download_rejects_bad_archive_digest(tmp_path, monkeypatch):
    archive = tmp_path / 'package.zip'
    _archive(archive, _files())
    spec = _spec(archive)
    spec['asset_sha256'] = '0' * 64
    monkeypatch.setitem(models.MODELS, 'm14-test', spec)
    cfg = _config(tmp_path)

    with pytest.raises(RuntimeError, match='Integrita'):
        downloader.download_models(cfg, ['m14-test'])
    assert not (cfg.model_dir / 'm14-test').exists()


def test_release_models_recommend_only_e_own_by_default():
    assert models.DEFAULT_MODELS == ['m14-kurrent-early-e-own']
    assert models.MODELS['m14-kurrent-early-e-own']['recommended'] is True
    assert models.MODELS['m14-kurrent-early-g-own']['recommended'] is False

def test_release_model_download_rejects_path_traversal(tmp_path, monkeypatch):
    archive = tmp_path / 'malicious.zip'
    files = _files()
    files['../outside.txt'] = b'not allowed'
    _archive(archive, files)
    monkeypatch.setitem(models.MODELS, 'm14-test', _spec(archive))
    cfg = _config(tmp_path)

    with pytest.raises(RuntimeError, match='Nepovolená cesta'):
        downloader.download_models(cfg, ['m14-test'])
    assert not (tmp_path / 'outside.txt').exists()
    assert not (cfg.model_dir / 'm14-test').exists()