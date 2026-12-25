"""
RIG — Report Intelligence Generator
Local backend. Run: python app.py
"""
import os
import sys

# Windowed PyInstaller exe: no console → std streams are None, which crashes
# uvicorn's logging formatter (sys.stderr.isatty()). Point them at devnull.
# Must run before any third-party import (warnings print to stderr).
if getattr(sys, "frozen", False) and sys.stderr is None:
    sys.stdout = open(os.devnull, "w")
    sys.stderr = open(os.devnull, "w")

import asyncio
import json
import logging
import re
import time
import workspace
import report
import prompts
from urllib.parse import urlsplit
import uuid
import zipfile
from io import BytesIO
from pathlib import Path

import httpx
from fastapi import BackgroundTasks, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from providers import MODELS, Router, RoutingError, allowed_model, build_pool, free_text_models, local_url

# Frozen (PyInstaller) builds extract to sys._MEIPASS; source runs sit next to this file.
_BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
VERSION = "1.3.0"

app = FastAPI(title="RIG")
log = logging.getLogger("rig")

@app.middleware("http")
async def private_api(request, call_next):
    if not request.url.path.startswith("/api/"):
        return await call_next(request)
    origin = request.headers.get("origin")
    if origin and urlsplit(origin).netloc != request.headers.get("host"):
        return JSONResponse({"error": "Open RIG directly in the local browser."}, 403)
    try:
        response = await call_next(request)
    except Exception:
        log.exception("Unexpected API failure")
        return JSONResponse({"error": "RIG could not complete that action. Check report history before starting another run."}, 500)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    field = str(exc.errors()[0]["loc"][-1])
    message = {"documents": "Select between 1 and 45 documents.",
               "metadata": "Use plain text for all project details."}.get(field)
    if field.endswith("Keys"):
        message = "Use up to 50 keys per provider, one per line."
    return JSONResponse({"error": message or "Invalid request. Refresh RIG and check the form fields."}, 422)


jobs: dict = {}
TERMINAL = {"done", "stopped", "error", "partial"}


def lookup(job_id):
    if job_id in jobs:
        active = jobs[job_id]
        if active.get("finishedAt", time.time()) >= time.time() - workspace.RETENTION:
            return active
        del jobs[job_id]
    try:
        job = workspace.restore(job_id)
    except workspace.STORAGE_ERRORS:
        return None
    if job and job["status"] not in TERMINAL:
        job["status"] = "stopped"
        job["error"] = "RIG was interrupted. Retry to finish the remaining documents."
        for i, result in enumerate(job["results"]):
            if result is None:
                job["results"][i] = {**job["info"][i], **failed(job["error"])}
        if all(not r["error"] for r in job["results"]):
            job.update(status="done", error=None)
        job["progressMessage"] = job["error"] or "All files recovered."
    return job


@app.get("/api/reports")
async def reports():
    warning = ""
    try:
        records = workspace.recent()
    except workspace.STORAGE_ERRORS:
        records = {}
        warning = workspace.UNSAVED
    for record in records.values():
        if record["status"] not in TERMINAL:
            record["status"] = "done" if record["successful"] == record["total"] else "stopped"
    for jid, job in list(jobs.items()):
        if job.get("finishedAt", time.time()) < time.time() - workspace.RETENTION:
            del jobs[jid]
        else:
            records[jid] = workspace.summary(job)
    items = [{"jobId": jid, **record} for jid, record in records.items()]
    return {"reports": sorted(items, key=lambda item: -item["createdAt"]), "warning": warning}


@app.delete("/api/reports/{job_id}")
async def delete_report(job_id: str):
    if job_id in jobs and jobs[job_id]["status"] not in TERMINAL:
        return JSONResponse({"error": "Stop generation before deleting this report."}, 409)
    try:
        if job_id not in jobs or jobs[job_id]["saveHistory"]:
            workspace.forget(job_id)
    except workspace.STORAGE_ERRORS:
        return JSONResponse({"error": "Could not delete the saved report. Check folder permissions."}, 503)
    jobs.pop(job_id, None)
    return {"ok": True}


# ── Blueprint generation ───────────────────────────────────────
def _stub_blueprint(project: dict) -> dict:
    return {
        "projectTitle": project["name"],
        "executiveObjective": project["desc"],
        "coreMethodologies": [project["standards"]],
        "primaryLocation": project["geo"],
        "mainStakeholders": [],
        "keyMilestones": [],
        "priceSummary": project["price"],
        "industryContext": "",
        "complianceFramework": []
    }


async def generate_blueprint(router: Router, project: dict, templates: dict) -> dict | None:
    messages = prompts.render(project, templates)
    text, _ = await router.generate(**messages, temp=0.3)
    try:
        text = text.strip()
        try:
            data = json.loads(text.removeprefix("```json").removesuffix("```").strip())
        except Exception:
            start = text.find("{")
            if start < 0:
                raise
            data, _ = json.JSONDecoder().raw_decode(text[start:])
        if not isinstance(data, dict):
            raise ValueError("blueprint is not a JSON object")
        return data
    except Exception:
        return None


# ── Markdown → DOCX ───────────────────────────────────────────
_INLINE = re.compile(r'(\*\*.+?\*\*|__.+?__|\*.+?\*|_.+?_|`.+?`)')


def _add_inline(p, text: str):
    """Bold/italic/code runs. ponytail: no nested emphasis — good enough for LLM output."""
    for part in _INLINE.split(text):
        if not part:
            continue
        if len(part) > 4 and part[:2] in ("**", "__") and part[:2] == part[-2:]:
            p.add_run(part[2:-2]).bold = True
        elif len(part) > 2 and part[0] == part[-1] == "`":
            r = p.add_run(part[1:-1]); r.font.name = "Consolas"
        elif len(part) > 2 and part[0] == part[-1] in "*_":
            p.add_run(part[1:-1]).italic = True
        else:
            p.add_run(part)


def _is_table_sep(row: str) -> bool:
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c) for c in cells)


def md_to_docx(md: str, project=None, name=None) -> bytes:
    from docx import Document
    from docx.shared import Pt
    doc = Document()
    if project and name:
        report.style_report(doc, project, name)
    lines = md.splitlines()
    if project and lines and lines[0].strip().startswith("# "):
        if lines[0][2:].strip().casefold() in {name.casefold(), project["name"].casefold()}:
            lines.pop(0)
    i, code = 0, None
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            if code is None:
                code = []
            else:
                r = doc.add_paragraph().add_run("\n".join(code))
                r.font.name, r.font.size = "Consolas", Pt(9)
                code = None
            i += 1
            continue
        if code is not None:
            code.append(line)
            i += 1
            continue
        if line.strip().startswith("|") and i + 1 < len(lines) and _is_table_sep(lines[i + 1]):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not _is_table_sep(lines[i]):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            if rows:
                cols = max(map(len, rows))
                if cols > 32:
                    raise ValueError('Table too wide')
                t = doc.add_table(rows=len(rows), cols=cols)
                t.style = "Table Grid"
                for ri, row in enumerate(rows):
                    cells = t.rows[ri].cells
                    for ci in range(min(len(row), cols)):
                        p = cells[ci].paragraphs[0]
                        _add_inline(p, row[ci])
                        if ri == 0:
                            for run in p.runs:
                                run.bold = True
                report.style_table(t, rows)
            continue
        m = re.match(r'^(#{1,6})\s+(.*)', line)
        if m:
            level = max(1, len(m.group(1)) - int(bool(project)))
            _add_inline(doc.add_heading(level=level), m.group(2))
        elif re.match(r'^\s*(-{3,}|\*{3,}|_{3,})\s*$', line):
            pass  # horizontal rule — no native docx equivalent, skip
        elif line.lstrip().startswith(">"):
            _add_inline(doc.add_paragraph(style="Quote"), line.lstrip()[1:].strip())
        elif (m := re.match(r'^\s*([-*+]|\d+\.)\s+(.*)', line)):
            # ponytail: "List Number" style continues one numbering sequence across lists
            style = "List Number" if m.group(1)[0].isdigit() else "List Bullet"
            _add_inline(doc.add_paragraph(style=style), m.group(2))
        elif line.strip():
            _add_inline(doc.add_paragraph(), line.strip())
        i += 1
    if code:
        r = doc.add_paragraph().add_run("\n".join(code))
        r.font.name, r.font.size = "Consolas", Pt(9)
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


# ── Single document generation ─────────────────────────────────
async def generate_document(router, job, doc):
    project, length = job["project"], job["length"]
    try:
        if "contents" in doc:
            content, provider = doc["contents"], "local"
        else:
            messages = prompts.render(project, job["prompts"], doc=doc, blueprint=job["blueprint"], length=length)
            content, provider = await router.generate(**messages, temp=0.4)
        if re.match(r"(?i)^(?:I(?:'m| am) sorry|I cannot (?:assist|provide|generate)|As an AI)", content):
            return failed("The model declined this document. Check the project description or choose another model.")
        if doc.get("id") and provider != "local" and len(re.findall(r"\w+", content)) < 30:
            return {**failed("The model returned fewer than 30 words. The draft was excluded from the ZIP. Choose a different model and retry."),
                    "hasDraft": True, "markdown": content}
        docx = await asyncio.to_thread(md_to_docx, content, project, doc['name'])
        return {"wordCount": len(content.split()), "error": False, "usedProvider": provider,
                "docx": docx, "markdown": content, "review": report.review_note(content, length) if provider != "local" else ""}
    except RoutingError as exc:
        return failed(str(exc))
    except Exception:
        log.exception("Document creation failed")
        if "content" in locals():
            return {**failed("Word export failed. Copy the draft from the preview, then retry."), "markdown": content, "hasDraft": True}
        return failed("Generation stopped unexpectedly. Check provider settings and retry.")


def failed(message):
    return {"wordCount": 0, "error": True, "errorMessage": message, "markdown": "", "docx": None}


def _uniq(name: str, seen: set) -> str:
    if name.casefold() not in seen:
        seen.add(name.casefold())
        return name
    stem, dot, ext = name.rpartition(".")
    if not dot:
        stem, ext = name, ""
    else:
        ext = "." + ext
    n = 2
    while f"{stem}-{n}{ext}".casefold() in seen:
        n += 1
    name = f"{stem}-{n}{ext}"
    seen.add(name.casefold())
    return name


# ── Job runner ─────────────────────────────────────────────────
def doc_info(doc, seen):
    name = doc["name"]
    safe = re.sub(r"[^A-Za-z0-9_-]", "", name.replace(" ", "_"))[:80] or "document"
    category = re.sub(r"[^A-Za-z0-9_-]", "", doc["cat"])[:48] or "GENERAL"
    reserved = r"(?i:con|prn|aux|nul|com[1-9]|lpt[1-9])"
    if re.fullmatch(reserved, safe):
        safe = "_" + safe
    if re.fullmatch(reserved, category):
        category = "_" + category
    return {"docName": name, "category": category, "fileName": _uniq(f"{category}/{safe}.docx", seen)}


def completed(job):
    return [r for r in job["results"] if r is not None]


async def run_job(job_id, pool):
    job = jobs[job_id]
    job["task"] = asyncio.current_task()
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(300, connect=10)) as client:
            router = Router(pool, job, client)
            if job["blueprint"] is None:
                job.update(status="generating_blueprint", progressMessage="Preparing the shared project blueprint…")
                try:
                    job["blueprint"] = await generate_blueprint(router, job["project"], job["prompts"])
                except RoutingError:
                    job["blueprint"] = None
                if not job["blueprint"]:
                    job["blueprint"] = _stub_blueprint(job["project"])
                    job["notice"] = "The shared outline was unavailable. Documents use your project details. Check consistency before sharing."

            job.update(status="generating", progressMessage="Writing documents…")
            workspace.checkpoint(job_id, job)
            indices = [i for i, doc in enumerate(job["docs"]) if "contents" in doc]
            pending = iter(i for i, result in enumerate(job["results"]) if result is None and i not in indices)

            async def worker():
                for i in pending:
                    doc = job["docs"][i]
                    job["writing"][i] = doc["name"]
                    result = await generate_document(router, job, doc)
                    job["results"][i] = {**job["info"][i], **result}
                    job["writing"].pop(i, None)
                    workspace.checkpoint(job_id, job, [i])
                    action = "Failed" if result["error"] else "Generated"
                    job["progressMessage"] = f"{action} — {doc['name']}"

            workers = [asyncio.create_task(worker()) for _ in range(min(len(pool), len(job["docs"]), 8))]
            try:
                await asyncio.gather(*workers)
            finally:
                for task in workers:
                    task.cancel()
                await asyncio.gather(*workers, return_exceptions=True)

            for i in indices:
                if any(r["error"] for r in completed(job)):
                    result = failed("The index will be created when the remaining files are ready.")
                else:
                    result = await generate_document(router, job, job["docs"][i])
                job["results"][i] = {**job["info"][i], **result}
    except asyncio.CancelledError:
        job["error"] = "Generation stopped. Retry to finish the remaining documents."
    except Exception:
        log.exception("Job %s failed", job_id)
        job["error"] = "Generation interrupted. Retry the remaining documents."
    finally:
        job.pop("task", None)
        for i, result in enumerate(job["results"]):
            if result is None:
                job["results"][i] = {**job["info"][i], **failed(job["error"] or "Interrupted")}
        ok = sum(not r["error"] for r in job["results"])
        total = len(job["results"])
        job["status"] = "done" if ok == total else "partial" if ok else "error"
        if job.get("stopRequested") and ok < total:
            job["status"] = "stopped"
        if not ok and not job["error"]:
            job["error"] = job["results"][0]["errorMessage"]
        job["progressMessage"] = f"{ok} of {total} documents ready"
        job["finishedAt"] = time.time()
        job["writing"].clear()
        workspace.checkpoint(job_id, job, range(total))


# ── API routes ─────────────────────────────────────────────────
class Draft(BaseModel):
    metadata: dict[str, str] = Field(default_factory=dict)
    documents: list[dict] = Field(default_factory=list, max_length=45)
    length: str = "full"
    prompts: dict[str, str] = Field(default_factory=dict, max_length=60)


def prepare_draft(req: Draft):
    if not req.documents or req.length not in ("concise", "full"):
        raise ValueError("Choose documents and a valid length.")
    prompts.validate(req.prompts)
    project = prompts.project_from(req.metadata)
    docs, info, seen = [], [], set()
    for doc in req.documents:
        if not isinstance(doc.get("name"), str) or not doc["name"].strip():
            raise ValueError("Each document needs a name.")
        notes = doc.get("notes", "")
        if not isinstance(notes, str) or len(notes) > 3000:
            raise ValueError("Keep instructions for each document within 3,000 characters.")
        cleaned = {"id": str(doc.get("id", "")), "name": doc["name"].strip(), "cat": str(doc.get("cat", "general")),
                   "tip": str(doc.get("tip", "")), "notes": notes.strip()}
        docs.append(cleaned)
        info.append(doc_info(cleaned, seen))
    for doc in docs:
        if doc["id"] == "tableofcontent" and len(docs) > 1:
            use_model = doc["notes"] or "guide.tableofcontent" in req.prompts
            doc["index" if use_model else "contents"] = "\n\n".join(
                f"{i}. **{item['docName']}** — `{item['fileName']}`"
                for i, item in enumerate(info, 1))
    relevant = {"category." + d["cat"] for d in docs} | {"guide." + d["id"] for d in docs}
    custom = {k: v for k, v in req.prompts.items() if "." not in k or k in relevant}
    return {"project": project, "docs": docs, "info": info, "results": [None] * len(docs),
            "blueprint": None, "length": req.length, "prompts": custom}


@app.get("/api/prompts")
async def prompt_templates():
    return {"defaults": prompts.DEFAULTS, "slots": prompts.SLOTS}


@app.post("/api/prompts/preview")
async def preview_prompts(req: Draft, document: int = -1):
    try:
        job = prepare_draft(req)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, 400)
    if not -1 <= document < len(job["docs"]):
        return JSONResponse({"error": "Choose a document to preview."}, 400)
    doc = None if document == -1 else job["docs"][document]
    if doc and "contents" in doc:
        return {"system": "Local index. No AI request is needed.", "prompt": doc["contents"]}
    return prompts.render(job["project"], job["prompts"], doc=doc, length=job["length"])


@app.get("/api/reports/{job_id}/draft")
async def report_draft(job_id: str):
    job = lookup(job_id)
    if not job:
        return JSONResponse({"error": "Report unavailable. Check report history."}, 404)
    return {"metadata": job["project"], "length": job["length"], "prompts": job.get("prompts", {}),
            "documents": [{"id": d.get("id", ""), "notes": d.get("notes", "")} for d in job["docs"]],
            "saveHistory": job["saveHistory"]}


class GenerateRequest(Draft):
    provider: str = "openrouter"
    ollamaUrl: str = ""
    ollamaModel: str = MODELS["ollama"][0]
    groqKeys: list[str] = Field(default_factory=list, max_length=50)
    groqModel: str = MODELS["groq"][0]
    openrouterKeys: list[str] = Field(default_factory=list, max_length=50)
    openrouterModel: str = MODELS["openrouter"][0]
    geminiKeys: list[str] = Field(default_factory=list, max_length=50)
    geminiModel: str = MODELS["gemini"][0]
    providerOrder: list[str] = []
    disabledKeys: list[str] = []
    retryOf: str = ""
    saveHistory: bool = False
    savedProviders: list[str] = []
    requestId: uuid.UUID | None = None


@app.post("/api/generate")
async def start_generation(req: GenerateRequest, bg: BackgroundTasks):
    for old, job in list(jobs.items()):
        if job.get("finishedAt", time.time()) < time.time() - 6 * 3600:
            del jobs[old]
    job_id = str(req.requestId or uuid.uuid4())
    if job_id in jobs or (req.requestId and req.saveHistory and lookup(job_id)):
        return {"jobId": job_id}
    if req.savedProviders:
        try:
            saved = workspace.read_keys()
        except workspace.STORAGE_ERRORS:
            return JSONResponse({"error": "Could not read saved keys. Check your user profile and try again."}, 503)
        for prov in req.savedProviders:
            if prov in workspace.CLOUD:
                keys = [key if workspace.key_id(key) not in saved["paused"] else "" for key in saved[prov]]
                setattr(req, prov + "Keys", keys)
    try:
        pool = build_pool(req)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, 400)

    if req.retryOf:
        original = lookup(req.retryOf)
        if not original:
            return JSONResponse({"error": "Previous package expired. Start a new package."}, 404)
        if original["status"] not in {"partial", "error", "stopped"}:
            return JSONResponse({"error": "No failed documents to retry."}, 409)
        # Reuse the original facts, filenames, blueprint and completed files, never old credentials.
        job = {k: original[k] for k in ("project", "docs", "info", "blueprint", "length", "notice")}
        job["prompts"] = original.get("prompts", {})
        req.saveHistory = original["saveHistory"]
        if job["notice"] and not any(not r["error"] for r in original["results"]):
            job.update(blueprint=None, notice="")
        job["results"] = [None if r["error"] else r for r in original["results"]]
    else:
        if "name" in req.metadata and not req.metadata["name"].strip():
            return JSONResponse({"error": "Enter a project name before continuing."}, 400)
        try:
            job = prepare_draft(req)
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, 400)

    job.setdefault("notice", "")
    job.update(status="queued", progressMessage="Starting…", error=None, keyStatus={}, writing={},
               createdAt=time.time(), saveHistory=req.saveHistory, storageWarning="")
    workspace.checkpoint(job_id, job, range(len(job["docs"])))
    jobs[job_id] = job
    bg.add_task(run_job, job_id, pool)
    return {"jobId": job_id}


@app.post("/api/stop/{job_id}")
async def stop_job(job_id: str):
    job = lookup(job_id)
    if not job:
        return JSONResponse({"error": "Job not found"}, 404)
    if job.get("task") and not job.get("stopRequested"):
        job["stopRequested"] = True
        job["task"].cancel()
    return {"status": job["status"]}


@app.get("/api/status/{job_id}")
async def get_status(job_id: str):
    job = lookup(job_id)
    if not job:
        return JSONResponse({"error": "Job not found"}, 404)
    results = completed(job)
    statuses = {}
    for key, entry in job["keyStatus"].items():
        statuses[key] = {**entry, "cooldownLeft": max(0, int(entry["retryAt"] - time.time()))}
    return {
        **workspace.summary(job), "progressMessage": job["progressMessage"],
        "notice": job["notice"], "storageWarning": job["storageWarning"],
        "writing": list(job.get("writing", {}).values()), "length": job["length"],
        "saveHistory": job["saveHistory"],
        "total": len(job["docs"]), "current": len(results),
        "successful": sum(not r["error"] for r in results),
        "results": [{k: v for k, v in r.items() if k not in {"markdown", "docx"}} for r in results],
        "error": job["error"], "keyStatus": statuses,
    }


@app.get("/api/document/{job_id}/{index}")
async def get_document(job_id: str, index: int):
    job = lookup(job_id)
    results = completed(job) if job else []
    if index < 0 or index >= len(results):
        return JSONResponse({"error": "Not found"}, 404)
    return {k: v for k, v in results[index].items() if k != "docx"}


@app.get("/api/word/{job_id}/{index}")
async def word_file(job_id: str, index: int):
    job = lookup(job_id)
    results = completed(job) if job else []
    if not 0 <= index < len(results) or not results[index]["docx"]:
        return JSONResponse({"error": "This Word file is not available. Retry the document."}, 404)
    r = results[index]
    return Response(content=r["docx"],
                    media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": 'attachment; filename="' + r["fileName"].split("/")[-1] + '"'})


def make_zip(results):
    buf = BytesIO()
    # Word files are already compressed.
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as archive:
        for r in results:
            archive.writestr(r["fileName"], r["docx"])
    return buf.getvalue()


@app.get("/api/download/{job_id}")
async def download(job_id: str):
    job = lookup(job_id)
    if not job:
        return JSONResponse({"error": "Job not found"}, 404)
    results = [r for r in completed(job) if r["docx"]]
    if not results:
        return JSONResponse({"error": "No Word documents ready yet."}, 409)
    return Response(content=await asyncio.to_thread(make_zip, results), media_type="application/zip",
                    headers={"Content-Disposition": "attachment; filename=RIG_Report_Package.zip",
                             "Cache-Control": "no-store"})


@app.get("/api/models/{provider}")
async def get_models(provider: str, url: str = ""):
    if provider not in MODELS:
        return JSONResponse({"error": "Unknown provider"}, 404)
    if provider == "ollama" and not local_url(url):
        return JSONResponse({"error": "Use a local Ollama URL."}, 400)
    try:
        if provider in ("openrouter", "ollama"):
            async with httpx.AsyncClient(timeout=6) as client:
                if provider == "openrouter":
                    response = await client.get("https://openrouter.ai/api/v1/models")
                    response.raise_for_status()
                    return {"models": free_text_models(response.json())}
                response = await client.get(f"{url.rstrip('/')}/api/tags")
                response.raise_for_status()
                models = [item["name"] for item in response.json()["models"]
                          if not item.get("remote_host") and allowed_model("ollama", item["name"])]
                if models:
                    return {"models": models}
    except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return {"models": MODELS[provider], "fallback": provider in ("openrouter", "ollama")}


@app.get("/health")
async def health():
    return {"ok": True, "v": VERSION}


@app.get("/api/keys")
async def get_keys():
    try:
        return workspace.key_cards(workspace.read_keys())
    except workspace.STORAGE_ERRORS:
        return JSONResponse({"error": "Cannot read .rig_keys.json. Check the file and its permissions. Existing keys have been preserved."}, 503)


@app.post("/api/keys")
async def put_keys(req: dict):
    try:
        data = workspace.read_keys()
        try:
            workspace.change_keys(data, req)
        except ValueError as err:
            return JSONResponse({"error": str(err)}, 400)
        return workspace.key_cards(data)
    except workspace.STORAGE_ERRORS:
        return JSONResponse({"error": "Could not save keys. Check free disk space and access to your home folder."}, 503)


# ── Serve frontend ─────────────────────────────────────────────
app.mount("/assets", StaticFiles(directory=str(_BASE / "assets")), name="assets")

@app.get("/")
async def index():
    return FileResponse(_BASE / "index.html")


def _free_port(preferred: int = 8000, tries: int = 11) -> int:
    import socket
    for port in range(preferred, preferred + tries):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


if __name__ == "__main__":
    import uvicorn
    if "--self-test" in sys.argv:
        from docx import Document
        sample = Document(BytesIO(md_to_docx(
            "## Scope\n\n| Task | Owner |\n| --- | --- |\n| Review | Lead |",
            {"name": "Project"}, "Report")))
        assert sample.paragraphs[0].text == "Report"
        assert sample.tables[0].cell(1, 0).text == "Review"
        assert (_BASE / "assets/js/app.js").is_file()
        sys.exit(0)
    port = int(os.environ.get("PORT", 0)) or _free_port()
    host = os.environ.get("HOST", "127.0.0.1")
    print(f"\n  RIG — Report Intelligence Generator\n  http://localhost:{port}\n")
    if getattr(sys, "frozen", False) or "--open-browser" in sys.argv:
        import threading
        import webbrowser

        def open_when_ready():
            import socket
            for _ in range(80):
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.3):
                        break
                except OSError:
                    time.sleep(0.15)
            else:
                return
            webbrowser.open(f"http://localhost:{port}")

        threading.Thread(target=open_when_ready, daemon=True).start()
    uvicorn.run(app, host=host, port=port)
