"""Bounded client for the TRC Chat API."""
import asyncio
import json
import re
from urllib.parse import urlsplit
from uuid import UUID, uuid4

import aiohttp

TOKEN = re.compile(r"[A-Za-z0-9_-]{32,128}")
MAX_RESPONSE = 96 * 1024


class TrcError(Exception):
    """A safe error identifier, without credentials or response content."""

    def __init__(self, code):
        super().__init__(code)
        self.code = code


def endpoint(raw):
    raw = raw.strip().rstrip("/")
    try:
        url = urlsplit(raw)
        port = url.port
        if (url.scheme not in {"http", "https"} or not url.hostname or url.username is not None
                or url.password is not None or url.query or url.fragment or "?" in raw or "#" in raw
                or any(char.isspace() or ord(char) < 32 for char in raw) or "\\" in raw or port == 0):
            raise ValueError
    except ValueError as exc:
        raise TrcError("invalid_url") from exc
    return raw


def identifier(response):
    try:
        return UUID(response["id"]).hex
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise TrcError("invalid_response") from exc


class TrcClient:
    """Only contact the configured endpoint. Expose no confirmation or HA tool API."""

    def __init__(self, session, url, token):
        self.session = session
        self.url = endpoint(url)
        if not TOKEN.fullmatch(token):
            raise TrcError("invalid_auth")
        self.headers = {"Authorization": f"Bearer {token}"}

    async def request(self, method, path, data=None):
        try:
            async with self.session.request(
                method, self.url + "/api/v1/intelligence/" + path,
                json=data, headers=self.headers, allow_redirects=False,
                timeout=aiohttp.ClientTimeout(total=8),
            ) as reply:
                if reply.status in (401, 403):
                    raise TrcError("invalid_auth")
                if reply.status == 404:
                    raise TrcError("missing")
                if reply.status in (409, 429):
                    raise TrcError("busy")
                if not 200 <= reply.status < 300:
                    raise TrcError("cannot_connect")
                raw = bytearray()
                async for chunk in reply.content.iter_chunked(8192):
                    raw.extend(chunk)
                    if len(raw) > MAX_RESPONSE:
                        raise TrcError("invalid_response")
                decoded = json.loads(raw)
                if not isinstance(decoded, dict):
                    raise TrcError("invalid_response")
                return decoded
        except (aiohttp.ClientError, TimeoutError) as exc:
            raise TrcError("cannot_connect") from exc
        except (UnicodeError, ValueError, RecursionError) as exc:
            raise TrcError("invalid_response") from exc

    async def validate(self, profile):
        data = await self.request("GET", "session")
        if data.get("role") != "chat":
            raise TrcError("invalid_auth")
        profiles = data.get("profiles")
        if (data.get("chat_available") is not True or data.get("message_polling") is not True
                or not isinstance(profiles, dict) or profile not in profiles):
            raise TrcError("cannot_connect")

    async def new_chat(self, profile, mode):
        return identifier(await self.request("POST", "chats", {"profile": profile, "mode": mode}))

    async def reply(self, chat, text):
        base = f"chats/{chat}/messages"
        answer = identifier(await self.request("POST", base, {"request_id": uuid4().hex, "text": text}))
        try:
            async with asyncio.timeout(50):
                while True:
                    try:
                        row = await self.request("GET", f"{base}/{answer}")
                    except TrcError as exc:
                        if exc.code == "missing":
                            raise TrcError("no_answer") from None
                        raise
                    state, body = row.get("state"), row.get("body")
                    if state == "running":
                        await asyncio.sleep(.5)
                        continue
                    if state == "confirmation":
                        return "Diese Aktion muss im TRC-Chat bestätigt werden."
                    if state == "done" and isinstance(body, str) and body.strip():
                        return body[:16000]
                    raise TrcError("no_answer")
        except TimeoutError as exc:
            raise TrcError("timeout") from exc
