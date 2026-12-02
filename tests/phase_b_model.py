"""Opt-in real Ollama check against an explicitly supplied local endpoint."""
import argparse
import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from urllib.parse import urlsplit
from uuid import uuid4

from trc import network
from trc.intelligence import routing, store
from trc.intelligence.engine import Engine, Request
from trc.intelligence.registry import Arguments, Registry, Result, Tool
from trc.rag.config import Config


async def probe(_):
    return Result(text="NACHTFALKE28", sources=[
        {"title": "Synthetischer Modelltest", "location": "Testwerkzeug", "excerpt": "NACHTFALKE28"}
    ])


def registry(_request, _cfg):
    tools = Registry()
    tools.register(Tool("contract_probe", "Liefert die aktuelle Kennung für den Testauftrag.",
                        Arguments, probe, ("general",)))
    return tools


class TestedEngine(Engine):
    used_native = False

    async def native_decision(self, *args):
        choice = await super().native_decision(*args)
        if choice and choice.calls:
            self.used_native = True
        return choice


async def check(endpoint, model):
    with TemporaryDirectory() as temporary:
        network.STATE = Path(temporary) / "integrations.json"
        store.DB = Path(temporary) / "intelligence.sqlite3"
        store.initialize()
        network.update("ollama", network.IntegrationUpdate(enabled=True, internal_url=endpoint), network.Startup())
        engine = TestedEngine(Config(rag_chat_model=model), asyncio.Lock(), registry)
        profile = routing.policy().model_copy(update={"timeout": 45})
        request = Request("local-test", "jarvis", "auto", "Europe/Vienna", ({
            "role": "user", "body": "Frage das Werkzeug contract_probe nach der aktuellen Kennung. "
            "Nenne exakt den erhaltenen Wert mit Quellenbeleg.",
        },), False)
        start = perf_counter()
        async with asyncio.timeout(90):
            route, state, text, data = await engine.run(request, profile, uuid4())
        assert (route, state) == ("intelligent", "done") and "NACHTFALKE28" in text, (route, state, text)
        assert len(data["sources"]) == 1 and data["sources"][0]["id"] == 1, data
        transport = "nativer Tool-Aufruf" if engine.used_native else "JSON-Schema-Entscheidung"
        print(f"Ollama {model}: {transport}, Werkzeugausführung und belegte Ausgabe in {perf_counter()-start:.3f} s.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("endpoint")
    parser.add_argument("model")
    options = parser.parse_args()
    address = urlsplit(options.endpoint)
    if address.scheme not in {"http", "https"} or address.hostname not in {"localhost", "127.0.0.1", "::1"}:
        parser.error("Einen lokalen Ollama-Endpunkt angeben.")
    asyncio.run(check(options.endpoint, options.model))
