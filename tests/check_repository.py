"""Verify the standalone Home Assistant repository shape."""
from pathlib import Path
import yaml

root = Path(__file__).resolve().parents[1]
repository = yaml.safe_load((root / "repository.yaml").read_text())
addon = yaml.safe_load((root / "tau_remote/config.yaml").read_text())
assert repository["name"] == "TAU Remote Add-on"
assert addon["name"] == "TAU Remote"
assert addon["slug"] == "tau_remote"
assert addon["arch"] == ["amd64"]
assert addon["image"].endswith(":" + addon["version"])
assert (root / "tau_remote/Dockerfile").is_file()
print("Standalone TAU Remote repository metadata OK")
