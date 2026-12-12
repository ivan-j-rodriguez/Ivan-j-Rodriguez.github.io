#!/bin/bash
# Starts bridge + quick tunnel, publishes URL to GitHub Pages config.
cd "$(dirname "$0")"
python3 bridge.py &
BRIDGE=$!
trap "kill $BRIDGE" EXIT
while true; do
  cloudflared tunnel --url http://localhost:8791 2>&1 | while read -r line; do
    echo "$line"
    URL=$(echo "$line" | grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' | head -1)
    if [ -n "$URL" ]; then
      echo "{\"brain\":\"$URL\",\"updated\":\"$(date -u +%FT%TZ)\"}" > pip-brain.json
      echo "Publishing $URL"
      # Requires the github.io repo cloned at ~/ivan-j-rodriguez.github.io with push access
      if [ -d "$HOME/ivan-j-rodriguez.github.io" ]; then
        cp pip-brain.json /tmp/pip-brain.json
        (cd "$HOME/ivan-j-rodriguez.github.io" && git fetch origin && git reset --hard origin/main)
        cp /tmp/pip-brain.json "$HOME/ivan-j-rodriguez.github.io/pip-brain.json"
        (cd "$HOME/ivan-j-rodriguez.github.io" && git add pip-brain.json && git commit -m "brain url" && git push)
      fi
    fi
  done
  sleep 120
done
