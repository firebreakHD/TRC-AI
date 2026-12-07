"""Portable bounded archive encoding. Imported members are never extracted by ZIP."""
from hashlib import sha256
import json
import os
from pathlib import PurePosixPath
import secrets
import stat
from struct import Struct
import zipfile
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

FORMAT = 1
BLOCK = 1024 * 1024
MAX_BYTES = 64 * 1024**3
MAX_MEMBERS = 90_000
MAX_MANIFEST = 32 * BLOCK
MAGIC = b"TRCBAK01"
SIZE = Struct(">I")


class Invalid(Exception):
    pass


def json_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def unique_object(items):
    result = dict(items)
    if len(result) != len(items):
        raise Invalid("Doppelte Schlüssel im Backup.")
    return result


def decode(raw):
    try:
        return json.loads(raw, object_pairs_hook=unique_object)
    except (ValueError, RecursionError, UnicodeError) as exc:
        raise Invalid("Ungültige JSON-Nutzdaten.") from exc


def member(name):
    if (not isinstance(name, str) or not name or len(name.encode()) > 900 or "\\" in name
            or any(ord(char) < 32 or ord(char) == 127 for char in name)
            or any(part in {"", ".", ".."} for part in name.split("/"))):
        raise Invalid("Das Archiv enthält einen ungültigen Dateipfad.")
    return PurePosixPath(name)


def password_cipher(password, salt):
    if not isinstance(password, str) or not 12 <= len(password) <= 256:
        raise Invalid("Ein Backup-Passwort mit 12 bis 256 Zeichen ist erforderlich.")
    key = Scrypt(salt=salt, length=32, n=2**16, r=8, p=1).derive(password.encode())
    return AESGCM(key)


def seal(source, destination, password):
    salt, prefix = secrets.token_bytes(16), secrets.token_bytes(4)
    header = MAGIC + salt + prefix
    cipher = password_cipher(password, salt)
    destination.write(header)
    for index in range(MAX_BYTES // BLOCK + 1):
        block = source.read(BLOCK)
        nonce = prefix + index.to_bytes(8, "big")
        frame = SIZE.pack(len(block))
        destination.write(frame)
        destination.write(cipher.encrypt(nonce, block, header + frame))
        if not block:
            return
    raise Invalid("Das Backup überschreitet das Größenlimit.")


def unseal(source, destination, password, limit):
    header = source.read(28)
    if len(header) != 28 or not header.startswith(MAGIC):
        raise Invalid("Ungültiger Verschlüsselungsheader.")
    prefix = header[24:]
    cipher = password_cipher(password, header[8:24])
    written = 0
    try:
        for index in range(MAX_BYTES // BLOCK + 1):
            frame = source.read(SIZE.size)
            if len(frame) != SIZE.size:
                break
            size = SIZE.unpack(frame)[0]
            if size > BLOCK or written + size > limit:
                raise Invalid("Das Backup überschreitet den verfügbaren Speicherplatz.")
            raw = source.read(size + 16)
            clear = cipher.decrypt(prefix + index.to_bytes(8, "big"), raw, header + frame)
            if not size:
                if not source.read(1):
                    return
                break
            destination.write(clear)
            written += size
    except InvalidTag as exc:
        raise Invalid("Passwort falsch oder verschlüsseltes Backup beschädigt.") from exc
    raise Invalid("Das verschlüsselte Backup ist unvollständig.")


def transfer(source, destination=None, limit=MAX_BYTES):
    digest = sha256()
    size = 0
    while block := source.read(BLOCK):
        size += len(block)
        if size > limit:
            raise Invalid("Das Backup überschreitet das Größenlimit.")
        digest.update(block)
        if destination is not None:
            destination.write(block)
    return {"bytes": size, "sha256": digest.hexdigest()}


class Writer:
    def __init__(self, archive):
        self.archive = archive
        self.entries = {}

    def add(self, name, stream):
        member(name)
        if name in self.entries or len(self.entries) >= MAX_MEMBERS:
            raise Invalid("Zu viele oder doppelte Backup-Dateien.")
        with self.archive.open(name, "w", force_zip64=True) as target:
            self.entries[name] = transfer(stream, target)

    def json(self, name, value):
        from io import BytesIO
        self.add(name, BytesIO(json_bytes(value)))


def zip_writer(path):
    return ZipFile(path, "x", ZIP_DEFLATED, compresslevel=3)


def verified_zip(path, limit):
    try:
        # ZipFile loads the central directory eagerly. Bound it before parsing members.
        with path.open("rb") as stream:
            end = zipfile._EndRecData(stream)
        if not end or end[zipfile._ECD_SIZE] > 128 * BLOCK or end[zipfile._ECD_ENTRIES_TOTAL] > MAX_MEMBERS + 1:
            raise Invalid("Das Archivverzeichnis fehlt oder ist zu groß.")
        archive = ZipFile(path)
    except (BadZipFile, OSError) as exc:
        raise Invalid("Die Datei ist kein lesbares TRC-Backup.") from exc
    try:
        infos = archive.infolist()
        if len(infos) > MAX_MEMBERS + 1 or sum(info.file_size for info in infos) > limit:
            raise Invalid("Das Backup überschreitet das Größenlimit oder den freien Speicherplatz.")
        by_name = {}
        for info in infos:
            member(info.filename)
            kind = stat.S_IFMT(info.external_attr >> 16)
            if (info.filename in by_name or info.flag_bits & 1 or kind not in {0, stat.S_IFREG}
                    or info.compress_type not in {0, ZIP_DEFLATED}):
                raise Invalid("Doppelte oder unzulässige Archiveinträge.")
            by_name[info.filename] = info
        manifest_file = by_name.pop("manifest.json", None)
        if manifest_file is None or manifest_file.file_size > MAX_MANIFEST:
            raise Invalid("Das Manifest fehlt oder ist zu groß.")
        manifest = decode(archive.read(manifest_file))
        if not isinstance(manifest, dict) or type(manifest.get("format")) is not int or manifest["format"] != FORMAT:
            raise Invalid("Diese Backup-Formatversion wird nicht unterstützt.")
        entries = manifest.get("entries")
        if not isinstance(entries, dict) or by_name.keys() != entries.keys():
            raise Invalid("Manifest und Archivinhalt stimmen nicht überein.")
        for name, info in by_name.items():
            with archive.open(info) as source:
                if transfer(source, limit=info.file_size) != entries[name]:
                    raise Invalid("Eine Backup-Prüfsumme stimmt nicht.")
        return archive, manifest
    except Exception:
        archive.close()
        raise


def open_regular(path):
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    if not stat.S_ISREG(os.fstat(descriptor).st_mode):
        os.close(descriptor)
        raise Invalid("Sonderdateien können nicht gesichert werden.")
    return os.fdopen(descriptor, "rb")
