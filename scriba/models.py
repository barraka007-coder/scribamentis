"""Pinned, explicit weight identities. Model licenses do not license datasets."""
import json
MODELS = {
 'm14-kurrent-early-e-own': dict(engine='trocr', release_asset='scribamentis-m14-kurrent-early-e-own-v1.1.1.zip', release_url='https://github.com/barraka007-coder/scribamentis/releases/download/v1.1.1/scribamentis-m14-kurrent-early-e-own-v1.1.1.zip', revision='v1.1.1', license='MIT; see bundled upstream notice and model card', languages=['cs','de','la'], period='1723–1857 training archive; upstream Kurrent XVI–XVII', script='historical manuscripts', weight_bytes=1335747032, weight_sha256='041bb186939ca4fbaeb5dbd7bbe48d30068d682b6dea37db63496d323fda82c2', asset_bytes=1337313162, asset_sha256='de272df253d8bb6d84e848abd65bd530baa85aa052a4d35eb03dbcc738d28651', recommended=True),
 'm14-kurrent-early-g-own': dict(engine='trocr', release_asset='scribamentis-m14-kurrent-early-g-own-v1.1.1.zip', release_url='https://github.com/barraka007-coder/scribamentis/releases/download/v1.1.1/scribamentis-m14-kurrent-early-g-own-v1.1.1.zip', revision='v1.1.1', license='MIT; HAD v2 CC BY 4.0 attribution in bundled model card', languages=['cs','de','la'], period='1723–1857 archive + HAD v2 (period not recorded for selected rows)', script='historical manuscripts; HAD v2 mixed European scripts', weight_bytes=1335747032, weight_sha256='acf999ea4313fbdd9b61eb4d5dad485217cb6c36a573c94e454e159a3cc58120', asset_bytes=1337314287, asset_sha256='98aed0192b0fe973d52b332649d98b786ed5bfade1b477a980b93fab4f2efd9c', recommended=False),
 'trocr-czech-base': dict(engine='trocr', repo='RPalk/trocr_fine_tuned_htr_base', revision='1bf83a8414afc1f05ad8c093c13b1bb4b404055b', license='Apache-2.0 (model card)', languages=['cs'], period='19th century', script='Czech historical handwriting', weight_bytes=1335747032),
 'trocr-czech-large': dict(engine='trocr', repo='RPalk/trocr_fine_tuned_htr_large', revision='8e7927cb5282faf5ae694efa53f4935aa3cf4438', license='Apache-2.0 (model card)', languages=['cs'], period='19th century', script='Czech historical handwriting', weight_bytes=2232985336),
 'trocr-kurrent-19': dict(engine='trocr', repo='dh-unibe/trocr-kurrent', revision='2882072ac68f7aa09353a71092ebd5510f4b82cd', license='MIT', languages=['de'], period='19th century', script='Kurrent', weight_bytes=1335747112),
 'trocr-kurrent-early': dict(engine='trocr', repo='dh-unibe/trocr-kurrent-XVI-XVII', revision='c599751f3f93fc80542aa0f4082ecaff0dd952bf', license='MIT', languages=['de'], period='16th–18th centuries', script='Kurrent (Swiss bias)', weight_bytes=1335747112),
 'kraken-bohemica': dict(engine='kraken', zenodo_record='11673242', url='https://zenodo.org/api/records/11673242/files/rec_bohemica.mlmodel/content', revision='10.5281/zenodo.11673242', filename='rec_bohemica.mlmodel', license='CC-BY-4.0; Daniel Baránek, 2024', languages=['de'], period='19th century', script='Bohemian registers, predominantly German Jewish registers', weight_bytes=16225101),
 'kraken-mccatmus': dict(engine='kraken', zenodo_record='13788177', url='https://zenodo.org/api/records/13788177/files/McCATMuS_nfd_nofix_V1.mlmodel/content', revision='10.5281/zenodo.13788177', filename='McCATMuS_nfd_nofix_V1.mlmodel', license='CC-BY-4.0; Alix Chagué et al., 2024', languages=['fr','la','es','en','de','it','oc'], period='16th–21st centuries', script='Latin script handwriting, print and typewriting; not specifically Czech registers', weight_bytes=16173802),
}
DEFAULT_MODELS = ['m14-kurrent-early-e-own']
_derived_integrity_cache={}

def all_models(config):
    result=dict(MODELS)
    registry=config.data_dir/'m1'/'model-registry.json'
    if registry.exists():
        variants=json.loads(registry.read_text(encoding='utf-8'))
        for key,spec in variants.items():
            if key in MODELS:raise ValueError('Derived model cannot replace an original.')
            path=__import__('pathlib').Path(spec['local_path']).resolve()
            if (config.data_dir/'m1').resolve()not in path.parents:raise ValueError('Derived model must remain inside M1 data directory.')
            result[key]=spec
    return result

def model_path(config, model_id):
    spec = all_models(config)[model_id]
    if spec.get('derived'):return __import__('pathlib').Path(spec['local_path'])
    p = config.model_dir / model_id
    return p / spec['filename'] if spec['engine']=='kraken' else p

def available(config, model_id):
    spec=all_models(config)[model_id]
    p = model_path(config,model_id)
    if spec.get('release_asset'):
        weight=p/'model.safetensors'
        try:
            receipt=json.loads((p/'download-manifest.json').read_text(encoding='utf-8'))
        except (OSError,ValueError):return False
        if receipt.get('model_id')!=model_id or receipt.get('identity',{}).get('revision')!=spec['revision']:
            return False
        if not weight.is_file() or weight.stat().st_size!=spec['weight_bytes']:
            return False
        key=(str(weight),weight.stat().st_mtime_ns,weight.stat().st_size,spec['weight_sha256'])
        if key not in _derived_integrity_cache:
            from .store import sha256
            _derived_integrity_cache[key]=sha256(weight)==spec['weight_sha256']
        return _derived_integrity_cache[key]
    if spec.get('derived'):
        from .store import sha256
        weight=p/spec.get('weight_file','model.safetensors')if spec['engine']=='trocr'else p
        if not weight.is_file()or weight.stat().st_size!=spec['weight_bytes']:return False
        key=(str(weight),weight.stat().st_mtime_ns,weight.stat().st_size,spec['weight_sha256'])
        if key not in _derived_integrity_cache:_derived_integrity_cache[key]=sha256(weight)==spec['weight_sha256']
        return _derived_integrity_cache[key]
    folder=p.parent if spec['engine']=='kraken' else p
    try:
        receipt=json.loads((folder/'download-manifest.json').read_text(encoding='utf-8'))
        if receipt['identity']['revision']!=spec['revision'] or receipt['model_id']!=model_id:return False
    except (OSError,ValueError,KeyError):return False
    if spec['engine']=='kraken':
        return p.is_file() and p.stat().st_size==spec['weight_bytes'] and (p.parent/'download-manifest.json').is_file()
    return (p/'model.safetensors').is_file() and (p/'model.safetensors').stat().st_size==spec['weight_bytes'] and (p/'download-manifest.json').is_file()

def list_models(config):
    return [{**v,'id':k,'path':str(model_path(config,k)),'downloaded':available(config,k),
             'runtime_installed':config.workers[v['engine']].is_file() and (config.workers[v['engine']].parent.parent/'scriba-runtime.json').is_file(),
             'input_level':'line; word/crop experimental',
             'confidence':'uncalibrated per-character scores' if v['engine']=='kraken' else None,
             'alternatives':'beam candidates' if v['engine']=='trocr' else 'not exposed by adapter'} for k,v in all_models(config).items()]
