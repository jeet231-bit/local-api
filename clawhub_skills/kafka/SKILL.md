---
name: kafka
version: 1.0.0
author: BytesAgain
license: MIT-0
tags: [kafka, tool, utility]
---

# Kafka

Kafka toolkit — produce, consume, manage topics, monitor lag, and export data.

## Commands

| Command | Description |
|---------|-------------|
| `kafka help` | Show usage info |
| `kafka run` | Run main task |
| `kafka status` | Check current state |
| `kafka list` | List items |
| `kafka add <item>` | Add new item |
| `kafka export <fmt>` | Export data |

## Usage

```bash
kafka help
kafka run
kafka status
```

## Examples

```bash
# Get started
kafka help

# Run default task
kafka run

# Export as JSON
kafka export json
```

## Output

Results go to stdout. Save with `kafka run > output.txt`.

## Configuration

Set `KAFKA_DIR` to change data directory. Default: `~/.local/share/kafka/`

---
*Powered by BytesAgain | bytesagain.com*
*Feedback & Feature Requests: https://bytesagain.com/feedback*
