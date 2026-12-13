import json
from pathlib import Path
import re

from jsonschema import Draft202012Validator, FormatChecker
from openapi_spec_validator import validate
import yaml

root = Path(__file__).resolve().parents[1]
for pattern, parser in [("*.yaml", yaml.safe_load), ("*.yml", yaml.safe_load), ("*.json", json.loads)]:
    for path in root.rglob(pattern):
        if not any(part.startswith(".") and part != ".github" for part in path.relative_to(root).parts):
            parser(path.read_text())

config = yaml.safe_load((root / "trc_ai/config.yaml").read_text())
repo = yaml.safe_load((root / "repository.yaml").read_text())
contract = yaml.safe_load((root / "contracts/openapi.yaml").read_text())
app = (root / "trc_ai/trc/app.py").read_text()
dockerfile = (root / "trc_ai/Dockerfile").read_text()
version = config["version"]
assert version == contract["info"]["version"] == re.search(r'^VERSION = "(.*)"$', app, re.M)[1]
assert f"ARG BUILD_VERSION={version}" in dockerfile
assert repo["url"] == config["url"]
assert repo["name"] == "TRC-AI DEV"
assert config["arch"] == ["amd64"]
assert config["backup"] == "cold"
assert config["ports"] == {f'{config["ingress_port"]}/tcp': None}
if (manifest_path := root / "custom_components/trc_conversation/manifest.json").is_file():
    assert json.loads(manifest_path.read_text())["version"] == version

# Supervisor enumerates each sibling add-on manifest under one repository checkout.
apps = {directory.name: yaml.safe_load((directory / "config.yaml").read_text())
        for directory in root.iterdir() if directory.is_dir() and (directory / "config.yaml").is_file()}
assert set(apps) == {"trc_ai", "trc_ai_next", "tau_remote"}, apps.keys()
dev = apps["trc_ai_next"]
remote = apps["tau_remote"]
assert {entry["slug"] for entry in apps.values()} == set(apps)
assert dev["url"] == config["url"] and dev["ingress"] and dev["boot"] == "manual"
assert dev["stage"] == "experimental" and dev["image"] == "ghcr.io/firebreakhd/trc-ai-next-{arch}"
assert re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", dev["version"])
for field in ("arch", "backup", "ingress_port", "ports", "map", "schema", "options"):
    assert dev[field] == config[field], field
assert not any(dev["ports"].values())
assert not any(dev["options"][role+"_token"] for role in ("admin", "chat", "workflow"))
assert remote["arch"] == ["amd64"] and remote["ingress"] and remote["panel_admin"]
assert remote["boot"] == "manual" and remote["stage"] == "experimental"
assert remote["image"] == "ghcr.io/firebreakhd/tau-remote-{arch}"
assert remote["image"] != dev["image"]
assert re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", remote["version"])
assert "ports" not in remote and "map" not in remote
assert remote["options"]["trc_ai_admin_token"] == ""
assert "trc_ai_admin_token" in remote["schema"]
assert (root / "tau_remote/Dockerfile").is_file()
remote_source = (root / "tau_remote/app.py").read_text()
assert "NO_REDIRECT" in remote_source and "def api_route" in remote_source
for filename in ("logo.png", "icon.png"):
    assert (root / "trc_ai_next" / filename).read_bytes() != (root / "trc_ai" / filename).read_bytes()
assert not (root / "trc_ai_next/Dockerfile").exists()
print("Drei HAOS-App-Einträge unter einer Repository-URL geprüft, darunter TAU Remote.")

validate(contract)
schema = {"$ref": "#/components/schemas/Batch", "components": contract["components"]}
draft = Draft202012Validator(schema, format_checker=FormatChecker())
draft.validate(json.loads((root / "contracts/examples/tasks.json").read_text()))
print(f"YAML, JSON, OpenAPI, Vertragsbeispiel und Versionskonsistenz geprüft ({version}).")
