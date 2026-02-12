#!/bin/sh
set -e

# Secure Build Runner Entrypoint

if [ -n "$PRE_BUILD_HOOK" ] && [ -x "$PRE_BUILD_HOOK" ]; then
  echo "Running pre-build hook: $PRE_BUILD_HOOK"
  "$PRE_BUILD_HOOK"
fi

# Run the command
exec "$@"
