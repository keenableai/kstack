# topic-radar

One timeline for a topic, covering the past 30 days and everything from now on. **Search is keyless; the monitor needs `KEENABLE_API_KEY`.**

A monitor never backfills, and Search only knows what has already been published. This recipe uses both:

| Step | Uses |
| --- | --- |
| 1. Backfill | Search runs three angles (news, official announcements, analysis) with `published_after: "30d"` |
| 2. Forward | Monitors: find or create a monitor for the topic, then read its hits since the last run |
| 3. Merge | Deduplicated by URL and grouped by day. A monitor hit carries `importance` and `same_story` |

## Run

```bash
pip install -r requirements.txt
python radar.py "EU AI Act enforcement" --no-monitor --days 14    # keyless: backfill only
KEENABLE_API_KEY=keen_... python radar.py "EU AI Act enforcement" # backfill + monitor
```

```text
backfill: 22 pages from the last 14 days
monitor mon_2814e038590941f4ab1bc72e created: new pages arrive within minutes to hours; 0 new page(s)
timeline: radar-eu-ai-act-enforcement.md (22 pages)
```

`radar-eu-ai-act-enforcement.md` (the monitor line is illustrative):

```markdown
## 2026-11-17

- [Digital Omnibus Moves AI Act High-Risk Deadlines to December 2027 and August 2028](https://thenyjournals.com/...) · _search_
  The amended Article 5 adds a prohibition covering non-consensual intimate deepfakes ...
- ★★★★ [Example: national regulator opens first AI Act investigation](https://example.com/...) (+3 similar) · _monitor_
  One-line summary written by the monitor ...
```

Run it again any time. The backfill runs only once. After that, each run adds only the monitor hits newer than the last one it saw (kept in `radar-<topic>.state.json`).
