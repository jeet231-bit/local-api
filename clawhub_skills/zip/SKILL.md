---
name: zip
version: 1.0.0
author: BytesAgain
license: MIT-0
tags: [zip, tool, utility]
---

# Zip

Zip toolkit — compress, extract, list contents, encrypt, and batch operations.

## Commands

| Command | Description |
|---------|-------------|
| `zip help` | Show usage info |
| `zip run` | Run main task |
| `zip status` | Check state |
| `zip list` | List items |
| `zip add <item>` | Add item |
| `zip export <fmt>` | Export data |

## Usage

```bash
zip help
zip run
zip status
```

## Examples

```bash
zip help
zip run
zip export json
```

## Output

Results go to stdout. Save with `zip run > output.txt`.

## Configuration

Set `ZIP_DIR` to change data directory. Default: `~/.local/share/zip/`

---
*Powered by BytesAgain | bytesagain.com*
*Feedback & Feature Requests: https://bytesagain.com/feedback*
