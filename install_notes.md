# AI Operator Pi — Setup Notes

## OS

Ubuntu Server 24.04 on Raspberry Pi 5.

## System Packages

```bash
sudo apt update
sudo apt install -y python3-venv sox openssh-client
```

## Piper TTS

Download the Piper binary for `aarch64`:

```bash
wget https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_arm64.tar.gz
tar xzf piper_arm64.tar.gz
sudo mv piper /usr/local/bin/
```

Download a voice model (the script defaults to `en_GB-cori-high`):

```bash
mkdir -p ~/piper-voices/en/en_GB/cori/high
cd ~/piper-voices/en/en_GB/cori/high
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_GB/cori/high/en_GB-cori-high.onnx
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_GB/cori/high/en_GB-cori-high.onnx.json
```

## espeak-ng Data

Piper requires espeak-ng phoneme data:

```bash
sudo apt install -y espeak-ng-data
```

The default path on aarch64 is `/usr/lib/aarch64-linux-gnu/espeak-ng-data`.

## Python Environment

```bash
cd ~/Project-Astro/ai-operator
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## SSH Keys

The operator script uses `scp` and `ssh` to push audio to the PBX.
Set up passwordless authentication:

```bash
ssh-keygen -t ed25519
ssh-copy-id mike@192.168.10.20
```

Test with:

```bash
ssh mike@192.168.10.20 "echo OK"
```

## Running

```bash
source venv/bin/activate
python ai_operator.py
```

The script will connect to the Asterisk ARI WebSocket and wait for calls.
It automatically reconnects if the connection drops.
