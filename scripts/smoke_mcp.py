"""Exercise the real stdio MCP transport, including model-readable image bytes."""
import asyncio
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

async def run():
    from PIL import Image
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    with tempfile.TemporaryDirectory(prefix='scriba-mcp-') as name:
        folder=Path(name);image=folder/'test.png';Image.new('RGB',(32,32),'white').save(image)
        config=folder/'config.toml'
        config.write_text('data_dir = '+json.dumps(str(folder/'data'))+'\nmodel_dir = '+json.dumps(str(folder/'models'))+'\ninput_roots = ['+json.dumps(str(folder))+']\n[workers]\ntrocr = "missing"\nkraken = "missing"\n',encoding='utf-8')
        env=dict(os.environ,SCRIBA_CONFIG=str(config),PYTHONUTF8='1',PYTHONPATH=str(ROOT))
        params=StdioServerParameters(command=sys.executable,args=['-m','scriba.server'],env=env,cwd=str(ROOT))
        async with stdio_client(params) as streams:
            async with ClientSession(*streams) as session:
                await session.initialize()
                tools=await session.list_tools()
                assert len(tools.tools)>=14
                inspected=await session.call_tool('inspect_document',{'path':str(image)})
                assert not inspected.isError
                viewed=await session.call_tool('view_image',{'path':str(image)})
                assert not viewed.isError and any(x.type=='image' for x in viewed.content)
                cropped=await session.call_tool('crop_image',{'path':str(image),'box':[0,0,20,20]})
                assert not cropped.isError
                denied=await session.call_tool('crop_image',{'path':str(image),'box':[-1,0,20,20]})
                assert denied.isError
                print(json.dumps({'mcp_stdio':'passed','tools':len(tools.tools),'image_content':'passed','invalid_crop_rejected':True}))

if __name__=='__main__': asyncio.run(run())
