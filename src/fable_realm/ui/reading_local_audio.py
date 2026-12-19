import base64
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import logging
import secrets
import subprocess
import sys
import threading
from urllib.parse import urlsplit
import wave


SCRIPT = r"""
[Console]::InputEncoding = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$ErrorActionPreference = 'Stop'
$request = [Console]::In.ReadToEnd() | ConvertFrom-Json
$speaker = New-Object -ComObject SAPI.SpVoice
$voices = @($speaker.GetVoices())
if ($request.action -eq 'voices') {
    $result = foreach ($voice in $voices) {
        @{ voiceURI = $voice.Id; name = $voice.GetDescription() }
    }
    ConvertTo-Json -InputObject @($result) -Compress
    exit
}
if ($request.voice) {
    foreach ($voice in $voices) {
        if ($voice.Id -eq $request.voice) {
            $speaker.Voice = $voice
            break
        }
    }
}
$stream = New-Object -ComObject SAPI.SpMemoryStream
$format = New-Object -ComObject SAPI.SpAudioFormat
$format.Type = 22
$stream.Format = $format
$speaker.AudioOutputStream = $stream
[void] $speaker.Speak([string] $request.text, 16)
[Convert]::ToBase64String([byte[]] $stream.GetData())
"""
_SYNTHESIS_SLOTS = threading.BoundedSemaphore(2)


def _windows_speech(request):
    command = base64.b64encode(SCRIPT.encode("utf-16-le")).decode("ascii")
    with _SYNTHESIS_SLOTS:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", command],
            input=json.dumps(request).encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
            timeout=25,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    return result.stdout.strip()


@lru_cache(maxsize=1)
def _voices():
    return json.loads(_windows_speech({"action": "voices"}))


@lru_cache(maxsize=64)
def _wav(voice, text):
    pcm = base64.b64decode(_windows_speech({"action": "speak", "voice": voice, "text": text}))
    if not pcm or len(pcm) % 2:
        raise ValueError("Invalid local speech data")
    output = io.BytesIO()
    with wave.open(output, "wb") as file:
        file.setparams((1, 2, 22050, 0, "NONE", "not compressed"))
        file.writeframes(pcm)
    return output.getvalue()


@lru_cache(maxsize=1)
def start_local_audio():
    """Expose the WAV generator only to the local Reader tab using a private URL."""
    if sys.platform != "win32":
        return ""
    token = secrets.token_urlsafe(24)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def _origin(self):
            origin = self.headers.get("Origin", "")
            parsed = urlsplit(origin)
            if parsed.scheme in {"http", "https"} and parsed.hostname in {"localhost", "127.0.0.1", "::1"}:
                return origin
            return ""

        def _respond(self, status, content_type="text/plain", body=b""):
            self.send_response(status)
            if self._origin():
                self.send_header("Access-Control-Allow-Origin", self._origin())
                self.send_header("Vary", "Origin")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if body:
                self.wfile.write(body)

        def do_POST(self):
            if not self._origin() or self.path != "/" + token:
                self._respond(403)
                return
            try:
                size = int(self.headers.get("Content-Length", 0))
                if not 0 < size <= 5000 or self.headers.get_content_type() != "text/plain":
                    self._respond(400)
                    return
                request = json.loads(self.rfile.read(size))
                if request.get("action") == "voices":
                    payload = json.dumps(_voices()).encode("utf-8")
                    self._respond(200, "application/json", payload)
                    return
                text = request.get("text", "")
                voice = request.get("voice", "")
                if not isinstance(text, str) or not 1 <= len(text) <= 500:
                    self._respond(400)
                    return
                if not isinstance(voice, str) or len(voice) > 400:
                    self._respond(400)
                    return
                self._respond(200, "audio/wav", _wav(voice, text))
            except (BrokenPipeError, ConnectionResetError):
                return
            except (OSError, ValueError, TypeError, AttributeError, subprocess.SubprocessError):
                logging.getLogger(__name__).warning("Local WAV request failed.")
                self._respond(503)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}/{token}"
