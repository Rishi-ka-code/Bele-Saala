#!/bin/sh
# Fetch NASA POWER daily rain + Tmax (1998-2023) for each district centroid; one request per district, cached.
cd "$(dirname "$0")"
python3 -c "from districts import CENTROIDS as C; [print(k.replace(' ','_'), v[0], v[1]) for k,v in C.items()]" | while read name lat lon; do
  out="raw_power/$name.json"
  [ -s "$out" ] && continue
  curl -sS --max-time 180 -o "$out" "https://power.larc.nasa.gov/api/temporal/daily/point?parameters=PRECTOTCORR,T2M_MAX&community=AG&latitude=$lat&longitude=$lon&start=19980101&end=20231231&format=JSON" || rm -f "$out"
  echo "$name $(wc -c < $out 2>/dev/null)"
done
