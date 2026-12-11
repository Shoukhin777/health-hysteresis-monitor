# health-hysteresis-monitor

Created and owned by Shoukhin.

Offline health-state replay with consecutive success/failure thresholds and stale-sample handling.

## Usage (Python 3.10+)

```sh
python tool.py samples.json
python -m unittest -v
```

Example JSON input:

```json
{
  "failure_threshold": 3,
  "recovery_threshold": 2,
  "max_gap_seconds": 30,
  "samples": [
    {
      "at": 0,
      "ok": true
    },
    {
      "at": 5,
      "ok": true
    },
    {
      "at": 10,
      "ok": false
    },
    {
      "at": 15,
      "ok": false
    },
    {
      "at": 20,
      "ok": false
    },
    {
      "at": 25,
      "ok": true
    },
    {
      "at": 30,
      "ok": true
    }
  ]
}
```

Replays strictly increasing finite nonnegative sample times in seconds. State starts unknown; consecutive successful probes establish healthy and consecutive failed probes establish unhealthy. Opposite outcomes reset the other streak. A gap greater than max_gap_seconds resets state and streaks to unknown before processing the next sample. No wall-clock polling, live monitoring, command execution or failover is performed. Staleness is inferred only between recorded samples; no claim is made about time after the last observation. Publish only synthetic sample sets.

## License
MIT. See LICENSE.
