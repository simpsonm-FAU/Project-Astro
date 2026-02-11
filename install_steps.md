# Project Astro — Installation Steps

Complete setup guide for both Raspberry Pi devices.

---

## Prerequisites

- 2× Raspberry Pi 5 with Ubuntu Server 24.04 flashed
- Cisco VG310 voice gateway with analog phones connected
- All devices on the same subnet (`192.168.10.0/24`)
- Static IPs assigned per the topology

---

## Part 1: Asterisk PBX Pi (192.168.10.20)

### 1.1 Install Asterisk

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y asterisk sox
```

### 1.2 Deploy Configuration Files

```bash
# Clone or copy the repo to the PBX Pi
cd ~/Project-Astro

sudo cp asterisk/sip.conf /etc/asterisk/sip.conf
sudo cp asterisk/extensions.conf /etc/asterisk/extensions.conf
sudo cp asterisk/ari.conf /etc/asterisk/ari.conf
sudo cp asterisk/http.conf /etc/asterisk/http.conf
sudo cp asterisk/modules.conf /etc/asterisk/modules.conf
```

### 1.3 Create Audio Staging Directory

```bash
mkdir -p ~/operator_audio
```

### 1.4 Start Asterisk

```bash
sudo systemctl enable asterisk
sudo systemctl restart asterisk
```

### 1.5 Verify

```bash
# Check SIP peers
sudo asterisk -rx "sip show peers"

# Check ARI is listening
curl -s http://localhost:8088/ari/asterisk/info -u ai:operator123 | head
```

---

## Part 2: AI Operator Pi (192.168.10.40)

### 2.1 Install System Packages

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-venv sox openssh-client espeak-ng-data
```

### 2.2 Install Piper TTS

```bash
wget https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_arm64.tar.gz
tar xzf piper_arm64.tar.gz
sudo mv piper /usr/local/bin/
```

### 2.3 Download Voice Model

```bash
mkdir -p ~/piper-voices/en/en_GB/cori/high
cd ~/piper-voices/en/en_GB/cori/high
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_GB/cori/high/en_GB-cori-high.onnx
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_GB/cori/high/en_GB-cori-high.onnx.json
```

### 2.4 Set Up SSH Keys

```bash
ssh-keygen -t ed25519
ssh-copy-id mike@192.168.10.20
```

Verify: `ssh mike@192.168.10.20 "echo OK"`

### 2.5 Set Up the Python Environment

```bash
cd ~/Project-Astro/ai-operator
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2.6 Test Piper

```bash
echo "Hello, this is a test." | piper \
  -m ~/piper-voices/en/en_GB/cori/high/en_GB-cori-high.onnx \
  --espeak_data /usr/lib/aarch64-linux-gnu/espeak-ng-data \
  -f /tmp/test.wav

# Check output
file /tmp/test.wav
```

### 2.7 Run the AI Operator

```bash
source venv/bin/activate
python ai_operator.py
```

---

## Part 3: Cisco VG310 (192.168.10.10)

Configure the VG310 to register with Asterisk as a SIP peer. A template config is provided in `vg310/vg310_running_config.txt`. Key points:

- Set the gateway IP to `192.168.10.10`
- Point dial-peers at `192.168.10.20` (Asterisk)
- Use G.711 μ-law codec
- Map analog ports to extensions (1001, 1002, etc.)

---

## Part 4: End-to-End Test

1. Start the AI operator script on the AI Pi
2. Pick up an analog phone connected to the VG310
3. Dial **1000**
4. You should hear: *"Good afternoon. How may I direct your call?"*

If the call does not complete, see `docs/troubleshooting.md`.
