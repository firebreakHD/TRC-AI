"""Metadata derived from an exported note, separate from the LiveSync database."""
from datetime import UTC, datetime
from pathlib import Path
import re

import yaml

from . import sync

FRONT = re.compile(r"\A---[ \t]*\r?\n(.{0,8000}?)\r?\n---[ \t]*\r?(?:\n|$)",re.S)
WIKI = re.compile(r"\[\[([^\[\]\n]{1,250})\]\]")
TAG = re.compile(r"(?<![\w/])#([\w/-]{1,100})")


def for_file(prefix, name, root, data):
    vault = prefix.removeprefix("obsidian-")
    profile = sync.read_profile(vault)
    snapshot = sync.current(vault) or {}
    path = root / name
    note = {"vault_id":vault,"vault_name":profile.label if profile else vault,
            "note_path":name,"file_name":path.name,
            "modified_at":datetime.fromtimestamp(path.stat().st_mtime,UTC).isoformat(),
            "synced_at":snapshot.get("exported_at",snapshot.get("verified_at"))}
    if path.suffix.casefold()==".md":
        raw = data[:262144].decode("utf-8-sig","replace")
        front = FRONT.match(raw)
        note["frontmatter"] = front[1] if front else ""
        try:
            values = yaml.safe_load(front[1]) if front else None
        except (yaml.YAMLError,RecursionError):
            values = None
        tags = values.get("tags",[]) if isinstance(values,dict) else []
        if isinstance(tags,str):
            tags = tags.split()
        tagged = [tag.lstrip("#")[:100] for tag in tags[:100] if isinstance(tag,str)] if isinstance(tags,list) else []
        note["tags"] = list(dict.fromkeys([*tagged,*TAG.findall(raw)]))[:100]
        note["wiki_links"] = list(dict.fromkeys(link.split("|",1)[0] for link in WIKI.findall(raw)))[:100]
    return note
