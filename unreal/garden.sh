#!/usr/bin/env bash
# Linux entry point. The Godot project and its saves are never opened.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
here=$PWD
project="$here/ZendGarden.uproject"
mode=${1:-play}
if (($#)); then shift; fi

case "$mode" in
  check)
    binary=$(mktemp)
    trap 'rm -f -- "$binary"' EXIT
    "${CXX:-c++}" -std=c++20 -Wall -Wextra -Werror -pedantic Tests/GardenState.cpp -o "$binary"
    "$binary"
    python3 Tests/check_art.py
    exit 0 ;;
  preview|gpu)
    if [[ $mode == gpu ]]; then export REQUIRE_GPU=1; fi
    exec "${BLENDER:-blender}" --background --factory-startup --python-exit-code 1 --python Authoring/Tools/preview.py ;;
  build|import|play|editor|smoke) ;;
  *) echo 'Usage: ./garden.sh [check|preview|gpu|build|import|play|editor|smoke]' >&2; exit 2 ;;
esac

# UE_ROOT points to the directory containing Engine. Prefer an explicit install.
if [[ -z ${UE_ROOT:-} ]]; then
  if command -v UnrealEditor >/dev/null; then
    UE_ROOT=$(realpath "$(dirname "$(realpath "$(command -v UnrealEditor)")")/../../..")
  else
    for candidate in "$HOME"/{UnrealEngine,UnrealEngine-5.7,UE_5.7} /opt/{UnrealEngine,UE_5.7} "$HOME"/Linux_Unreal_Engine_5.7*; do
      if [[ -x "$candidate/Engine/Binaries/Linux/UnrealEditor" ]]; then UE_ROOT=$candidate; break; fi
    done
  fi
fi
engine="${UE_ROOT:-}/Engine"
editor="$engine/Binaries/Linux/UnrealEditor"
build="$engine/Build/BatchFiles/Linux/Build.sh"
if [[ ! -x $editor || ! -f $build ]]; then
  echo 'Unreal Engine 5.7 not found. Set UE_ROOT to the absolute directory containing Engine.' >&2
  exit 2
fi
mkdir -p Saved
bash "$build" ZendGardenEditor Linux Development "-Project=$project" -WaitMutex
if [[ $mode == build ]]; then exit 0; fi

marker=Saved/import-complete.txt
# Reimport after changes to source art, the asset builder or its material graph.
key=$(find Authoring/SourceArt Content/Garden Content/Python/import_garden.py Source/ZendGarden/ZendAssets.cpp \
  -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum)
if [[ $mode == import || ! -f $marker || ! -f Saved/import.sha256 || $(cat Saved/import.sha256) != "$key" ]] ||
   ! python3 Tests/check_art.py --imported; then
  python3 Tests/check_art.py
  rm -f "$marker"
  "$editor" "$project" -run=pythonscript "-script=$here/Content/Python/import_garden.py" \
    -unattended -nop4 -nosplash -stdout -FullStdOutLogOutput
  [[ -s $marker ]] || { echo 'Garden import failed. Inspect Saved/Logs.' >&2; exit 1; }
  python3 Tests/check_art.py --imported
  echo "$key" > Saved/import.sha256
fi
case "$mode" in
  import) exit 0 ;;
  editor) exec "$editor" "$project" "$@" ;;
  play) exec "$editor" "$project" -game -windowed -ResX=1600 -ResY=900 "$@" ;;
  smoke)
    log="$here/Saved/garden-smoke.log"
    rm -f "$log"
    timeout 10m "$editor" "$project" -game -windowed -ResX=1280 -ResY=720 -unattended -nosplash \
      -ZendSmoke "-abslog=$log" "$@"
    grep -F 'In Season ready' "$log" ;;
esac
