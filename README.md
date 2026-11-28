# FortyGuard Temperature API – Evaluation

Tests I ran while evaluating FortyGuard's Temperature Dashboard, Temperature API and Temperature MCP (November 2026).

## Contents

| File | Description |
|---|---|
| `forty_guard_test.py` | Submits a heatmap request, polls the task status and saves the result as JSON |
| `fortyguard_result_100m.json` | Heatmap result, downtown Phoenix, 2025-07-15 14:00, 100 m tiles (165 tiles) |
| `fortyguard_result.json` | Same request at 60 m (422 tiles) |
| `phoenix_heatmap_100m.png` | 100 m result plotted |
| `phoenix_100m_vs_60m.png` | 100 m vs 60 m on the same colour scale |

## Running the script

```bash
pip install requests
export FORTYGUARD_API_KEY="your_api_key"
python3 forty_guard_test.py
```

The API key is read from an environment variable and is not stored in the code.

## Key findings

- Downtown Phoenix at 2 PM in July showed only a 0.13 °C range at 100 m. The 60 m result was nearly identical, and 20 m failed with no reason given.
- Failed tasks return `"error": false` and HTTP 200 together with `"status": "Failed"`.
- The MCP worked well in Claude Code, but `heatmap_read` returns only aggregate statistics, with no tile locations.
