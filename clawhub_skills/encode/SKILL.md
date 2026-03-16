---
name: encode
version: 1.0.0
author: BytesAgain
license: MIT-0
tags: [encode, tool, utility]
---

# Encode

Encoder toolkit — base64, URL encoding, HTML entities, and format conversion.

## Commands

| Command | Description |
|---------|-------------|
| `encode help` | Show usage info |
| `encode run` | Run main task |
| `encode status` | Check state |
| `encode list` | List items |
| `encode add <item>` | Add item |
| `encode export <fmt>` | Export data |

## Usage

```bash
encode help
encode run
encode status
```

## Examples

```bash
encode help
encode run
encode export json
```

## Output

Results go to stdout. Save with `encode run > output.txt`.

## Configuration

Set `ENCODE_DIR` to change data directory. Default: `~/.local/share/encode/`

---
*Powered by BytesAgain | bytesagain.com*
*Feedback & Feature Requests: https://bytesagain.com/feedback*
