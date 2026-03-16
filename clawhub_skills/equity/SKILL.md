---
name: equity
version: 1.0.0
author: BytesAgain
license: MIT-0
tags: [equity, tool, utility]
---

# Equity

Equity calculator — cap table, dilution modeling, vesting schedules, and option pricing.

## Commands

| Command | Description |
|---------|-------------|
| `equity help` | Show usage info |
| `equity run` | Run main task |
| `equity status` | Check state |
| `equity list` | List items |
| `equity add <item>` | Add item |
| `equity export <fmt>` | Export data |

## Usage

```bash
equity help
equity run
equity status
```

## Examples

```bash
equity help
equity run
equity export json
```

## Output

Results go to stdout. Save with `equity run > output.txt`.

## Configuration

Set `EQUITY_DIR` to change data directory. Default: `~/.local/share/equity/`

---
*Powered by BytesAgain | bytesagain.com*
*Feedback & Feature Requests: https://bytesagain.com/feedback*
