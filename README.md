# Media Transcoding Platform

A runnable, standard-library-only Python platform for planning, validating,
queueing, executing (simulated byte-level pipeline), persisting and reporting
media transcoding jobs — video, audio and image renditions.

## Features
- Format & codec registry (mp4/mov/mkv/webm/mp3/aac/wav/flac/jpg/png/webp/gif)
- Built-in rendition profiles (1080p/720p/480p/360p, audio, thumbnail, podcast...)
- Job lifecycle: queued → running → completed/failed/cancelled, priority queue
- Pipeline planner: probe → decode → scale → encode → mux → verify steps
- Estimators: output size, bitrate, duration, cost units, ETA
- Validation engine with structured issues (errors/warnings)
- Persistence: JSON + SQLite repositories
- Reporting: summary, per-format/codec/status breakdowns, CSV/JSON/Markdown export
- Metrics & health checks, scheduler with retries/backoff, event log
- CLI and API-like facade (`TranscodingAPI`) — no external dependencies

## Quick start
```bash
PYTHONPATH=src python3 -m media_transcoding.cli profiles
PYTHONPATH=src python3 -m media_transcoding.cli plan --input movie.mp4 --profile hd720 --duration 120 --width 1920 --height 1080
PYTHONPATH=src python3 -m media_transcoding.cli submit --input movie.mp4 --profile hd720 --duration 120 --width 1920 --height 1080 --run
PYTHONPATH=src python3 -m media_transcoding.cli demo
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Python API
```python
from media_transcoding.api import TranscodingAPI
api = TranscodingAPI()
job = api.submit("movie.mp4", "hd720", duration_s=120, width=1920, height=1080)
result = api.run_job(job["id"])
print(api.report())
```

## Layout
`src/media_transcoding/` — 16 modules: errors, utils, formats, codecs, profiles,
models, validation, estimator, pipeline, transcoder, queueing, scheduler,
storage, reporting, metrics, api, cli, config.
`docs/` architecture, API, profiles, operations. `tests/` unittest suite (50+).
`examples/` runnable demo script.

## License
MIT — see LICENSE.


---

## 🖼️ Project Snapshot

![Media Transcoding Platform cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Media%20Transcoding&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Media Transcoding Platform repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=media-transcoding-platform&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [💼 LinkedIn](https://www.linkedin.com/in/ammar-abdelfttah-4279b0325/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
