"""Validated, explicitly registered capabilities. Model output carries no authority."""
import asyncio
import re
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

import httpx
import psycopg
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from ..rag.extract import Rejected
from ..rag.providers import Temporary


class Arguments(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Search(Arguments):
    query: str = Field(min_length=1, max_length=400)


class Recall(Arguments):
    query: str = Field(default="", max_length=80)


class Result(Arguments):
    text: str = Field(max_length=7000)
    sources: list[dict] = Field(default_factory=list, max_length=12)
    components: list[dict] = Field(default_factory=list, max_length=16)
    error: str | None = None


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    arguments: type[Arguments]
    run: Callable[[Arguments], Awaitable[Result]]
    permissions: tuple[str, ...]
    modes: frozenset[str] = frozenset({"auto"})
    available: bool = True
    side_effects: bool = False
    timeout: int = 7
    version: int = 1

    def definition(self):
        return {"name": self.name, "description": self.description,
                "arguments": self.arguments.model_json_schema(), "version": self.version}


class Registry:
    def __init__(self):
        self.tools = {}

    def register(self, tool):
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,59}", tool.name) or tool.name == "start_background_job":
            raise ValueError(f"Ungültiger Werkzeugname: {tool.name}")
        if tool.name in self.tools:
            raise ValueError(f"Werkzeug bereits registriert: {tool.name}")
        self.tools[tool.name] = tool

    def permitted(self, tool, permissions, mode):
        return (tool.available and not tool.side_effects and mode in tool.modes
                and all(permission in permissions for permission in tool.permissions))

    def catalog(self, permissions, mode):
        return [tool.definition() for tool in self.tools.values() if self.permitted(tool, permissions, mode)]

    async def execute(self, name, arguments, permissions, mode, version):
        tool = self.tools.get(name)
        if not tool or tool.version != version or not self.permitted(tool, permissions, mode):
            return Result(text="Werkzeug für diesen Auftrag nicht freigegeben oder nicht verfügbar.",
                          error="tool_denied")
        try:
            checked = tool.arguments.model_validate(arguments)
        except ValidationError:
            return Result(text="Die Werkzeugargumente sind ungültig.", error="invalid_arguments")
        try:
            async with asyncio.timeout(tool.timeout):
                value = await tool.run(checked)
            return Result.model_validate(value)
        except TimeoutError:
            return Result(text="Das Werkzeug hat sein Zeitlimit erreicht.", error="tool_timeout")
        except (psycopg.Error, httpx.HTTPError, Temporary, Rejected, OSError, ValidationError):
            return Result(text="Daten konnten nicht gelesen werden.", error="tool_unavailable")
