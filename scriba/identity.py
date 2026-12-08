"""Public application identity; historical paths and evidence schemas stay compatible."""
import json
import subprocess

APP_NAME='Scribamentis'
MCP_NAME='scribamentis'
LEGACY_MCP_NAME='scriba'


def registered_mcp():
    """Use the renamed registration, falling back only when it is absent."""
    for name in (MCP_NAME,LEGACY_MCP_NAME):
        result=subprocess.run(['codex','mcp','get',name,'--json'],capture_output=True,text=True,encoding='utf-8')
        if result.returncode==0:
            value=json.loads(result.stdout)
            if not value.get('enabled'):raise RuntimeError('Registered MCP server is disabled: '+name)
            return value
        if 'No MCP server named'not in result.stderr:
            raise RuntimeError(result.stderr.strip()or'Cannot inspect MCP registration: '+name)
    raise RuntimeError('Scribamentis MCP is not registered. Run register-codex.bat.')
