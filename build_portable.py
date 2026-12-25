"""Build and check the self-contained x64 Windows ZIP on Python 3.14."""
import hashlib
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
RUNTIME = "https://www.python.org/ftp/python/3.14.10/python-3.14.10-embed-amd64.zip"
RUNTIME_SHA256 = "90905e64a840557d8c1bc4f5b74db3d7ee85e3ffb217611cac1c7813acea4159"
FILES = ["RIG.bat", "app.py", "providers.py", "report.py", "prompts.py", "workspace.py", "index.html",
         "assets/js/app.js", "assets/css/index.css", "requirements.txt", "README.md"]
GUIDE = """RIG 1.3.0 for Windows x64

1. Close earlier versions. Extract the entire ZIP to a new local folder.
2. Double-click RIG.bat. The bundled runtime checks Word export and opens
   the dashboard. Leave its console open while working.
3. Choose AI providers. For free cloud generation use OpenRouter and
   openrouter/free. Add a key from https://openrouter.ai/keys or resume
   a saved key. Check only providers allowed to receive project details.
   Groq and Gemini may charge paid accounts. For local generation check
   only Ollama and choose a model you have downloaded.
4. Enter the project details and choose documents. Try a small package
   first. The default full package needs 44 requests before retries.
   Use Additional context & instructions for client-specific notes.
   Prompt editor lets you change the outline or individual documents
   and preview the request locally. Save only general templates as
   browser defaults. A custom table of contents adds one model call.
   The top-right sun or moon switches between light and dark modes.
5. Download Word files or a ZIP. Review all drafts before client use.
   If interrupted, open Report history and select Retry unfinished.
   To revise the instructions and create a fresh package, use Edit as new.
6. History is saved locally for seven days by default. You can turn it
   off before generation or delete entries in Report history. Without
   history, download files before closing RIG. Keys and saved reports
   are stored unencrypted in your local user profile. Use a private PC.
"""


def package(runtime, site):
    from app import VERSION
    prefix = f"RIG-{VERSION}/"
    target = ROOT / "dist" / f"RIG-{VERSION}-Windows-x64.zip"
    target.parent.mkdir(exist_ok=True)
    if hashlib.sha256(runtime.read_bytes()).hexdigest() != RUNTIME_SHA256:
        raise ValueError("The embedded Python runtime did not match the published SHA-256.")
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        for name in FILES:
            archive.write(ROOT / name, prefix + name)
        archive.writestr(prefix + "START HERE.txt", GUIDE.replace("\n", "\r\n"))
        with ZipFile(runtime) as python:
            for name in python.namelist():
                data = python.read(name) if name != "python314._pth" else b"python314.zip\r\n.\r\nsite\r\n..\r\n"
                archive.writestr(prefix + "runtime/" + name, data)
        for path in sorted(site.rglob("*")):
            rel = path.relative_to(site)
            if path.is_file() and rel.parts[0] not in ("bin", "Scripts") and "__pycache__" not in rel.parts:
                archive.write(path, prefix + "runtime/site/" + rel.as_posix())
    with ZipFile(target) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == len(set(n.casefold() for n in archive.namelist()))
        for name in ("python.exe", "python314.dll", "_sqlite3.pyd", "sqlite3.dll",
                     "site/lxml/etree.cp314-win_amd64.pyd", "site/docx/templates/default.docx",
                     "site/certifi/cacert.pem", "site/pydantic_core/_pydantic_core.cp314-win_amd64.pyd",
                     "site/fastapi/__init__.py", "site/uvicorn/__init__.py"):
            assert archive.getinfo(prefix + "runtime/" + name).file_size
        assert not any(n.endswith((".rig_keys.json", ".env", ".db", ".so")) for n in archive.namelist())
    print(target, hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == "__main__":
    if sys.version_info[:2] != (3, 14):
        raise SystemExit("Use Python 3.14 with the project requirements installed.")
    with TemporaryDirectory() as directory:
        runtime, site = Path(directory)/"python.zip", Path(directory)/"site"
        with urlopen(RUNTIME, timeout=90) as source:
            runtime.write_bytes(source.read())
        subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check",
                        "--no-compile", "--only-binary=:all:", "--platform", "win_amd64",
                        "--target", str(site), "-r", str(ROOT / "requirements.txt"), "colorama"], check=True)
        package(runtime, site)
