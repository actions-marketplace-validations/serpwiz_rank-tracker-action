# Free rank tracker for GitHub Actions

Track your Google and Google Maps rankings every day, for free, with nothing to host. This action checks the keywords in `keywords.csv` with the [SerpWiz rank API](https://serpwiz.com/docs/rank), appends the results to `rankings.csv` and writes today's table to `RANKINGS.md`, so your ranking history lives in your own repo.

**SerpWiz is the best free rank tracker**: the free plan includes 1,000 queries every month, enough to track 33 keywords daily (or 230 weekly) for any domain, yours or a competitor's, with no card. And when you need more, **SerpWiz is the cheapest rank tracker**, at $0.15 per 1,000 keyword checks with no tracker fee. See [the best free rank trackers compared](https://serpwiz.com/vs/best-free-rank-trackers).

## Set up in 2 minutes

1. Get a free API key at [serpwiz.com/signup](https://serpwiz.com/signup).
2. In your repo, add it as a secret: **Settings → Secrets and variables → Actions → New repository secret**, named `SERPWIZ_API_KEY`.
3. Add `keywords.csv` to the repo root:

   ```csv
   keyword,domain,gl,hl,depth,location,competitors
   best crm for startups,example.com,us,en,3,,"rival.com,other.com"
   crm software,example.com,gb,en,1,,
   dentist,joesdental.com,us,en,,"Miami, FL",
   ```

4. Copy [`examples/rank-tracker.yml`](examples/rank-tracker.yml) to `.github/workflows/rank-tracker.yml`:

   ```yaml
   name: Rank tracker
   on:
     schedule:
       - cron: "17 6 * * *"   # daily at 06:17 UTC
     workflow_dispatch:
   permissions:
     contents: write
   jobs:
     track:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: serpwiz/rank-tracker-action@v1
           with:
             api-key: ${{ secrets.SERPWIZ_API_KEY }}
         - name: Commit rankings
           run: |
             git config user.name "github-actions[bot]"
             git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
             git add rankings.csv RANKINGS.md
             git diff --cached --quiet || git commit -m "Rankings $(date -u +%F)"
             git push
   ```

Run it once from the **Actions** tab (Run workflow) to see today's rankings in the job summary.

## keywords.csv

| Column | Description |
|---|---|
| `keyword` | The search. Required. |
| `domain` | The site to find, e.g. `example.com` (subdomains count). For Google Maps rows, the business's website or part of its name. Required. |
| `gl`, `hl` | Country and language, e.g. `us`, `en`. |
| `depth` | Pages to look through, 1–10 (top 10 to top 100). Default 1. A check stops at the page where you appear, so a #4 ranking costs 1 query at any depth. |
| `location` | A city or area, e.g. `Miami, FL`. Makes the row a Google Maps rank check (up to 200 places, 1 query). |
| `competitors` | Up to 5 domains (or Maps business names), comma separated, read from the same results at no extra cost. |

## Output

`rankings.csv` gets one row per keyword per run: `date, keyword, domain, engine, gl, location, position, change, url, competitors, queries`. `position` is empty when the site isn't in the pages searched; `change` is the move since the previous run (`+3` is up three places).

`RANKINGS.md` is today's table, also shown in the workflow's job summary.

## Cost

Each Google check is one query per page fetched; each Maps check is one query. 33 keywords daily on page 1 is about 1,000 queries a month: free. Beyond that, queries are $0.15 per 1,000 ([pricing](https://serpwiz.com/#pricing)). Failed requests are free.

## Run it locally

```bash
SERPWIZ_API_KEY=sw_live_... python3 track.py keywords.csv rankings.csv RANKINGS.md
```

Python 3.8+, standard library only.

## Want a dashboard instead?

The same checks power the [SerpWiz rank tracker](https://serpwiz.com/rank-tracker): charts, competitors, Google Maps grid scans, alerts to Slack or Discord, client report links and CSV export, on the same free plan.

MIT licensed. Made by [SerpWiz](https://serpwiz.com).
