# pricing-tracker

Watch competitor pricing pages and see what changed since the last run. **Keyless.**

| Uses | How |
| --- | --- |
| Fetch with `live=true` | Reads the page from the source now, not from the index, because pricing pages change |
| Fetch with `prompt` | Keenable extracts the plans as JSON: `{plan, price, billing, key_limits}` |

The snapshot is saved to `pricing-state.json`. The diff compares plan names and the price **amount and period**, so a reworded description doesn't count as a change.

## Run

```bash
pip install -r requirements.txt
python track.py                                   # pages listed in urls.txt
python track.py https://example.com/pricing --state acme.json
```

First run:

```text
https://vercel.com/pricing
  first snapshot: 3 plans
    Hobby: $0/mo. (The perfect starting place for your web app.)
    Pro: $20/mo. (Everything you need to build and scale your app.)
    Enterprise: Custom (Critical security, performance, observability, platform SLAs, and support.)
https://supabase.com/pricing
  first snapshot: 4 plans
    Free: $0 (50,000 monthly active users)
    Pro: $25/month (100K monthly active users)
    ...
```

Later runs, when something moved (illustrative):

```text
https://vercel.com/pricing
  ~ Pro price: $20/mo. -> $25/mo.
  + new plan Team: $40/user/month
https://supabase.com/pricing
  no change

1 page(s) changed. Snapshot saved to pricing-state.json
```

## Run it on a schedule

Run it daily from cron or a scheduled GitHub Actions job, and commit `pricing-state.json` or keep it as a build artifact. Each page takes one fetch per run.
