# python:3.12-slim, pinned by digest for reproducible builds (resolved 2026-07-08).
FROM python:3.12-slim@sha256:423ed6ab25b1921a477529254bfeeabf5855151dc2c3141699a1bfc852199fbf

RUN pip install --no-cache-dir \
        pytest==8.4.1 \
        pytest-json-report==1.5.0

WORKDIR /app

# Only the task input is shipped into the image. The reference solution
# (solve.py / solve.sh) and any solution hints are intentionally NOT
# copied here -- the agent must derive report.json itself.
COPY access.log /app/access.log
