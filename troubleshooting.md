# Project Astro — Troubleshooting

---

## Call Never Reaches Asterisk

**Symptom:** Phone rings out or gets fast busy when dialing 1000.

**Check VG310 registration:**
```bash
sudo asterisk -rx "sip show peers"
```
The `vg310` peer should show as `OK` or `Unmonitored`. If missing, verify the VG310 IP and that SIP traffic on UDP 5060 is reaching the PBX.

**Check firewall:**
```bash
sudo ufw status
# If active, allow SIP and ARI:
sudo ufw allow 5060/udp
sudo ufw allow 8088/tcp
```

---

## AI Operator Doesn't Connect

**Symptom:** `ai_operator.py` prints a WebSocket error or connection refused.

**Verify ARI is running:**
```bash
curl -v http://192.168.10.20:8088/ari/asterisk/info -u ai:operator123
```

**Check HTTP is bound:**
```bash
sudo asterisk -rx "http show status"
```

If HTTP shows as disabled, verify `http.conf` is in `/etc/asterisk/` and restart Asterisk.

---

## No Audio Playback

**Symptom:** Call is answered but the caller hears silence.

**Check the audio file exists on the PBX:**
```bash
ls -la /usr/share/asterisk/sounds/en/operator.slin
```

**Check ownership:**
```bash
# Must be owned by asterisk user
ls -la /usr/share/asterisk/sounds/en/operator.slin
# Should show: asterisk asterisk
```

**Test playback manually from Asterisk CLI:**
```
channel originate Local/1000@from-vg application Playback operator
```

**Check SoX conversion:**
```bash
# On the AI Pi, verify the slin file was created
file /tmp/operator.slin
# Should show: data (raw audio)
```

---

## Piper TTS Fails

**Symptom:** `speak()` function throws an error.

**Test Piper directly:**
```bash
echo "Test" | piper \
  -m /home/mike/piper-voices/en/en_GB/cori/high/en_GB-cori-high.onnx \
  --espeak_data /usr/lib/aarch64-linux-gnu/espeak-ng-data \
  -f /tmp/test.wav
```

**Common issues:**
- Voice model `.onnx` and `.onnx.json` files must both be present
- `espeak-ng-data` package must be installed
- Path to espeak data varies by platform — check with: `find / -name "espeak-ng-data" -type d 2>/dev/null`

---

## SCP/SSH Fails

**Symptom:** Audio is generated but never reaches the PBX.

**Test SSH manually from the AI Pi:**
```bash
ssh mike@192.168.10.20 "echo OK"
```

If this prompts for a password, SSH keys are not set up. Run:
```bash
ssh-keygen -t ed25519
ssh-copy-id mike@192.168.10.20
```

**Check the staging directory exists on the PBX:**
```bash
ssh mike@192.168.10.20 "ls -d ~/operator_audio"
```

---

## Asterisk Logs

For detailed call tracing:

```bash
# Live SIP debug
sudo asterisk -rx "sip set debug on"

# Watch ARI events
sudo asterisk -rx "ari set debug all on"

# Full log
sudo tail -f /var/log/asterisk/full
```

---

## Quick Health Check

Run these commands to verify the full chain is healthy:

| Step | Command | Expected |
|------|---------|----------|
| SIP peers | `sudo asterisk -rx "sip show peers"` | vg310 listed |
| HTTP up | `curl -s http://localhost:8088/ari/asterisk/info -u ai:operator123` | JSON response |
| ARI app | `sudo asterisk -rx "stasis show apps"` | `aioperator` listed |
| Audio file | `ls /usr/share/asterisk/sounds/en/operator.slin` | File exists |
| SSH access | `ssh mike@192.168.10.20 "echo OK"` | Prints OK |
| Piper TTS | `echo "test" \| piper -m ... -f /tmp/t.wav` | WAV created |
