#!/usr/bin/env bash
# Deploy public/ to the Cloudflare Pages project (Direct Upload) with wrangler, same method as aurum-site.
# Needs CLOUDFLARE_API_TOKEN (Pages: Edit). Creates the Pages project on first run.
set -euo pipefail
: "${CLOUDFLARE_API_TOKEN:?CLOUDFLARE_API_TOKEN must be set}"
export CLOUDFLARE_ACCOUNT_ID="${CLOUDFLARE_ACCOUNT_ID:-f7039a241390f01d1c530eee174c294c}"
export WRANGLER_SEND_METRICS=false
PROJECT="${PAGES_PROJECT:-my-valley}"
cd "$(dirname "$0")/.."
W="npx --yes wrangler@4"
if ! $W pages project list 2>/dev/null | grep -q " $PROJECT "; then
  echo "creating Pages project $PROJECT"
  $W pages project create "$PROJECT" --production-branch main || true
fi
MSG="$(git log -1 --pretty=%s 2>/dev/null || echo manual deploy)"
HASH="$(git rev-parse --short HEAD 2>/dev/null || echo none)"
$W pages deploy public --project-name "$PROJECT" --branch main --commit-hash "$HASH" --commit-message "$MSG" --commit-dirty=true
