"""Local MCP stdio facade. Core is usable independently through Python or CLI."""
import logging
from pathlib import Path
from mcp.server.fastmcp import FastMCP,Image
from PIL import Image as PILImage
from .core import Core
from .identity import APP_NAME

server=FastMCP(APP_NAME,instructions='Local historical handwriting tools. Machine transcripts are unverified. Keep hypotheses and verified literal readings separate. All image operations are non-destructive.')
core=None

def get_core():
    global core
    if core is None: core=Core()
    return core

@server.tool()
def list_models() -> list[dict]:
    """List pinned models, download/runtime state and actual scoring capabilities."""
    return get_core().list_models()

@server.tool()
def inspect_document(path:str) -> dict:
    """Inspect an allowed image without changing it. Coordinates are EXIF-oriented pixels."""
    return get_core().inspect_document(path)

@server.tool()
def segment_page(path:str,method:str='projection',page:int=0,line_scale:float|None=None) -> dict:
    """Get line crops. projection is weak; kraken uses neural polygons; kraken-classic supports estimated line_scale in pixels."""
    return get_core().segment_page(path,method,page,line_scale)

@server.tool()
def crop_image(path:str,box:list[int],page:int=0) -> dict:
    """Save a lossless crop and provenance. Box: x1,y1,x2,y2, exclusive end."""
    return get_core().crop_image(path,box,page)

@server.tool()
def preprocess_image(path:str,operations:list[dict],page:int=0) -> dict:
    """Non-destructive operations: grayscale, resize, contrast, threshold, faded_ink, denoise, deskew."""
    return get_core().preprocess_image(path,operations,page)

@server.tool()
def generate_variants(path:str,names:list[str]|None=None,page:int=0) -> dict:
    """Return independently derived gray/contrast/ink/threshold/denoised/enlarged images with provenance."""
    return get_core().generate_variants(path,names,page)

@server.tool()
def isolate_line(path:str,polygon:list[list[int]],page:int=0) -> dict:
    """Mask outside a supplied polygon. Does not reconstruct or untangle touching ink strokes."""
    return get_core().isolate_line(path,polygon,page)

@server.tool()
def transcribe(path:str,model_id:str,level:str='line',segmentation:str='projection',page:int=0,beams:int=2,alternatives:int=2,max_new_tokens:int=128,resume:bool=True,line_scale:float|None=None) -> dict:
    """Run one pinned local model. page segments first. Alternatives are decoder candidates; confidence may be null."""
    return get_core().transcribe(path,model_id,level,segmentation,page,beams,alternatives,max_new_tokens,resume,line_scale)

@server.tool()
def transcribe_all(path:str,model_ids:list[str]|None=None,level:str='line',segmentation:str='projection',page:int=0,resume:bool=True,line_scale:float|None=None) -> dict:
    """Run available models sequentially and independently; keep every result and failure separate. No voting."""
    return get_core().transcribe_all(path,model_ids,level=level,segmentation=segmentation,page=page,resume=resume,line_scale=line_scale)

@server.tool()
def compare_results(results:list[dict]) -> dict:
    """Structured differences only. Does not select a winning reading."""
    return get_core().compare_results(results)

@server.tool()
def save_result(result:dict) -> dict:
    """Store unverified machine output plus original image/provenance as an immutable record."""
    return get_core().save_result(result)

@server.tool()
def save_correction(result_id:str,text:str,status:str,verification_source:str='',verification_method:str='',interpretation:str='') -> dict:
    """Append hypothesis/genealogically_supported/verified_literal. Evidence is required for supported/verified states."""
    return get_core().save_correction(result_id=result_id,text=text,status=status,verification_source=verification_source,verification_method=verification_method,interpretation=interpretation)

@server.tool()
def search_knowledge(text:str='',period:int|None=None,language:str|None=None,parish:str|None=None,scribe:str|None=None,category:str|None=None,limit:int=20,scope:str='all') -> dict:
    """Search M1 handwriting specimens by literal text and documented metadata. Preserve categories A–E."""
    return get_core().search_knowledge(text=text,period=period,language=language,parish=parish,scribe=scribe,category=category,limit=limit,scope=scope)

@server.tool()
def get_system_status() -> dict:
    """Report available RAM/disk, configured runtimes and model states; does not load any model."""
    return get_core().get_system_status()

@server.tool()
def view_image(path:str,max_dimension:int=1800,page:int=0) -> Image:
    """Return actual image content for Codex vision, including originals and working variants."""
    p=get_core().config.input_path(path)
    if not 128<=max_dimension<=4096: raise ValueError('max_dimension: 128–4096')
    import io
    with PILImage.open(p) as im:
        if not 0<=page<getattr(im,'n_frames',1): raise ValueError('Neplatný index stránky/snímku.')
        im.seek(page)
        from PIL import ImageOps
        im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((max_dimension,max_dimension))
        stream=io.BytesIO(); im.save(stream,format='PNG')
    return Image(data=stream.getvalue(),format='png')

def main():
    c=get_core()
    logging.basicConfig(filename=c.config.data_dir/'logs'/'mcp.log',encoding='utf-8',level=logging.INFO)
    server.run(transport='stdio')

if __name__=='__main__': main()
