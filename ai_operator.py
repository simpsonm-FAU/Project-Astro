#!/usr/bin/env python3
"""
Project Astro — AI Operator
Answers incoming calls via Asterisk ARI and responds with Piper TTS.

Usage:
    python ai_operator.py

Environment:
    Requires Piper TTS, SoX, and SSH key access to the PBX.
    See install_notes.md for setup instructions.
"""

import json
import subprocess
import time
import requests
import websocket

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

PBX_IP = "192.168.10.20"
ARI_USER = "ai"
ARI_PASS = "operator123"
APP_NAME = "aioperator"

PBX_SSH = "mike@192.168.10.20"
PBX_UPLOAD = "/home/mike/operator_audio/operator.slin"
PBX_SOUND_FINAL = "/usr/share/asterisk/sounds/en/operator.slin"

VOICE = "/home/mike/piper-voices/en/en_GB/cori/high/en_GB-cori-high.onnx"
ESPEAK = "/usr/lib/aarch64-linux-gnu/espeak-ng-data"

# ---------------------------------------------------------------------------
# TTS and Audio
# ---------------------------------------------------------------------------

def speak(text):
    """Generate speech audio with Piper TTS, convert to 8kHz slin,
    and transfer to the PBX sounds directory."""

    # Generate WAV with Piper
    subprocess.run(
        [
            "piper",
            "-m", VOICE,
            "--espeak_data", ESPEAK,
            "-f", "/tmp/operator.wav",
        ],
        input=text.encode(),
        check=True,
    )

    # Convert to 8kHz mono signed-linear (Asterisk native format)
    subprocess.run(
        [
            "sox",
            "/tmp/operator.wav",
            "-r", "8000",
            "-c", "1",
            "-t", "sln",
            "/tmp/operator.slin",
        ],
        check=True,
    )

    # Transfer to PBX staging path
    subprocess.run(
        ["scp", "/tmp/operator.slin", f"{PBX_SSH}:{PBX_UPLOAD}"],
        check=True,
    )

    # Move into Asterisk sounds directory with correct ownership
    subprocess.run(
        [
            "ssh",
            PBX_SSH,
            f"sudo mv {PBX_UPLOAD} {PBX_SOUND_FINAL} && "
            f"sudo chown asterisk:asterisk {PBX_SOUND_FINAL}",
        ],
        check=True,
    )

# ---------------------------------------------------------------------------
# ARI Helpers
# ---------------------------------------------------------------------------

def answer_call(channel_id):
    """Answer an incoming channel via ARI."""
    url = f"http://{PBX_IP}:8088/ari/channels/{channel_id}/answer"
    requests.post(url, auth=(ARI_USER, ARI_PASS))


def play_audio(channel_id):
    """Play the operator greeting on a channel via ARI."""
    url = f"http://{PBX_IP}:8088/ari/channels/{channel_id}/play"
    requests.post(
        url,
        params={"media": "sound:operator"},
        auth=(ARI_USER, ARI_PASS),
    )

# ---------------------------------------------------------------------------
# WebSocket Event Handlers
# ---------------------------------------------------------------------------

def on_message(ws, message):
    """Handle ARI Stasis events."""
    data = json.loads(message)
    if data.get("type") == "StasisStart":
        channel_id = data["channel"]["id"]
        print(f"[ASTRO] Incoming call on channel {channel_id}")
        answer_call(channel_id)
        time.sleep(0.5)
        speak("Good afternoon. How may I direct your call?")
        play_audio(channel_id)


def on_open(ws):
    """Called when the WebSocket connection is established."""
    print("[ASTRO] Connected to Asterisk ARI — waiting for calls...")


def on_error(ws, error):
    """Called on WebSocket error."""
    print(f"[ASTRO] WebSocket error: {error}")


def on_close(ws, close_status_code, close_msg):
    """Called when the WebSocket connection closes."""
    print("[ASTRO] WebSocket connection closed — reconnecting in 5s...")
    time.sleep(5)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("  Project Astro — AI Telephone Operator")
    print("=" * 60)
    print(f"  PBX:  {PBX_IP}")
    print(f"  App:  {APP_NAME}")
    print(f"  User: {ARI_USER}")
    print("=" * 60)

    ws_url = (
        f"ws://{PBX_IP}:8088/ari/events"
        f"?app={APP_NAME}&api_key={ARI_USER}:{ARI_PASS}"
    )

    while True:
        ws = websocket.WebSocketApp(
            ws_url,
            on_open=on_open,
            on_message=on_message,
            on_error=on_error,
            on_close=on_close,
        )
        ws.run_forever()
        print("[ASTRO] Reconnecting...")
        time.sleep(5)


if __name__ == "__main__":
    main()
