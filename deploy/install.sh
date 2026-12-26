#!/bin/sh
# Runs on the Pi: loads the image and starts (or updates) the tracker.
set -eu
cd "$(dirname "$0")"
mkdir -p data
printf 'APP_UID=%s\nAPP_GID=%s\n' "$(id -u)" "$(id -g)" > .env
docker load -i goals-tracker.tar.gz
docker compose up -d --force-recreate
echo "Goals tracker is running on port 3650."
