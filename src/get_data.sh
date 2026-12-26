#!/usr/bin/env bash
# Downloads the public copy of the SEC company facts (1.5 GB) and checks that it is the same file used here.
set -e
mkdir -p data/raw
curl -fL --retry 5 -o data/raw/Facts_UsGaap.parquet "https://huggingface.co/datasets/DenyTranDFW/edgar_xbrl_companyfacts/resolve/main/Facts_UsGaap.parquet"
echo "a6ab4fef2aaddaa6c9324dadccf80f057e2fcae0d80bdaadf4ed1f2483faed81  data/raw/Facts_UsGaap.parquet" | sha256sum -c
