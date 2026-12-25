# RIG — Report Intelligence Generator

Create a package of up to 44 consulting documents as Word files. The dashboard runs locally. Only enabled providers receive your project information.

## Windows

**Portable x64 ZIP** — Extract the entire archive to a local folder. Double-click `RIG.bat` inside the extracted folder. The bundled runtime checks Word support and opens the dashboard on the first available port starting at 8000. Keep the console open until you have downloaded the ZIP. If RIG closes during a run, use **Report history** to reopen saved work and retry the remaining documents.

**Source** — Install Python 3.11 or later, then double-click `RIG.bat`. The first run needs internet access to install dependencies. If updating a machine with an older RIG, close the old process and extract the new version into a fresh folder.

**Installer** — Run the [Windows installer workflow](../../actions/workflows/windows-installer.yml) or use `build_windows.bat` on Windows with Python and Inno Setup. The workflow tests generation and verifies that the packaged executable can create and read a Word file.

## Run from source

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py --open-browser
```

The server prints its actual URL. Use the default loopback binding on a trusted computer. Keys are stored in plaintext in your local user profile at `~/.rig_keys.json`. The dashboard receives masked labels and key IDs. Keys from earlier releases are migrated from the current browser profile when possible. Keep your profile private and run only one instance on the computer.

**Local history** is enabled by default in the dashboard. RIG saves the project, outline, drafts and Word files in `~/.rig/reports.db`. This database is unencrypted. History entries expire after seven days and are cleaned when history is loaded. Delete an entry from **Report history** to remove it sooner. Each retry has its own entry. Turn off history before generating if these files should remain in memory only. The form draft stays in browser session storage for reloads. Use **Reset form** to clear it.

## Generate a package

1. For free cloud generation, open **AI providers** and select **OpenRouter**, add an [OpenRouter key](https://openrouter.ai/keys), and keep `openrouter/free` selected. This uses the [free models router](https://openrouter.ai/docs/guides/routing/routers/free-router). The model menu also lists available free text variants. The backend rejects paid OpenRouter model IDs.
2. Review the checked providers. Only check providers that may receive the project. Adding a key checks its provider. Use [Groq](https://console.groq.com/docs/rate-limits) and [Gemini](https://ai.google.dev/gemini-api/docs/pricing) only with free-tier accounts if you need zero charges. RIG cannot verify their billing settings.
3. Enter the project name, audience, scope, constraints and language. Select the documents. **Concise** targets 500–800 words for speed. **Detailed** keeps the original 2,000+ word target. The model controls actual length.
4. Check progress and download finished files at any time. **Stop generation** keeps completed documents. **Edit providers** lets you adjust keys or models. **Retry unfinished** keeps the same project, blueprint, and successful files, and requests only the unfinished ones.
5. Download the final ZIP and review the content before sharing. Reloading the same tab reconnects while the server is running. Without local history, closing the server clears the report.

A full package with the default index uses 44 model calls before retries. One creates the outline, 43 create the main documents, and RIG builds the index directly from the actual filenames once all other files are ready. [OpenRouter's free limits](https://openrouter.ai/docs/api/reference/limits) can be as low as 50 requests per day. Additional keys do not increase the account quota. RIG spaces OpenRouter requests, uses up to eight workers across available keys, and respects short retry delays. Long waits and repeated failures are reported so you can try later. Speed and availability depend on the provider.

## Appearance and prompt editing

Use the sun or moon in the top-right corner to switch themes. The first visit follows the system theme. The browser remembers your choice for this local address. Word documents use the same print layout in either theme.

- **Additional context & instructions** on Project details accepts 8,000 characters of supporting notes and 3,000 characters of writing preferences in addition to the project description. The outline and all AI documents receive these fields.
- **Prompt editor** lets you edit both system messages and the two main templates, six category guides, and all 44 document guides. Keep the JSON output requirement in the outline and use Markdown for documents. Use the field buttons to place project data, guidance and notes. Omitted fields are appended automatically.
- **Edit prompt** beside a document lets you set that document's instructions. Put client-specific directions in **Extra instructions for this report only**. This field has a 3,000-character limit and is excluded from reusable defaults.
- **Preview prompt** shows the assembled request locally without sending it to a model. A marker stands in for the shared outline until generation runs. The preview of the default multi-file table of contents shows the local index. Customizing that document adds one AI request and supplies the selected file paths.
- **Apply prompts** updates the draft. To reuse templates, select **Also save templates as browser defaults**. Keep client-specific information out of reusable templates. Restore an individual template or all built-in defaults, then apply. To reset saved browser defaults too, check the reuse box before applying.
- **Edit as new** opens a saved report as a new draft with its project details, selected documents and prompt changes. The original files stay available. **Retry unfinished** retains the original settings and completed files.

When history is enabled, report-specific prompt changes and notes are included in local history. Browser defaults and the theme are stored for the current browser profile and address. Only add information that the selected providers may receive.

## Quality checks

The dashboard flags unusually short output and potential placeholders. For the built-in templates, drafts under 30 words are excluded from the ZIP and remain available for inspection. Truncated and empty model responses do not count as completed files. Review all drafts for factual accuracy, invented assumptions and client-specific requirements before delivery. Trackers and slide outlines are Word documents.

## Local generation with Ollama

Install [Ollama](https://ollama.com) and download a model, for example with `ollama pull llama3`. Open the Ollama tab, check that your local model appears and check only **Ollama** in the provider list. Local generation requires no API key. A small model may be faster on a laptop. The OpenRouter tab checks the public model catalog without sending project details.

With Docker, run `docker compose up -d rig` for the dashboard. The optional Ollama service in the Compose file requests an NVIDIA GPU. If available, start it with `docker compose up -d ollama`, run `docker compose exec ollama ollama pull llama3`, and use `http://ollama:11434` as the Ollama URL.

## Troubleshooting

| Symptom | Action |
|---|---|
| Paused keys after upgrading | Older releases stored automatic and manual pauses together. Use **Resume** next to each key you want to enable. New provider errors affect only the current run. |
| HTTP 401 or 403 | Check the key, provider permissions and data settings. Switch providers or replace the key before retrying. |
| HTTP 404 | Check the available model list. A missing named free OpenRouter model falls back to the free router. For Ollama, download the model first. |
| HTTP 429 or 402 | Check the provider quota. Download any completed files. Retry when capacity returns or use another approved provider. |
| All documents failed | The result shows an error and the ZIP button is hidden. Select a document for details. |
| Slow output | Use concise mode, keep the laptop awake, or select fewer documents. Download ready files before restarting the server. |

## Development

`app.py` serves FastAPI, manages jobs and exports Word files. `providers.py` defines supported models, validates responses and handles retries. `prompts.py` contains editable report instructions, validation and preview rendering. `report.py` handles output checks and formatting. `workspace.py` implements history and key storage. The frontend is in `index.html` and `assets/`.

```bash
python -m unittest discover -s tests -v
python app.py --self-test
node --check assets/js/app.js
```

Build the portable x64 ZIP with Python 3.14 and the project requirements installed. Run `python build_portable.py` to fetch the checksum-verified embedded runtime and Windows wheels.

The generation tests mock model responses and create real DOCX and ZIP files.

## Document Types (44)

| Category | Count | Examples |
|----------|-------|---------|
| Overview | 6 | Brief Overview, Case Study, Dashboard |
| Planning | 7 | Charter, Scope of Work, Risk Register |
| Operations | 12 | SOP, Methodology, Compliance Check |
| Data & Field | 8 | Data Collection, Interview Guide |
| Business | 4 | Pricing, Quotation, Business Plan |
| Marketing | 7 | Pitch Deck, Email Content, Marketing Plan |

## API

```bash
# Start generation
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "groq",
    "groqKeys": ["gsk_..."],
    "metadata": {"name": "Water Audit", "desc": "Comprehensive audit"},
    "documents": [{"id": "overview", "name": "Brief Overview", "cat": "overview"}]
  }'
# Returns: {"jobId": "a1b2c3d4"}

# Check progress
curl http://localhost:8000/api/status/a1b2c3d4

# Download when done
curl -o output.zip http://localhost:8000/api/download/a1b2c3d4
```

Status values include `queued`, `generating_blueprint`, `generating`, `done`, `partial`, `error`, and `stopped`. The status endpoint includes processed and successful counts. Download is available once at least one Word file is ready. POST to `/api/stop/{id}` to stop. To retry a partial, failed or stopped package, POST to `/api/generate` with `retryOf` set to the prior job ID and supply the desired provider credentials again.

## License

MIT
