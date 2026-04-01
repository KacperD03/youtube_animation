import urllib.request
import json
from packaging.version import parse

url = "https://pypi.org/pypi/lancedb/json"
req = urllib.request.Request(url)
with urllib.request.urlopen(req) as response:
    data = json.loads(response.read().decode())
    
versions_with_win = []
for version, files in data["releases"].items():
    has_win = any("win_amd64" in f["filename"] for f in files)
    if has_win:
        versions_with_win.append(version)

print("Max version with win_amd64:", sorted(versions_with_win, key=parse)[-1])
