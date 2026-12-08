import argparse
import json
import logging
from pathlib import Path
import sys
from .config import Config
from .core import Core

def main():
    parser=argparse.ArgumentParser(prog='scribamentis',description='Scribamentis – local historical handwriting tools')
    parser.add_argument('--config',help='Path to TOML configuration')
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('status'); sub.add_parser('list-models')
    call=sub.add_parser('call'); call.add_argument('tool'); call.add_argument('--args',default='{}'); call.add_argument('--args-file')
    down=sub.add_parser('download-models'); down.add_argument('models',nargs='*')
    trans=sub.add_parser('transcribe'); trans.add_argument('path'); trans.add_argument('--model',required=True); trans.add_argument('--level',choices=['page','line','word','crop'],default='line'); trans.add_argument('--segmentation',choices=['projection','kraken','kraken-classic'],default='projection'); trans.add_argument('--line-scale',type=float); trans.add_argument('--fresh',action='store_true')
    bench=sub.add_parser('benchmark'); bench.add_argument('manifest'); bench.add_argument('--models',nargs='+',required=True); bench.add_argument('--variant'); bench.add_argument('--fresh',action='store_true')
    score=sub.add_parser('score-manual'); score.add_argument('manifest'); score.add_argument('predictions')
    args=parser.parse_args(); core=Core(Config.load(args.config))
    logging.basicConfig(filename=core.config.data_dir/'logs'/'scribamentis.log',encoding='utf-8',level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
    try:
        if args.command=='status': result=core.get_system_status()
        elif args.command=='list-models': result=core.list_models()
        elif args.command=='download-models':
            from .download import download_models
            download_models(core.config,args.models or None); result=core.list_models()
        elif args.command=='transcribe': result=core.transcribe(args.path,args.model,level=args.level,segmentation=args.segmentation,resume=not args.fresh,line_scale=args.line_scale)
        elif args.command=='benchmark':
            from .benchmark import run
            result=run(core,args.manifest,args.models,args.variant,not args.fresh)
        elif args.command=='score-manual':
            from .benchmark import score_manual
            result=score_manual(core,args.manifest,args.predictions)
        else:
            allowed={'list_models','inspect_document','segment_page','crop_image','preprocess_image','generate_variants','isolate_line','transcribe','transcribe_all','compare_results','save_result','save_correction','get_system_status','search_knowledge'}
            if args.tool not in allowed: raise ValueError('Neznámý nástroj.')
            kwargs=json.loads(Path(args.args_file).read_text(encoding='utf-8-sig') if args.args_file else args.args)
            result=getattr(core,args.tool)(**kwargs)
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
    except Exception as exc:
        logging.exception('Command failed')
        print(json.dumps({'error':str(exc)},ensure_ascii=False),file=sys.stderr)
        raise SystemExit(1)

if __name__=='__main__': main()
