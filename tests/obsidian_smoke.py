"""Real CouchDB and upstream CLI smoke, using only isolated synthetic databases."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import subprocess
from time import monotonic, sleep
from uuid import uuid4

import httpx

from trc.obsidian import sync
from trc.obsidian.proxy import serve
from trc.obsidian.metadata import for_file
from trc.rag.extract import SUFFIXES

COUCH = os.environ.get("TRC_TEST_COUCH","http://127.0.0.1:15984")
AUTH = ("synthetic","local-fixture-secret")
URI = Path(__file__).with_name("obsidian-setup-uri.txt").read_text().strip()
SECRET = "synthetic-vault-key"
CONTENT = "---\ntags: [synthetic]\n---\n# Netzwerk\n\n[[Router]] und #lab. OBSTESTMARKER."
APP_ROOT = sync.ROOT
REMOTE = httpx.Client(base_url=COUCH, auth=AUTH,timeout=25,trust_env=False)


def couch(method, path, **options):
    reply = REMOTE.request(method,path,**options)
    reply.raise_for_status()
    return reply.json()


def run_cli(directory, settings, *args, content=None):
    process = subprocess.run(["node",str(sync.BUNDLE),str(directory),"--settings",str(settings),*args],
                             input=content.encode() if content else None,capture_output=True,timeout=70)
    assert process.returncode == 0, (args[:1],process.stderr.decode()[-1500:])


def producer(root, profile, name, notes):
    writer = root/name
    writer.mkdir()
    settings = writer/"settings.json"
    subprocess.run(["node",str(sync.BUNDLE),"init-settings",str(settings)],check=True,stdout=subprocess.DEVNULL)
    config = json.loads(settings.read_text())
    config.update({key:getattr(profile,key) for key in sync.UPSTREAM if getattr(profile,key) not in (None,"")})
    config.update(couchDB_URI=profile.url,couchDB_DBNAME=profile.database,couchDB_USER=profile.username,
                  couchDB_PASSWORD=profile.password,isConfigured=True,remoteType="")
    settings.write_text(json.dumps(config))
    couch("PUT","/"+profile.database,params={"n":1})
    for path,text in notes.items():
        run_cli(writer,settings,"put",path,content=text)
    run_cli(writer,settings,"sync")
    return writer,settings


def authoritative(db):
    packed = [couch("GET","/"+db)["update_seq"],
              couch("GET","/"+db+"/_all_docs",params={"include_docs":"true"}),
              couch("GET","/"+db+"/_local_docs",params={"include_docs":"true"})]
    return hashlib.sha256(json.dumps(packed,sort_keys=True).encode()).hexdigest()


def export(vault, profile, **kwargs):
    before = authoritative(profile.database)
    info = sync.run(vault,profile,**kwargs)
    assert authoritative(profile.database)==before,"Ein Remote-Dokument oder Checkpoint wurde verändert"
    sync.save_json(sync.location(vault)/"current.json",info)
    return info


def error(function, expected):
    try:
        function()
    except expected:
        return
    raise AssertionError("Fehlererwartung blieb aus")


def eventually(request, matches, timeout=100):
    end = monotonic()+timeout
    while monotonic()<end:
        result = request()
        if matches(result):
            return result
        sleep(1)
    raise AssertionError("Zeitlimit für lokale Synchronisation oder Indexierung")


def app_test(plain, encrypted, writer, settings):
    url = os.environ.get("TRC_TEST_APP")
    if not url:
        return
    secrets = (AUTH[1],SECRET,"synthetic-setup-key",URI)
    admin = os.environ["TRC_TEST_ADMIN"]
    chat = os.environ["TRC_TEST_CHAT"]
    workflow = os.environ["TRC_TEST_WORKFLOW"]
    with httpx.Client(base_url=url+"/api/v1",timeout=60,trust_env=False) as client:
        def request(method,path,*,token=admin,check=200,**opts):
            response = client.request(method,path,headers={"Authorization":"Bearer "+token},**opts)
            assert response.status_code == check,(path,response.status_code)
            assert not any(value in response.text for value in secrets)
            return response.json()

        request("GET","/admin/obsidian",token=chat,check=401)
        request("GET","/admin/obsidian",token=workflow,check=401)
        before = authoritative(plain.database),authoritative(encrypted.database)
        saved = request("POST","/admin/obsidian",json=plain.model_dump())
        assert saved["has_password"]
        q = {"label":"Setup-Vault","setup_uri":URI,"setup_passphrase":"synthetic-setup-key","url":COUCH}
        proposed = request("POST","/admin/obsidian/setup?preview=true",json=q)
        assert proposed["database"]==encrypted.database and proposed["has_passphrase"]
        other = request("POST","/admin/obsidian/setup?preview=false",json=q)
        assert other["id"]!=saved["id"]
        vaults = {saved["id"], other["id"]}
        status = eventually(lambda:request("GET","/admin/obsidian"),
                            lambda result: vaults <= {row["id"] for row in result["vaults"] if row["sync"].get("state")=="ready"})
        assert all(row["files"]>=1 for row in status["vaults"])
        def index():
            return request("GET","/knowledge/documents",params={"source":"obsidian","q":"common.md"})["documents"]
        docs = eventually(index,lambda rows:len(rows)==2 and all(r["state"]=="done" for r in rows),130)
        assert len({doc["path"] for doc in docs})==2
        path = next(doc["path"] for doc in docs if saved["id"] in doc["path"])
        assert "OBSTESTMARKER" in request("GET","/intelligence/obsidian-note",token=chat,params={"path":path})["text"]
        request("GET","/intelligence/obsidian-note",token=workflow,check=401,params={"path":path})
        session = request("POST","/intelligence/chats",check=201,token=chat,json={"mode":"knowledge","profile":"jarvis"})
        chat_path = "/intelligence/chats/"+session["id"]
        ident = request("POST",chat_path+"/messages",check=202,token=chat,
                        json={"request_id":uuid4().hex,"text":"OBSTESTMARKER"})["id"]
        result = eventually(lambda:request("GET",chat_path,token=chat),
                            lambda result: any(row["id"]==ident and row["state"]!="running" for row in result["messages"]))
        answer = next(row for row in result["messages"] if row["id"]==ident)
        assert any(item["title"].startswith("Obsidian") and "common.md" in item["title"]
                   for item in answer.get("sources",[])), answer
        policy = request("GET","/admin/intelligence")["policy"]
        request("PUT","/admin/intelligence",json={**policy,"engine_enabled":True})
        try:
            def new_chat():
                session = request("POST","/intelligence/chats",check=201,token=chat,
                                  json={"mode":"auto","profile":"jarvis"})
                return "/intelligence/chats/"+session["id"]

            def ask(chat_path, question):
                ident = request("POST",chat_path+"/messages",check=202,token=chat,
                                json={"request_id":uuid4().hex,"text":question})["id"]
                return eventually(lambda:request("GET",chat_path,token=chat)["messages"][-1],
                                  lambda row:row["id"]==ident and row["state"]!="running")

            def publish_code(code):
                name = "Gartenlaube Plan.md"
                run_cli(writer,settings,"put",name,content=f"# Lageplan\nDie Zugangsnummer lautet {code}.")
                run_cli(writer,settings,"sync")
                request("POST","/admin/obsidian/"+saved["id"]+"/action",json={"action":"sync"})
                return eventually(lambda:request("POST","/knowledge/query",
                                                 json={"question":"Zugangsnummer Gartenlaube "+code,
                                                       "prefix":"obsidian-"+saved["id"]+"/"+name}),
                                  lambda value:any(code in hit["excerpt"] for hit in value["sources"]),130)

            publish_code("12345")
            session = new_chat()
            question = "Was steht in den Gartenlaubenplänen?"
            first = ask(session, question)
            assert "12345" in first["body"] and any("Gartenlaube Plan.md" in item["title"]
                                                  for item in first.get("sources", [])), first
            publish_code("98765")
            for active in (session, new_chat()):
                updated = ask(active, "Suche nur in Obsidian: " + question)
                assert "98765" in updated["body"] and "12345" not in updated["body"], updated
            before = authoritative(plain.database),authoritative(encrypted.database)
        finally:
            request("PUT","/admin/intelligence",json=policy)
        before_restart = sync.load_json(APP_ROOT/"worker.json")["pid"]
        request("POST","/admin/obsidian-service",json={"action":"restart"})
        eventually(lambda:sync.load_json(APP_ROOT/"worker.json",{}),
                   lambda value: value.get("pid") not in {None,before_restart},90)
        assert len(index())==2
        command = "/admin/obsidian/"+saved["id"]+"/action"
        request("POST",command,check=409,json={"action":"remove"})
        request("POST",command,json={"action":"remove","confirmed":True})
        eventually(index,lambda rows:len(rows)==1 and rows[0]["state"]=="done",90)
        assert before==(authoritative(plain.database),authoritative(encrypted.database))
        print("Control Center API, Rollen, RAG, Quellen, lokale Entfernung und separierte Vaults geprüft.")


def main():
    decoded = sync.setup_uri(URI,"synthetic-setup-key")
    assert decoded["database"]=="trc-encrypted-fixture" and decoded["passphrase"]==SECRET
    error(lambda:sync.setup_uri(URI,"wrong-setup"),sync.SyncError)
    assert sync.ATTACHMENTS <= SUFFIXES
    base = dict(url=COUCH,username=AUTH[0],password=AUTH[1])
    plain = sync.Profile(label="Erster Vault",database="trc-plain-"+uuid4().hex,**base)
    encrypted = sync.Profile.model_validate({**decoded,**base,"label":"Zweiter Vault"})
    app_enabled = bool(os.environ.get("TRC_TEST_APP"))
    if not app_enabled:
        # Keep test executions independent when reusing the isolated local CouchDB.
        encrypted = encrypted.model_copy(update={"database":"trc-private-"+uuid4().hex})
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        sync.ROOT = root/"reader"
        plain_vault,encrypted_vault = uuid4().hex,uuid4().hex
        writer,settings = producer(root,plain,"plain",{"common.md":CONTENT,"Nested/Deleted.md":"Alt",
                                                        ".obsidian/private.md":"must not index",
                                                        "sync-settings.md":"must not index"})
        producer(root,encrypted,"encrypted",{"common.md":"Eindeutig verschlüsselter zweiter Vault"})
        sync.connection_test(plain)
        expected = export(plain_vault,plain)
        assert set(expected["files"])=={"common.md","Nested/Deleted.md"},expected
        proven = export(encrypted_vault,encrypted)
        assert set(proven["files"])=={"common.md"},proven
        directory = sync.location(encrypted_vault)/"snapshots"/proven["generation"]
        assert "verschlüsselter zweiter Vault" in (directory/"common.md").read_text()
        roots = dict(sync.source_roots())
        assert roots["obsidian-"+plain_vault] != roots["obsidian-"+encrypted_vault]
        note = for_file("obsidian-"+plain_vault,"common.md",roots["obsidian-"+plain_vault],CONTENT.encode())
        assert note["wiki_links"]==["Router"] and note["tags"]==["synthetic","lab"] and "synthetic" in note["frontmatter"]
        wrong = encrypted.model_copy(update={"passphrase":"wrong-vault-key"})
        original = authoritative(encrypted.database)
        error(lambda:sync.run(encrypted_vault,wrong,force=True),sync.SyncError)
        assert sync.current(encrypted_vault)==proven and authoritative(encrypted.database)==original
        absent = plain.model_copy(update={"url":"http://127.0.0.1:1"})
        error(lambda:sync.run(plain_vault,absent),httpx.HTTPError)
        assert sync.current(plain_vault)==expected
        assert export(plain_vault,plain)["generation"]==expected["generation"]
        run_cli(writer,settings,"put","common.md",content=CONTENT+"\nGEÄNDERT")
        run_cli(writer,settings,"put","Nested/Renamed.md",content="Umbenannt")
        run_cli(writer,settings,"put","New.md",content="Neu")
        run_cli(writer,settings,"rm","Nested/Deleted.md")
        run_cli(writer,settings,"sync")
        changed = export(plain_vault,plain)
        assert set(changed["files"])=={"common.md","Nested/Renamed.md","New.md"}
        assert "GEÄNDERT" in (sync.location(plain_vault)/"snapshots"/changed["generation"]/"common.md").read_text()
        before = authoritative(plain.database)
        with serve(plain,sync.context(plain)) as (local, _, _, denied):
            base_url = local+"/"+plain.database
            for method,path in (("PUT",""),("PUT","/x"),("DELETE","/common.md"),("POST","/_bulk_docs"),
                                 ("POST","/_purge"),("PUT","/_security")):
                assert httpx.request(method,base_url+path,json={},timeout=5).status_code==403
            assert httpx.post(base_url+"/_all_docs",json={"keys":[]},timeout=5).status_code==200
            assert len(denied)==6
        assert authoritative(plain.database)==before
        print("CouchDB 3.5 und LiveSync: Erstimport, E2EE, Setup, Änderungen, Umbenennen, Löschung, Ausfall und Schreibschutz geprüft.")
        app_test(plain,encrypted,writer,settings)


if __name__ == "__main__":
    main()
