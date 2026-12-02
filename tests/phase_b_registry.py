"""Run inside the acceptance container with the protocol fixture configured."""
import asyncio
from uuid import uuid4

from trc.intelligence.engine import Engine, Request
from trc.intelligence.registry import Arguments, Registry, Result, Tool
from trc.intelligence.routing import policy
from trc.rag.config import load


async def run(_):
    return Result(text="REGISTRIERUNGSMARKE", sources=[
        {"title": "Registrierungsfixture", "location": "Lokaler Test", "excerpt": "REGISTRIERUNGSMARKE"}
    ])


def register(_request, _cfg):
    registry = Registry()
    registry.register(Tool("contract_fixture", "Ein bisher unbekanntes Registrierungswerkzeug.",
                           Arguments, run, ("general",)))
    return registry


async def main():
    engine = Engine(load(), asyncio.Lock(), register)
    request = Request("token:admin", "jarvis", "auto", "Europe/Vienna",
                      ({"role": "user", "body": "NEUESWERKZEUG: Nutze die Registrierungsfixture."},), True)
    route, state, text, _ = await engine.run(request, policy(), uuid4())
    assert (route, state) == ("intelligent", "done") and "REGISTRIERUNGSMARKE" in text
    print("Neues Werkzeug ausschließlich über Registry registriert, vom Modell gewählt und ausgeführt.")


asyncio.run(main())
