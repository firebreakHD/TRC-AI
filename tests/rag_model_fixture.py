"""Isolated Ollama protocol fixture. Never required by the shipped add-on."""

import hashlib
import json
import math
from pathlib import Path
import re
import time
from collections import Counter
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        if self.path == "/test/light-actions":
            data = {"count":getattr(self.server, "light_actions", 0)}
        elif self.path == "/test/briefing-mail":
            data = {"count":getattr(self.server, "briefing_mail", 0)}
        elif self.path == "/api/states/person.fixture":
            data = {"entity_id":"person.fixture","state":"home"}
        elif self.path == "/api/states/light.fixture":
            data = {"entity_id": "light.fixture", "state": getattr(self.server, "light", "off"),
                    "last_updated": "2026-11-27T18:00:00Z"}
        elif self.path == "/api/states/sensor.temperature_fixture":
            data = {"entity_id":"sensor.temperature_fixture","state":"21.6","last_updated":datetime.now(UTC).isoformat(),
                    "attributes":{"friendly_name":"Wohnzimmer","unit_of_measurement":"°C"}}
        elif self.path.startswith("/api/history/period/") and parse_qs(urlsplit(self.path).query).get("filter_entity_id") == ["sensor.temperature_fixture"]:
            now = datetime.now(UTC)
            data = [[{"state":str(value),"last_changed":(now-timedelta(hours=offset)).isoformat()}
                     for offset,value in ((3,20.3),(1,21.6))]]
        else:
            self.send_error(404)
            return
        raw = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(raw)

    def stream_chat(self, data):
        content = data["messages"][-1]["content"]
        if "LANGSAMTEST" in content:
            time.sleep(15)
        if "OLLAMAFEHLERTEST" in content:
            self.send_error(503)
            return
        if "STREAMTEST" in content:
            system = data["messages"][0]["content"]
            assert data["keep_alive"] == 60 or data["keep_alive"] == "1m"
            if "VOICE" in content:
                assert "natürlichem Deutsch" in system and ("JARVIS" in system or "FRIDAY" in system)
            chunks = ["Der erste Satz steht bereits fest und ist lang genug für den Test. Ein ", "zweiter Satz folgt [1]."]
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.end_headers()
            try:
                for chunk in chunks:
                    self.wfile.write(json.dumps({"message":{"content":chunk},"done":False}).encode()+b"\n")
                    self.wfile.flush()
                    time.sleep(1.2)
                self.wfile.write(b'{"done":true}\n')
            except (BrokenPipeError, ConnectionResetError):
                pass
            return
        answer = "Synthetische Antwort."
        if content.startswith('{"frage":'):
            prompt = json.loads(content)
            evidence = prompt["belege"]
            for marker in ("BLAUKOMET","OBSTESTMARKER"):
                if marker in prompt["frage"]:
                    evidence = [item for item in evidence if marker in item["text"]]
            if data.get("format") == "json":
                quotes = [{"id":evidence[0]["id"], "text":evidence[0]["text"]}] if evidence else []
                if quotes and "FALSCHZITAT" in prompt["frage"]:
                    quotes[0]["text"] = "Vom Modell erfundene Passage."
                answer = json.dumps({"zitate":quotes}, ensure_ascii=False)
            elif evidence:
                answer = f"Synthetische Antwort [{evidence[0]['id']}]."
        if "KONTEXTTEST" in content and any("VORHERTEST" in entry["content"] for entry in data["messages"][:-1]):
            answer = "Gesprächskontext übernommen."
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson")
        self.end_headers()
        try:
            for item in [{"message": {"content": part+" "}, "done": False} for part in answer.split()]+[{"done": True}]:
                self.wfile.write(json.dumps(item).encode()+b"\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass

    def home(self, data):
        command = data.get("text", "").lower()
        if data.get("op") == "execute":
            if self.server.__dict__.get("pending_light") != data.get("id"):
                return {"state":"failed","text":"Der Geräteauftrag ist ungültig."}
            self.server.pending_light = None
            self.server.light = "on"
            self.server.light_actions = getattr(self.server, "light_actions", 0) + 1
            return {"state":"done","text":"Das Licht im Wohnzimmer wurde eingeschaltet.","acted":True}
        if data.get("op") == "inventory":
            return {"exposed":3,"available":3,"areas":["Wohnzimmer"],"floors":["Erdgeschoss"],
                    "domains":["light","person","sensor"],"updated":datetime.now(UTC).isoformat()}
        if self.server.__dict__.get("home_down") or "hausausfalltest" in command:
            return None
        if "fenster" in command:
            return {"state":"done","readings":[{"entity_id":"binary_sensor.window_fixture","state":"on",
                    "attributes":{"friendly_name":"Fenster","device_class":"window"},"last_updated":datetime.now(UTC).isoformat()}]}
        if "temperatur" in command:
            return {"state":"done","readings":[{"entity_id":"sensor.temperature_fixture","state":"21.6",
                                               "attributes":{"friendly_name":"Wohnzimmer","unit_of_measurement":"°C"},
                                               "last_updated":datetime.now(UTC).isoformat()}]}
        if "jemand zu hause" in command:
            return {"state":"done","text":"Ja, es ist jemand zu Hause.","readings":[
                {"entity_id":"person.fixture","state":"home","attributes":{"friendly_name":"Hausbewohner"},
                 "last_updated":datetime.now(UTC).isoformat()}]}
        if "wohnzimmerlicht" in command or "licht im wohnzimmer" in command:
            if command.startswith("schalt"):
                if "nicht " in command:
                    return {"state":"failed","text":"Das ist kein eindeutiger Schaltbefehl."}
                if not data.get("web_actor") or not data.get("write"):
                    return {"state":"failed","text":"Ein zugeordneter Home-Assistant-Benutzer ist erforderlich."}
                self.server.pending_light = data.get("id")
                return {"state":"ready","plan":"isolated-fixture-marker"}
            return {"state":"done","readings":[{"entity_id":"light.fixture","state":getattr(self.server,"light","off"),
                                               "attributes":{"friendly_name":"Wohnzimmerlicht"},
                                               "last_updated":datetime.now(UTC).isoformat()}]}
        return {"state":"miss"}

    def structured_chat(self, data):
        prompt = json.loads(data["messages"][-1]["content"])
        question = prompt["history"][-1]["body"]
        evidence = prompt["evidence"]
        catalog = {tool["name"]: tool for tool in prompt["tools"]}

        def call(name, **arguments):
            return {"name": name, "version": catalog.get(name, {}).get("version", 1), "arguments": arguments}

        if "SCHEMAFEHLER" in question:
            return {"message": {"content": "Ungültiges JSON"}}
        if "NURINTERN" in question and not evidence:
            decision = {"calls": [call("calendar", query=question)]}
        elif "NEUESWERKZEUG" in question and not evidence:
            assert "contract_fixture" in catalog, catalog
            decision = {"calls": [call("contract_fixture")]}
        elif "WIEDERAUFNAHME" in question and not evidence:
            assert prompt["background_allowed"]
            decision = {"background": True, "calls": [call("context")]}
        elif "WIEDERAUFNAHME" in question and len(evidence) == 1:
            if not Path("/tmp/phase-b-resume").exists():
                time.sleep(60)
            decision = {"calls": [call("tasks", query="Offene Aufgaben")]}
        elif "KOMBINATION" in question and not evidence:
            assert all(name in catalog for name in ("calendar", "tasks"))
            decision = {"calls": [call("calendar", query="Termine"), call("tasks", query="Aufgaben")]}
        elif "PRÄFERENZ" in question and not evidence:
            decision = {"calls": [call("memory", query="Getränk")]}
        elif evidence:
            decision = {"answer": "\n".join(
                item["text"] + "".join(f" [{number}]" for number in item["sources"])
                for item in evidence
            )}
        else:
            decision = {"answer": "Synthetische strukturierte Antwort."}
        return {"message": {"content": json.dumps(decision, ensure_ascii=False)}}

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/chat" and data.get("stream"):
            self.stream_chat(data)
            return
        if self.path == "/api/trc_conversation/home":
            result = self.home(data)
            if result is None:
                self.send_error(503)
                return
        elif self.path == "/api/services/light/turn_on" and data == {"entity_id":"light.fixture"}:
            self.server.light = "on"
            self.server.light_actions = getattr(self.server, "light_actions", 0) + 1
            result = []
        elif self.path == "/webhook/fixture" and data == {"request":"daily-report"}:
            result = {"accepted": True}
        elif self.path in {"/webhook/briefing-send", "/webhook/briefing-read"}:
            if self.headers.get("Authorization") != "Bearer local-fixture-secret" or data.get("confirm") is not True:
                self.send_error(403)
                return
            if self.path.endswith("-send"):
                self.server.briefing_mail = getattr(self.server, "briefing_mail", 0) + 1
                assert data["action"] == "send" and data["to"] == "sender@example.org"
                result = {"requestId":data["requestId"], "status":"sent"} if data["subject"] != "Unklare Zustellung" else {}
            else:
                result = {"source":data["source"], "messageId":data["messageId"], "text":"Volltext mit <Winkelklammern>."}
        elif self.path == "/api/embed" and data.get("model") == "bge-m3":
            vectors = []
            for text in data["input"]:
                vector = [0.0] * 1024
                for word, frequency in Counter(
                    re.findall(r"\w+", text.casefold())
                ).items():
                    index = int.from_bytes(
                        hashlib.sha256(word.encode()).digest()[:4], "big"
                    ) % len(vector)
                    vector[index] += frequency
                norm = math.sqrt(sum(value * value for value in vector)) or 1
                vectors.append([value / norm for value in vector])
            result = {"embeddings": vectors}
        elif self.path == "/api/show" and data.get("model") == "fixture":
            result = {"capabilities": ["completion"]}
        elif self.path == "/api/chat" and data.get("model") == "fixture" and isinstance(data.get("format"), dict):
            model_input = data["messages"][-1]["content"]
            if "HTTP500TEST" in model_input or "MODELLFEHLTTEST" in model_input:
                self.send_error(500 if "HTTP500TEST" in model_input else 404)
                return
            if "MODELLZEITTEST" in model_input:
                time.sleep(7)
            result = self.structured_chat(data)
        elif self.path == "/api/chat" and data.get("model") == "fixture":
            result = {
                "message": {"content": "Der synthetische Testbeleg ist verfügbar [S1]."}
            }
        else:
            self.send_error(404)
            return
        body = json.dumps(result).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


ThreadingHTTPServer(("127.0.0.1", 11435), Handler).serve_forever()
