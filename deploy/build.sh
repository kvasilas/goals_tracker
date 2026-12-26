#!/bin/sh
# Runs on your computer: builds the image and collects everything the Pi needs.
# Builds for a 32-bit Pi (uname -m prints armv7l). For a 64-bit one (aarch64):
#   PLATFORM=linux/arm64 deploy/build.sh
set -eu
cd "$(dirname "$0")/.."
out=dist/goals-tracker
mkdir -p "$out"
docker build --platform "${PLATFORM:-linux/arm/v7}" -t goals-tracker:latest .
docker save goals-tracker:latest -o "$out/goals-tracker.tar"
gzip -f "$out/goals-tracker.tar"
cp deploy/docker-compose.yml deploy/install.sh goals.json "$out/"
echo "Ready: $out"
