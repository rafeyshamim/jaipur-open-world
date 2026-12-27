#!/bin/sh
# downloads the finished city (2.5 GB) from the releases page into city/
set -e
cd "$(dirname "$(readlink -f "$0")")"
[ -f city/net.bin ] && { echo "city/ is already there"; exit 0; }
U="${CITY_URL:-https://github.com/rafeyshamim/jaipur-open-world/releases/download/city-1}"
mkdir -p data/download; cd data/download
for f in SHA256SUMS jaipur-city.tar.0 jaipur-city.tar.1; do echo "$f"; curl -fL --retry 5 -C - -o "$f" "$U/$f"; done
sha256sum -c SHA256SUMS
cat jaipur-city.tar.0 jaipur-city.tar.1 | tar -xf - -C ../..
rm -f SHA256SUMS jaipur-city.tar.0 jaipur-city.tar.1
echo "The city is ready. Start the game with ./play.sh"
