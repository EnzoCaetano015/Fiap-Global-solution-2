#!/bin/bash
# Invoked through SSM with an immutable artifact hash; no GitHub token on EC2.
set -euo pipefail
bucket=$1
sha=$2
site=$3
origin=$4
[[ "$sha" =~ ^[a-f0-9]{64}$ ]] || exit 2
for attempt in $(seq 1 120); do
  [ -f /opt/perto/bootstrap-ready ] && break
  sleep 5
done
[ -f /opt/perto/bootstrap-ready ]
mountpoint -q /srv/perto-state
release=/opt/perto/releases/$sha
mkdir -p "$release"
aws s3 cp "s3://$bucket/releases/$sha.zip" /tmp/perto-release.zip --only-show-errors
echo "$sha  /tmp/perto-release.zip" | sha256sum -c -
unzip -oq /tmp/perto-release.zip -d "$release"
cd "$release"
config=Caddyfile
if [[ "$site" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then config=Caddyfile.public-ip; fi
printf 'RELEASE_TAG=%s\nSTATE_DIR=/srv/perto-state\nBIND_ADDRESS=0.0.0.0\nHTTP_PORT=80\nHTTPS_PORT=443\nSITE_ADDRESS=%s\nPUBLIC_ORIGIN=%s\n' "$sha" "$site" "$origin" > runtime.env
printf 'CADDY_CONFIG=%s\n' "$config" >> runtime.env
chmod 600 runtime.env
export DOCKER_BUILDKIT=0
docker build -f infra/docker/api.Dockerfile -t "perto-api:$sha" .
docker build -f infra/docker/web.Dockerfile -t "perto-web:$sha" .
previous=$(readlink -f /opt/perto/current || true)
rollback() {
  if [ -n "$previous" ] && [ -f "$previous/runtime.env" ]; then
    cd "$previous"
    docker compose --env-file runtime.env up -d --no-build
  fi
}
trap rollback ERR
docker compose --env-file runtime.env run --rm --no-deps api python -m app.cli import-catalog --dry-run
# Back up consistently with SQLite's backup API, without copying an open database.
docker compose --env-file runtime.env run --rm --no-deps api python -c "import pathlib,sqlite3; p=pathlib.Path('/state/perto_de_voce.db'); s=sqlite3.connect(p) if p.exists() else None; t=sqlite3.connect('/state/pre-deploy-$sha.db') if s else None; s.backup(t) if s else None; t.close() if t else None; s.close() if s else None"
docker compose --env-file runtime.env stop api
docker compose --env-file runtime.env run --rm --no-deps api python -m app.cli import-catalog
docker compose --env-file runtime.env up -d --no-build --wait --wait-timeout 120
docker compose --env-file runtime.env exec -T api python -c "import json,urllib.request; d=json.load(urllib.request.urlopen('http://localhost:8000/api/v1/catalog/metadata')); assert d['status']=='loaded' and d['total_units']>0; print('Catalog loaded:', d['total_units'])"
ln -sfn "$release" /opt/perto/current
trap - ERR
echo "Application release active: $sha. Verify browser and TLS separately."
