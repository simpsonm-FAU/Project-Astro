# Project Astro

**AI-Powered Telephone Operator on a Closed-Network PBX Lab**

Project Astro is a self-contained telephony lab that connects analog phones through a Cisco VG310 voice gateway into an Asterisk PBX, where incoming calls are answered by an AI operator running on a dedicated Raspberry Pi. The AI generates natural speech responses using Piper TTS and plays them back to callers through Asterisk's ARI (Asterisk REST Interface).

The entire system operates **offline** — no internet required after initial setup.

---

## How It Works

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│ Analog Phone │────▶│  Cisco VG310 │────▶│ Asterisk PBX │────▶│ AI Operator  │
│              │     │  (SIP GW)    │     │  (Pi 5)      │     │  (Pi 5)      │
└──────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
    off-hook        analog → SIP         dialplan → Stasis     Piper TTS → ARI
```

1. Caller picks up an analog phone and dials extension **1000**
2. The VG310 converts the analog signal to SIP
3. Asterisk receives the SIP call and routes it to the **Stasis** application
4. The AI operator script detects the incoming call via WebSocket
5. Piper TTS generates a spoken greeting (e.g. *"Good afternoon. How may I direct your call?"*)
6. The audio file is converted to 8kHz slin format and transferred to the PBX
7. Asterisk plays the greeting back to the caller

---

## Network Topology

| Device         | Role           | IP Address      |
|----------------|----------------|-----------------|
| Cisco VG310    | Analog gateway | `192.168.10.10` |
| Asterisk PBX   | Call control   | `192.168.10.20` |
| AI Operator Pi | AI engine      | `192.168.10.40` |

All devices sit on a single isolated subnet — no upstream internet required.

---

## Hardware

**Telephony**
- Cisco VG310 voice gateway
- Analog telephones
- Patch panel and Ethernet switch

**Compute**
- Raspberry Pi 5 — Asterisk PBX
- Raspberry Pi 5 — AI Operator

---

## Software Stack

| Component       | Version / Detail         |
|-----------------|--------------------------|
| PBX OS          | Ubuntu Server 24.04      |
| Asterisk        | 20.x (chan_sip + ARI)    |
| AI Operator OS  | Ubuntu Server 24.04      |
| TTS Engine      | Piper (offline neural)   |
| Audio Tooling   | SoX                      |
| Language        | Python 3                 |

---

## Repository Structure

```
Project-Astro/
├── README.md                         # You are here
├── asterisk/
│   ├── sip.conf                      # SIP peer definitions (VG310 + AI)
│   ├── extensions.conf               # Dialplan with Stasis routing
│   ├── ari.conf                      # ARI user credentials
│   ├── http.conf                     # HTTP listener for ARI
│   └── modules.conf                  # Module loading (chan_sip)
├── ai-operator/
│   ├── ai_operator.py                # Main AI operator script
│   ├── requirements.txt              # Python dependencies
│   └── install_notes.md              # AI Pi setup instructions
├── vg310/
│   └── vg310_running_config.txt      # VG310 running config (template)
├── topology/
│   └── network-diagram.txt           # ASCII network diagram
└── docs/
    ├── install_steps.md              # Full installation walkthrough
    └── troubleshooting.md            # Common issues and fixes
```

---

## Quick Start

### 1. Set Up the Asterisk PBX Pi

```bash
sudo apt update && sudo apt install -y asterisk sox
```

Copy the config files from `asterisk/` into `/etc/asterisk/`:

```bash
sudo cp asterisk/*.conf /etc/asterisk/
sudo systemctl restart asterisk
```

Create the audio staging directory:

```bash
mkdir -p ~/operator_audio
```

### 2. Set Up the AI Operator Pi

```bash
sudo apt update && sudo apt install -y python3-venv sox
```

Create a virtual environment and install dependencies:

```bash
cd ai-operator
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Install Piper TTS following the instructions in `ai-operator/install_notes.md`.

### 3. Configure SSH Keys

The AI operator uses `scp` and `ssh` to transfer audio to the PBX. Set up passwordless SSH:

```bash
# On the AI Operator Pi
ssh-keygen -t ed25519
ssh-copy-id mike@192.168.10.20
```

### 4. Run the Operator

```bash
cd ai-operator
source venv/bin/activate
python ai_operator.py
```

Pick up an analog phone, dial **1000**, and hear the AI greeting.

---

## Testing

Verify audio playback directly from the Asterisk CLI:

```
channel originate Local/1000@from-vg application Playback operator
```

---

## Current Status

| Feature                  | Status |
|--------------------------|--------|
| Analog call routing      | ✅      |
| AI operator answers      | ✅      |
| Dynamic TTS generation   | ✅      |
| Greeting playback        | ✅      |
| Caller speech capture    | 🔜      |
| Speech-to-text (STT)     | 🔜      |
| AI routing decisions     | 🔜      |
| Automatic call bridging  | 🔜      |

---

## Roadmap

- **Phase 2** — Record caller speech and transcribe with a local STT engine (Whisper)
- **Phase 3** — AI-driven call routing decisions based on caller intent
- **Phase 4** — Automatic call bridging to destination extensions
- **Phase 5** — Multi-turn conversational operator with context awareness

---

## License

This project is provided as-is for lab and educational use.

---

*Built by Mike — Florida Atlantic University Network Infrastructure Lab*
