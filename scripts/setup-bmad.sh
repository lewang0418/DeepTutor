#!/bin/sh
set -eu
scripts=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
exec node "$scripts/bmad/setup.mjs" "$@"
