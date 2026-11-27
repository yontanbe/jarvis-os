"""Speech in and out. Cloud voice (ElevenLabs) because local models do not speak Hebrew well."""
import json
import shutil
import subprocess
import tempfile
import urllib.request
import uuid

API = "https://api.elevenlabs.io/v1"


def tts_request(text, env):
    """Build the text to speech request. Returns urllib Request."""
    voice = env["ELEVENLABS_VOICE_ID"]
    body = {"text": text, "model_id": env.get("TTS_MODEL", "eleven_v3")}
    return urllib.request.Request(
        f"{API}/text-to-speech/{voice}?output_format=mp3_44100_128",
        data=json.dumps(body).encode("utf-8"),
        headers={"xi-api-key": env["ELEVENLABS_API_KEY"], "Content-Type": "application/json"},
        method="POST",
    )


def speak(text, env, opener=urllib.request.urlopen, play=True):
    """Turn text into speech and play it. Returns the mp3 bytes."""
    with opener(tts_request(text, env), timeout=60) as r:
        audio = r.read()
    if play:
        play_audio(audio)
    return audio


def play_audio(audio):
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        f.write(audio)
        path = f.name
    for cmd in (["afplay", path], ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", path], ["mpg123", "-q", path]):
        if shutil.which(cmd[0]):
            subprocess.run(cmd, check=False)
            return
    print("Saved audio to", path, "(no player found: install ffmpeg)")


def stt_request(wav_bytes, env):
    """Build the speech to text request (multipart, standard library only)."""
    boundary = uuid.uuid4().hex
    fields = {"model_id": env.get("STT_MODEL", "scribe_v1")}
    if env.get("STT_LANGUAGE"):
        fields["language_code"] = env["STT_LANGUAGE"]
    parts = []
    for k, v in fields.items():
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="speech.wav"\r\n'
        f"Content-Type: audio/wav\r\n\r\n".encode() + wav_bytes + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode())
    return urllib.request.Request(
        f"{API}/speech-to-text",
        data=b"".join(parts),
        headers={"xi-api-key": env["ELEVENLABS_API_KEY"], "Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )


def transcribe(wav_bytes, env, opener=urllib.request.urlopen):
    with opener(stt_request(wav_bytes, env), timeout=120) as r:
        return json.loads(r.read().decode("utf-8")).get("text", "").strip()


def record_until_enter(samplerate=16000):
    """Record the microphone until Enter is pressed. Needs: pip install sounddevice numpy."""
    import io
    import wave

    import numpy as np
    import sounddevice as sd

    chunks = []
    with sd.InputStream(samplerate=samplerate, channels=1, dtype="int16", callback=lambda d, *_: chunks.append(d.copy())):
        input("  recording... press Enter to stop ")
    pcm = np.concatenate(chunks) if chunks else np.zeros((0, 1), dtype="int16")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(samplerate)
        w.writeframes(pcm.tobytes())
    return buf.getvalue()
