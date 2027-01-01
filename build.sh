#!/bin/sh
# Pack the plugin into the file people install in the Claude app.
set -e
cd "$(dirname "$0")/plugins/social-media-studio"
rm -rf scripts/__pycache__ ../../social-media-studio.plugin
zip -qr ../../social-media-studio.plugin . -x "*.DS_Store"
echo "built social-media-studio.plugin"
