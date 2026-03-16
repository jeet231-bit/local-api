---
name: teslamate-grafana
description: Query TeslaMate vehicle data via Grafana API. Use when user wants Tesla vehicle status, battery info, drives, charges, or statistics. Requires Grafana running with TeslaMate PostgreSQL datasource (default port 3000).
---

# TeslaMate Grafana API Skill

Query TeslaMate data through Grafana's `/api/ds/query` endpoint using the PostgreSQL datasource.

## Configuration

Grafana address is stored in `~/.openclaw/workspace/memory/teslamate-grafana-config.json`:

```json
{
  "grafana_url": "http://192.168.31.218:3000",
  "datasource_id": 1
}
```

To update address:
```bash
echo '{"grafana_url": "http://YOUR-GRAFANA:3000", "datasource_id": 1}' > ~/.openclaw/workspace/memory/teslamate-grafana-config.json
```

## Usage

### Python Script

Run `scripts/query_teslamate.py` with SQL query or built-in commands:

```bash
# Quick status
python3 scripts/query_teslamate.py --status
# Output: Battery: 10% | Range: 39.78 km | State: offline | Today: 14.55 km

# Recent drives (with address lookup)
python3 scripts/query_teslamate.py --drives 5
# Output: Table with time, start/end addresses, distance, duration

# Route planning (calculate distance, time, and energy estimate)
python3 scripts/query_teslamate.py --route "广州珠江新城"
# Output: Distance, duration, energy needed, arrival range, warning if low battery

# Raw SQL query
python3 scripts/query_teslamate.py "SELECT battery_level, date FROM positions ORDER BY date DESC LIMIT 1"
```

### Available Queries

| Query | Description |
|-------|-------------|
| `SELECT battery_level, ideal_battery_range_km, date FROM positions ORDER BY date DESC LIMIT 1` | Current battery & range |
| `SELECT state FROM states ORDER BY start_date DESC LIMIT 1` | Vehicle status (online/offline/driving/charging/asleep) |
| `SELECT SUM(distance), SUM(duration_min) FROM drives WHERE start_date >= CURRENT_DATE` | Today's drives |
| `SELECT id, start_date, end_date, distance, duration_min FROM drives ORDER BY id DESC LIMIT 5` | Recent drives |
| `SELECT start_date, end_date, start_battery_level, end_battery_level FROM charging_processes ORDER BY start_date DESC LIMIT 1` | Last charge |
| `SELECT * FROM cars` | Vehicle info |
| `SELECT * FROM settings` | TeslaMate settings |

### Common Metrics

- **Battery**: `battery_level` (0-100%), `ideal_battery_range_km`
- **Drive**: `distance` (km), `duration_min` (minutes), `speed_max`, `power_max`
- **Charge**: `charge_energy_added` (kWh), `charger_power` (kW), `charger_voltage` (V)
- **States**: `state` = 'online'|'offline'|'driving'|'charging'|'asleep'|'updating'

## API Details

- Endpoint: `{grafana_url}/api/ds/query`
- Method: POST
- Content-Type: application/json
- Datasource: PostgreSQL (TeslaMate)

Request body:
```json
{
  "queries": [{
    "refId": "A",
    "datasourceId": 1,
    "rawSql": "YOUR SQL QUERY",
    "format": "table"
  }]
}
```

Response contains results in `results.A.data.values`.
