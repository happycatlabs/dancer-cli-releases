"""Check the exact public artifact set without executing downloaded files."""
import base64
import hashlib
import json
import re
import sys
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


version, directory, *metadata = sys.argv[1:]
root = Path(directory)
require(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version), "Invalid version")
names = {f"dancer-{version}-{os}-{arch}" for os in ("darwin", "linux") for arch in ("arm64", "x64")}
expected = names | {name + ".sigstore.json" for name in names} | {"install-dancer.sh", "manifest.json"}
if metadata:
    for asset in json.loads(Path(metadata[0]).read_text())["assets"]:
        require(asset["name"] in expected, "Unexpected asset")
        path = root / str(asset["id"])
        require("sha256:" + hashlib.sha256(path.read_bytes()).hexdigest() == asset["digest"], "Draft digest mismatch")
        path.rename(root / asset["name"])
require({path.name for path in root.iterdir()} == expected, "Incomplete release")
manifest = json.loads((root / "manifest.json").read_text())
require(manifest["repository"] == "happycatlabs/agent-platform" and manifest["version"] == version, "Unexpected source")
require(re.fullmatch("[0-9a-f]{40}", manifest["sourceCommit"]), "Missing commit")
require(len(manifest["artifacts"]) == 4 and {a["filename"] for a in manifest["artifacts"]} == names, "Wrong targets")
installer = (root / "install-dancer.sh").read_text()
require(f"embedded_version='{version}'" in installer and f"embedded_source_commit='{manifest['sourceCommit']}'" in installer, "Wrong installer")
for item in manifest["artifacts"]:
    name = item["filename"]
    path = root / name
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    require(digest == item["sha256"] and path.stat().st_size == item["bytes"], "Binary mismatch")
    require(name == f"dancer-{version}-{item['platform']}-{item['arch']}", "Wrong platform")
    require(item["provenance"]["bundleFilename"] == name + ".sigstore.json", "Wrong bundle")
    bundle = json.loads((root / (name + ".sigstore.json")).read_text())
    statement = json.loads(base64.b64decode(bundle["dsseEnvelope"]["payload"]))
    require(statement["subject"] == [{"name": name, "digest": {"sha256": digest}}], "Wrong subject")
    require(statement["predicate"]["sourceCommit"] == manifest["sourceCommit"], "Wrong commit")
print("Verified ten assets for", version, manifest["sourceCommit"])
