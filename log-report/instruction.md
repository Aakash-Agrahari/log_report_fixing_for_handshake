There is an Apache/NCSA "combined"-style access log at `/app/access.log` in the
working directory. Analyze the traffic and write a small JSON summary report to
`/app/report.json`.

The report must be a single JSON object with exactly these three keys:

1. `total_requests` (integer) — the total number of log lines (requests) in
   `access.log`.
2. `unique_ips` (integer) — the number of distinct client IP addresses that
   appear in `access.log`.
3. `top_path` (string) — the request path (e.g. `/index.html`) that was
   requested the most times. If there is a tie, any of the tied paths is
   accepted.

Success criteria (checked by the grader):

1. `/app/report.json` exists and contains valid JSON.
2. The JSON object has exactly the keys `total_requests`, `unique_ips`, and
   `top_path`, with the types described above.
3. `total_requests` and `unique_ips` exactly match the true counts computed
   from `/app/access.log`.
4. `top_path` exactly matches the most-requested path in `/app/access.log`.
