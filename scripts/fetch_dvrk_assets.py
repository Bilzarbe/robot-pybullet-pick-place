"""Fetch only the pinned open SurRoL PSM description and referenced meshes."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "a903fa6de40b41e1cad12ddd2d4a6758ec78e817"
BASE = "https://raw.githubusercontent.com/med-air/SurRoL/" + COMMIT + "/"
DEST = ROOT / "assets/dvrk_psm"


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=40) as response:
        return response.read()


def main():
    urdf = get("surrol/assets/psm/psm.urdf")
    meshes = sorted({node.attrib["filename"] for node in ET.fromstring(urdf).iter("mesh")})
    files = {"psm.urdf": urdf, "LICENSE.SurRoL": get("LICENSE"),
             "UPSTREAM_README.md": get("surrol/assets/psm/README.md")}
    def fetch(mesh):
        if not mesh.startswith("meshes/") or ".." in Path(mesh).parts:
            raise ValueError("Unexpected upstream asset path")
        return mesh, get("surrol/assets/psm/" + mesh)
    with ThreadPoolExecutor(max_workers=4) as pool:
        files.update(pool.map(fetch, meshes))
    for name, data in files.items():
        target = DEST / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    manifest = {"source": "https://github.com/med-air/SurRoL", "commit": COMMIT,
                "model": "dVRK PSM from SurRoL; not da Vinci Xi or da Vinci 5",
                "upstream_changes": "No changes to URDF or meshes",
                "files": {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}}
    (DEST / "PROVENANCE.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Downloaded {len(files)} pinned files ({sum(map(len, files.values())) / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
