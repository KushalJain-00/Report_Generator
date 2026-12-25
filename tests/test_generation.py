"""Offline regression tests. All provider calls use synthetic responses."""
import asyncio
import re
import tempfile
import uuid
from pathlib import Path
import workspace
import unittest
import zipfile
from io import BytesIO
from unittest.mock import patch

import httpx
from docx import Document

import app
import providers


def chat(text, finish="stop"):
    return httpx.Response(200, json={"choices": [{"message": {"content": text}, "finish_reason": finish}]})


class GenerationTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        app.jobs.clear()
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(workspace, "ROOT", root))
        self.enterContext(patch.object(workspace, "KEYS_FILE", root/"keys.json"))
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app.app), base_url="http://test")
        self.addAsyncCleanup(self.client.aclose)
        self.enterContext(patch.object(providers, "OPENROUTER_INTERVAL", 0))
        self.data = {"openrouterKeys": ["test-secret"], "documents": [{"name": "Overview"}]}

    async def run_package(self, data=None):
        resp = await self.client.post("/api/generate", json=data or self.data)
        self.assertEqual(resp.status_code, 200, resp.text)
        self.job_id = resp.json()["jobId"]
        status = await self.client.get("/api/status/" + self.job_id)
        self.assertNotIn("test-secret", status.text)
        return status.json()

    async def archive(self):
        return await self.client.get("/api/download/" + self.job_id)

    async def test_all_templates_real_docx_round_trip(self):
        templates = re.findall(r"\{id:'([^']+)',name:(.+?),cat:'([^']+)'", (app._BASE / "assets/js/app.js").read_text(encoding="utf8"))
        self.assertEqual(len(templates), 44)
        self.data["documents"] = [{"name": n[1:-1], "id": key, "cat": cat} for key,n,cat in templates]
        self.data["saveHistory"] = True
        calls = []

        async def respond(client, url, **options):
            body = options["json"]
            calls.append(body)
            if len(calls) == 1:
                return chat('{"executiveObjective":"Reduce losses"}')
            return chat("# Report\n\n" + "Review the status of the project. " * 10 + "Valid content\x00\n\n| Item | Cost |\n| --- | --- |\n| Audit | 42 |")

        with patch.object(httpx.AsyncClient, "post", self.mock_outbound(respond)):
            status = await self.run_package()
        self.assertEqual(status["status"], "done")
        self.assertEqual(status["successful"], 44)
        self.assertEqual(len(calls), 44)
        self.assertIn("Reduce losses", calls[1]["messages"][1]["content"])
        self.assertEqual(calls[1]["provider"]["max_price"]["completion"], 0)
        with zipfile.ZipFile(BytesIO((await self.archive()).content)) as package:
            self.assertEqual(package.namelist(), [r["fileName"] for r in status["results"]])
            for filename in package.namelist():
                doc = Document(BytesIO(package.read(filename)))
                if "Table_of_Contents" in filename:
                    self.assertIn("Brief_Overview.docx", " ".join(p.text for p in doc.paragraphs))
                else:
                    self.assertEqual(doc.tables[0].cell(1, 1).text, "42")
                self.assertIn("PAGE",doc.sections[0].footer._element.xml)

    def mock_outbound(self, handler):
        real = httpx.AsyncClient.post

        async def send(client, url, **options):
            if client is self.client:
                return await real(client, url, **options)
            return await handler(client, url, **options)
        return send

    async def test_missing_model_falls_back_without_disabling_key(self):
        self.data["openrouterModel"] = "old/model:free"
        models = []

        async def respond(client, url, **options):
            models.append(options["json"]["model"])
            if len(models) == 1:
                return httpx.Response(404)
            return chat("Document content")
        with patch.object(httpx.AsyncClient, "post", self.mock_outbound(respond)):
            status = await self.run_package()
        self.assertEqual(models, ["old/model:free", "openrouter/free", "openrouter/free"])
        self.assertEqual(status["status"], "done")
        self.assertEqual(status["keyStatus"]["openrouter#0"]["state"], "active")

    async def test_no_fake_success_or_empty_zip_and_key_is_reusable(self):
        self.data["documents"] *= 44

        async def rejected(client, url, **options):
            return httpx.Response(401, json={"error": "test-secret"})
        with patch.object(httpx.AsyncClient, "post", self.mock_outbound(rejected)):
            result = await self.run_package()
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["successful"], 0)
        self.assertIn("401", result["error"])
        self.assertNotIn("disabled", str(result))
        self.assertEqual((await self.archive()).status_code, 409)
        with patch("providers.request_text", return_value="Usable document"):
            self.assertEqual((await self.run_package({**self.data, "documents": [{"name": "Retry"}]}))["status"], "done")

    async def test_partial_retry_preserves_original_files_and_order(self):
        self.data["documents"] *= 3
        with patch("providers.request_text", side_effect=["Blueprint", "First success", providers.ProviderError("Forbidden",403)]) as generate:
            status = await self.run_package()
            self.assertEqual(generate.await_count, 3)
        self.assertEqual(status["status"], "partial")
        original = zipfile.ZipFile(BytesIO((await self.archive()).content))
        self.assertEqual(len(original.namelist()), 1)
        with patch("providers.request_text", return_value="New content") as retry:
            result = await self.run_package({"retryOf":self.job_id, "groqKeys":["other"]})
            self.assertEqual(retry.await_count, 2)
        self.assertEqual(result["status"], "done")
        with zipfile.ZipFile(BytesIO((await self.archive()).content)) as package:
            self.assertEqual(len(set(package.namelist())), 3)
            self.assertEqual(package.namelist(), [r["fileName"] for r in result["results"]])
            first = original.namelist()[0]
            self.assertEqual(package.read(first),original.read(first))
        self.assertEqual((await self.client.get("/api/document/"+self.job_id+"/0")).json()["markdown"], "First success")

    async def test_free_only_validation_and_pauses(self):
        for change in [{"openrouterModel":"vendor/paid"}, {"openrouterModel":"auto:free"},
                       {"disabledKeys":["test-secret"]}, {"documents":[]}, {"ollamaUrl":"https://example.org"},
                       {"geminiKeys":["x"],"geminiModel":"paid"}, {"documents":[{"name":"X"}]*46}]:
            response = await self.client.post("/api/generate",json={**self.data, **change})
            self.assertIn(response.status_code, (400,422))
            self.assertNotIn("test-secret",response.text)
        models = providers.free_text_models({"data":[{"id":"a/paid"},{"id":"a/ok:free"},
            {"id":"a/image:free","architecture":{"output_modalities":["image"]}}]})
        self.assertEqual(models, ["openrouter/free","a/ok:free"])

    async def test_rate_limit_then_success_and_long_quota_wait(self):
        with patch("providers.request_text",side_effect=[providers.ProviderError("Wait",429,0.01),
                                                         "Context","Document"]) as generate:
            self.assertEqual((await self.run_package())["status"], "done")
            self.assertEqual(generate.await_count,3)
        with patch("providers.request_text",side_effect=providers.ProviderError("Wait",429,3600)) as generate:
            result = await self.run_package()
            self.assertEqual(generate.await_count,1)
            self.assertIn("60 min",result["error"])

    async def test_bad_output_and_embedded_errors(self):
        for response in [chat("  "),chat(None),chat("<think>thoughts</think>"),chat("Short","length"),
                         httpx.Response(200,json={"choices":[]}),httpx.Response(200,json={"error":{"code":429}}),
                         httpx.Response(200,content=b"bad")]:
            with self.assertRaises(providers.ProviderError):
                providers.parse_response(response,"openrouter")
        self.assertEqual(providers.parse_response(httpx.Response(200,json={"candidates":[{"content":{"parts":[
            {"thought":True,"text":"reasoning"},{"text":"One"},{"text":"Two"}]}}]}),"gemini"),"One\nTwo")
        self.assertEqual(providers.parse_response(httpx.Response(200,json={"message":{"content":"Local"}}),"ollama"),"Local")

    async def test_concurrent_keys_are_reserved_and_progress_is_out_of_order(self):
        self.data.update(openrouterKeys=["one","one","two"], documents=[{"name":"Slow"},{"name":"Fast"}])
        busy, overlap = set(), []
        release = asyncio.Event()
        async def respond(client,entry,prompt,system,temp):
            if entry.key in busy:
                overlap.append(entry.key)
            busy.add(entry.key)
            if '"Slow"' in prompt:
                await release.wait()
            busy.remove(entry.key)
            return "Word content"

        with patch("providers.request_text",respond):
            task = asyncio.create_task(self.run_package())
            for _ in range(100):
                await asyncio.sleep(.01)
                if app.jobs:
                    job_id = next(iter(app.jobs))
                    status = (await self.client.get("/api/status/"+job_id)).json()
                    if status["current"]:
                        break
            self.assertEqual(status["current"],1)
            self.assertEqual(status["results"][0]["docName"],"Fast")
            self.assertEqual((await self.client.get("/api/download/"+job_id)).status_code,200)
            release.set()
            final = await task
        self.assertEqual(overlap,[])
        self.assertEqual([r["docName"] for r in final["results"]],["Slow","Fast"])

    async def test_cloud_timeout_and_fallback_to_local(self):
        self.data.update(ollamaUrl="http://localhost:11434/", providerOrder=["openrouter","ollama"])
        calls = []

        async def respond(client, url, **options):
            calls.append(url)
            if "openrouter" in url:
                raise httpx.ReadTimeout("sensitive detail test-secret")
            self.assertNotIn("Authorization", options["headers"])
            return httpx.Response(200,json={"message":{"content":"Offline text"}})

        with patch.object(httpx.AsyncClient, "post", self.mock_outbound(respond)):
            status = await self.run_package()
        self.assertEqual(status["status"],"done")
        self.assertEqual(status["results"][0]["usedProvider"],"ollama")
        self.assertEqual(calls[0],providers.CHAT_URL["openrouter"])
        self.assertEqual(calls[1:],[ "http://localhost:11434/api/chat" ]*2)

    async def test_quota_header_and_error_body(self):
        response = httpx.Response(429,headers={"Retry-After":"3600"},json={"error":"test-secret"})

        async def respond(*args, **kwargs):
            return response
        with patch.object(httpx.AsyncClient, "post", self.mock_outbound(respond)):
            status = await self.run_package()
        self.assertEqual(status["status"], "error")
        self.assertIn("60 min", status["error"])

    async def test_history_recovery_after_interruption_and_delete(self):
        self.data.update(saveHistory=True, documents=[{"name":"Saved"},{"name":"Interrupted"}])
        with patch("providers.request_text", return_value="Example text"):
            await self.run_package()
        original = app.jobs[self.job_id]
        first = original["results"][0]["docx"]
        original["results"][1] = None
        original["status"] = "generating"
        # Simulate a new in-flight run where only the first file reached disk.
        interrupted = str(uuid.uuid4())
        workspace.checkpoint(interrupted, original, [0])
        app.jobs.clear()
        recovered = (await self.client.get("/api/status/"+interrupted)).json()
        self.assertEqual(recovered["status"], "stopped")
        self.assertEqual(recovered["successful"],1)
        self.assertEqual((await self.client.get("/api/word/"+interrupted+"/0")).content, first)
        self.assertNotIn(b"test-secret",(workspace.ROOT/"reports.db").read_bytes())
        with patch("providers.request_text",return_value="Recovered text") as generated:
            status = await self.run_package({"retryOf":interrupted, "openrouterKeys":["replacement"]})
            self.assertEqual(generated.await_count,1)
        self.assertEqual(status["status"],"done")
        self.assertEqual((await self.client.delete("/api/reports/"+interrupted)).status_code,200)
        self.assertEqual((await self.client.get("/api/status/"+interrupted)).status_code,404)

    async def test_storage_failure_keeps_download(self):
        self.data["saveHistory"]=True
        with patch("workspace.database",side_effect=PermissionError), patch("providers.request_text",return_value="Report text"):
            status = await self.run_package()
            self.assertIn("disk",status["storageWarning"])
            self.assertEqual((await self.archive()).status_code,200)

    async def test_key_masking_pause_and_removal(self):
        data={"provider":"openrouter","action":"add","keys":["private-test-key"]}
        saved=await self.client.post("/api/keys",json=data)
        self.assertNotIn("private-test-key",saved.text)
        self.assertNotIn("private-test-key",(await self.client.get("/api/keys")).text)
        action={"provider":"openrouter","id":saved.json()["openrouter"][0]["id"]}
        await self.client.post("/api/keys",json={**action,"action":"pause"})
        req={"savedProviders":["openrouter"],"documents":[{"name":"Plan"}]}
        self.assertEqual((await self.client.post("/api/generate",json=req)).status_code,400)
        await self.client.post("/api/keys",json={**action,"action":"resume"})
        with patch("providers.request_text",return_value="Report draft"):
            self.assertEqual((await self.run_package(req))["successful"],1)
        removed=await self.client.post("/api/keys",json={**action,"action":"remove"})
        self.assertEqual(removed.json()["openrouter"],[])

    async def test_duplicate_submit_short_answer_and_no_false_index(self):
        self.data.update(requestId=str(uuid.uuid4()), documents=[
            {"name":"Brief Overview","id":"overview"}, {"name":"Contents","id":"tableofcontent"}])
        with patch("providers.request_text",return_value="This is a tiny draft.") as generate:
            await self.run_package()
            status=await self.run_package()
            self.assertEqual(generate.await_count,2)
        self.assertEqual(status["status"],"error")
        self.assertTrue(status["results"][0]["hasDraft"])
        self.assertEqual((await self.archive()).status_code,409)
        self.assertFalse((workspace.ROOT/"reports.db").exists())

    async def test_corrupt_keys_are_preserved(self):
        workspace.KEYS_FILE.write_text("{bad",encoding="utf-8")
        response=await self.client.post("/api/keys",json={"action":"add","provider":"groq","keys":["replacement"]})
        self.assertEqual(response.status_code,503)
        self.assertEqual(workspace.KEYS_FILE.read_text(encoding="utf-8"),"{bad")

    async def test_all_template_guides_are_editable(self):
        response = await self.client.get("/api/prompts")
        self.assertEqual(response.status_code, 200)
        defaults = response.json()["defaults"]
        ids = re.findall(r"\{id:'([^']+)'", (app._BASE / "assets/js/app.js").read_text(encoding="utf8"))
        self.assertEqual(set(ids), {k[6:] for k in defaults if k.startswith("guide.")})
        self.assertEqual(len([k for k in defaults if k.startswith("category.")]), 6)
        self.assertEqual(len(defaults), 54)

    async def test_prompt_preview_matches_provider_and_isolates_notes(self):
        self.data.update(
            metadata={"name": "North campus", "context": "12 July records {{notes}}", "instructions": "Use metric units"},
            documents=[{"id": "overview", "cat": "overview", "name": "Brief", "notes": "Private to this document"},
                       {"id": "risk", "cat": "planning", "name": "Risks"}],
            prompts={"outlineSystem": "Return JSON only", "outline": "Plan around {{project}}",
                     "documentSystem": "Write Markdown", "document": "Write {{document}} for this client",
                     "category.overview": "Executive summary only", "guide.overview": "Include costs"})
        with patch("providers.request_text", side_effect=['{"approach":"Inspect"}', "Valid report text. "*20,
                                                           "Valid register text. "*20]) as request:
            preview = (await self.client.post("/api/prompts/preview?document=0", json=self.data)).json()
            outline = (await self.client.post("/api/prompts/preview", json=self.data)).json()
            self.assertNotIn("test-secret",str(preview))
            self.assertEqual(request.await_count,0)
            self.assertEqual((await self.run_package())["status"], "done")
            plan, brief, risk = [call.args for call in request.await_args_list]
        self.assertEqual(plan[2:4], (outline["prompt"], "Return JSON only"))
        self.assertEqual(brief[2],preview["prompt"].replace("[Shared outline generated at runtime]",'{"approach": "Inspect"}'))
        self.assertEqual(brief[3], "Write Markdown")
        for call in [plan,brief,risk]:
            self.assertIn("12 July records {{notes}}",call[2])
            self.assertIn("Use metric units",call[2])
        for instruction in ["Private to this document","Executive summary only","Include costs"]:
            self.assertIn(instruction,brief[2])
            self.assertNotIn(instruction,risk[2])
            self.assertNotIn(instruction,plan[2])

    async def test_prompt_snapshot_recovery_and_retry(self):
        self.data.update(saveHistory=True,metadata={"context":"Use site log"},
                         documents=[{"id":"overview","name":"Brief","notes":"Use measured values"}],
                         prompts={"guide.overview":"Capture risks","documentSystem":"Saved voice"})
        with patch("providers.request_text",side_effect=['{"projectTitle":"Site"}',providers.ProviderError("Denied",403)]):
            self.assertEqual((await self.run_package())["status"],"error")
        app.jobs.clear()
        original=self.job_id
        draft=await self.client.get("/api/reports/"+original+"/draft")
        self.assertNotIn("test-secret",draft.text)
        self.assertEqual(draft.json()["prompts"], self.data["prompts"])
        self.assertEqual(draft.json()["documents"][0]["notes"],"Use measured values")
        self.assertEqual(draft.json()["metadata"]["context"],"Use site log")
        with patch("providers.request_text",return_value="Recovered document. "*20) as request:
            result=await self.run_package({"retryOf":original,"groqKeys":["replacement"],
                                           "prompts":{"documentSystem":"Changed after failure"}})
        self.assertEqual(result["status"],"done")
        self.assertEqual(request.await_count,1)
        self.assertEqual(request.await_args.args[3],"Saved voice")
        for phrase in ("Use site log","Use measured values","Capture risks"):
            self.assertIn(phrase,request.await_args.args[2])

    async def test_bad_templates_rejected_before_using_quota(self):
        invalid=[{"prompts":{"outline":"  "}},{"prompts":{"document":"{{unknown}}"}},
                 {"prompts":{"document":"{{project}} {{project}}"}},{"prompts":{"guide.fake":"No"}},
                 {"prompts":{"documentSystem":"x"*8001}},{"metadata":{"context":"y"*8001}},
                 {"metadata":{"instructions":"x"*3001}},{"documents":[{"name":"Brief","notes":"y"*3001}]}]
        with patch("providers.request_text") as request:
            for case in invalid:
                for endpoint in ["/api/prompts/preview", "/api/generate"]:
                    response=await self.client.post(endpoint,json={**self.data,**case})
                    self.assertEqual(response.status_code,400)
                    self.assertNotIn("test-secret",response.text)
            request.assert_not_awaited()
            self.assertFalse(app.jobs)

    async def test_index_preview_local_until_customized(self):
        self.data["documents"]=[{"name":"Brief","cat":"overview","id":"overview"},
                               {"name":"Contents","cat":"overview","id":"tableofcontent"}]
        path="/api/prompts/preview?document=1"
        local=(await self.client.post(path,json=self.data)).json()
        self.assertIn("Local index",local["system"])
        self.data["documents"][1]["notes"]="Add a reading order."
        custom=(await self.client.post(path,json=self.data)).json()
        self.assertIn("Add a reading order.",custom["prompt"])
        self.assertIn("overview/Brief.docx",custom["prompt"])
        with patch("providers.request_text",side_effect=['{"plan":"Test"}',"Word document. "*30,
                                                         "Custom contents. "*30]) as request:
            status=await self.run_package()
        self.assertEqual(status["status"],"done")
        self.assertEqual(request.await_count,3)
        self.assertIn("Add a reading order.",request.await_args.args[2])


    async def test_stop_while_waiting(self):
        started = asyncio.Event()
        async def stall(*args):
            started.set()
            await asyncio.sleep(60)
        with patch("providers.request_text",stall):
            task = asyncio.create_task(self.run_package())
            await asyncio.wait_for(started.wait(), 2)
            await self.client.post("/api/stop/"+next(iter(app.jobs)))
            status = await asyncio.wait_for(task, 2)
            self.assertEqual(status["status"], "stopped")
            self.assertEqual(status["current"],1)


if __name__ == "__main__":
    unittest.main()
