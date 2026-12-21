FROM python:3.12-slim AS builder
WORKDIR /site
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY pelicanconf.py .
COPY data data
COPY theme theme
COPY content content
COPY scripts scripts
ARG PRETALX_CFP_URL
RUN python -m pelican content -s pelicanconf.py && python scripts/check.py

FROM nginxinc/nginx-unprivileged:alpine
COPY --from=builder /site/dist/ /usr/share/nginx/html/
EXPOSE 8080
