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
    "${CXX:-c++}" -std=c++20 -Wall -Wextra -Werror -pedantic Tests/StarterState.cpp -o "$binary"
    "$binary"
    python3 -B Tests/engine_selection.py
    python3 Tests/check_art.py
    python3 Tools/starter_catalogue.py --check
    python3 Tools/home_index.py --check
    exit 0 ;;
  preview|gpu)
    if [[ $mode == gpu ]]; then export REQUIRE_GPU=1; fi
    exec "${BLENDER:-blender}" --background --factory-startup --python-exit-code 1 --python Authoring/Tools/preview.py ;;
  verify)
    # Record successes and failures independently. A Cycles problem should not
    # prevent the editor from compiling or the Vulkan checks from running.
    mkdir -p Saved
    report=$(mktemp -d "$here/Saved/verify-XXXXXXXX")
    echo "Desktop run: $report"
    if command -v nvidia-smi >/dev/null; then
      nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv | tee "$report/cards.txt" || true
    fi
    bash "$here/garden.sh" check 2>&1 | tee "$report/tests.log"
    result=0
    if GARDEN_RENDER_DIR="$report" WIDTH="${WIDTH:-1920}" SAMPLES="${SAMPLES:-64}" \
        bash "$here/garden.sh" gpu 2>&1 | tee "$report/blender.log" && [[ -s "$report/Birdbath.png" ]]; then
      echo "Blender GPU render complete"
    else
      echo "GPU render failed. Inspect $report/blender.log" >&2
      result=1
    fi
    if ! bash "$here/garden.sh" capture "$report" "$@" 2>&1 | tee "$report/build.log"; then
      echo "Unreal verification failed. Inspect $report/build.log and any engine log." >&2
      result=1
    fi
    echo "Desktop run: $report"
    exit "$result" ;;
  build|import|play|editor|smoke|capture|motion|hands-test|tools-test|botany-test|petal-test|sanctuary-test|detail-test|furniture-test|grove-test|journal-test|starter-test) ;;
  *) echo 'Usage: ./garden.sh [check|preview|gpu|verify|build|import|play|editor|smoke|capture|motion|hands-test|tools-test|botany-test|petal-test|sanctuary-test|detail-test|furniture-test|grove-test|journal-test|starter-test]' >&2; exit 2 ;;
esac

UE_ROOT=$(python3 Tools/engine.py)
engine="$UE_ROOT/Engine"
editor="$engine/Binaries/Linux/UnrealEditor"
build="$engine/Build/BatchFiles/Linux/Build.sh"
mkdir -p Saved
# UnrealBuildTool rotates Trace.uba before it acquires -WaitMutex. Serialise
# build and asset writes so two GPU replays can safely start together.
# A detached UnrealTraceServer can outlive both the commandlet and game.
# Keep the descriptor in this shell only while a child performs a write.
exec 9>Saved/garden-writer.lock
flock 9
bash "$build" 9>&- ZendGardenEditor Linux Development "-Project=$project" -WaitMutex
if [[ $mode == build ]]; then exit 0; fi

marker=Saved/import-complete.txt
# Reimport after changes to source art, the asset builder or its material graph.
for audio in ../assets/audio/{day,night,rain,bath_birds}.wav; do
  [[ -s $audio ]] || { echo "Missing $audio. Use the full GitHub checkout." >&2; exit 1; }
done
key=$(find Authoring/SourceArt Authoring/Shoots Authoring/Interface Content/Interface Content/Garden Content/Python/import_garden.py Source/ZendGarden/ZendAssets.cpp Source/ZendGarden/Shoots.h \
  "$editor" ../assets/audio/{day,night,rain,bath_birds}.wav \
  -type f ! -name 'Craft*.zmesh' ! -name 'hand_tools.json' -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum)
if [[ $mode == import || ! -f $marker || ! -f Saved/import.sha256 || $(cat Saved/import.sha256) != "$key" ]] ||
   ! python3 Tests/check_art.py --imported; then
  python3 Tests/check_art.py
  if [[ $mode == import ]]; then export ZEND_FORCE_IMPORT=1; fi
  rm -f "$marker"
  "$editor" "$project" 9>&- -run=pythonscript "-script=$here/Content/Python/import_garden.py" \
    -unattended -nop4 -nosplash -AllowCommandletRendering -vulkan -stdout -FullStdOutLogOutput
  [[ -s $marker ]] || { echo 'Garden import failed. Inspect Saved/Logs.' >&2; exit 1; }
  python3 Tests/check_art.py --imported
  echo "$key" > Saved/import.sha256
fi
# Cloud lighting is independent of the static mesh import.
cloud=Content/Python/import_clouds.py
cloud_key=$(sha256sum "$cloud" Authoring/SourceArt/CloudLight.png)
if [[ $mode == import || ! -s Saved/cloud.sha256 || $(cat Saved/cloud.sha256) != "$cloud_key" ||
      ! -s Content/InSeason/M_ValleyCloud.uasset || ! -s Content/InSeason/M_CloudLight.uasset || ! -s Content/InSeason/CloudLight.uasset ]]; then
  "$editor" "$project" 9>&- -run=pythonscript "-script=$here/$cloud" \
    -unattended -nop4 -nosplash -AllowCommandletRendering -vulkan -stdout -FullStdOutLogOutput
  [[ -s Content/InSeason/M_ValleyCloud.uasset && -s Content/InSeason/M_CloudLight.uasset && -s Content/InSeason/CloudLight.uasset ]]
  echo "$cloud_key" > Saved/cloud.sha256
fi
# Keep the camera pass independent of the botanical material cache.
visibility=Content/Python/import_visibility.py
pass=Content/InSeason/M_GardenVisibility.uasset
if [[ $mode == import || ! -f $pass || $visibility -nt $pass ]]; then
  "$editor" "$project" 9>&- -run=pythonscript "-script=$here/$visibility" \
    -unattended -nop4 -nosplash -AllowCommandletRendering -vulkan -stdout -FullStdOutLogOutput
  [[ -s $pass ]] || { echo "Visibility material import failed." >&2; exit 1; }
fi
# Water has its own shader and four meshes. Shoreline edits should not
# invalidate the unrelated bark, ground and plant material cache.
pond=Content/Python/import_pond.py
pond_key=$(sha256sum "$pond" Content/Garden/pond.json Authoring/SourceArt/Pond*.zmesh Source/ZendGarden/ZendAssets.cpp Source/ZendGarden/Shoots.h)
if [[ $mode == import || ! -s Saved/pond.sha256 || $(cat Saved/pond.sha256) != "$pond_key" ]] ||
   ! python3 Tests/check_art.py --pond-imported; then
  "$editor" "$project" 9>&- -run=pythonscript "-script=$here/$pond" \
    -unattended -nop4 -nosplash -AllowCommandletRendering -vulkan -stdout -FullStdOutLogOutput
  python3 Tests/check_art.py --pond-imported
  echo "$pond_key" > Saved/pond.sha256
fi
workshop=Content/Python/import_furniture.py
workshop_key=$(sha256sum "$workshop" Content/Garden/furniture.json Content/Garden/hand_tools.json Authoring/SourceArt/Craft*.zmesh Authoring/Shop/Shop*.png Source/ZendGarden/ZendAssets.cpp Source/ZendGarden/Shoots.h)
if [[ $mode == import || ! -s Saved/workshop.sha256 || $(cat Saved/workshop.sha256) != "$workshop_key" ]] ||
   ! python3 Tests/check_art.py --workshop-imported; then
  "$editor" "$project" 9>&- -run=pythonscript "-script=$here/$workshop" \
    -unattended -nop4 -nosplash -AllowCommandletRendering -vulkan -stdout -FullStdOutLogOutput
  python3 Tests/check_art.py --workshop-imported
  echo "$workshop_key" > Saved/workshop.sha256
fi
botany=Content/Python/import_botany.py
botany_key=$(sha256sum "$botany" Content/Garden/botany.json Content/Garden/arboretum.json Authoring/SourceArt/Grove*Leaf.zmesh Source/ZendGarden/GroveShoots.h Authoring/Shoots/*.shoot Authoring/SourceArt/*Floret.zmesh Authoring/SourceArt/*Peel*.zmesh Source/ZendGarden/ZendAssets.cpp Source/ZendGarden/Shoots.h)
if [[ $mode == import || ! -s Saved/botany.sha256 || $(cat Saved/botany.sha256) != "$botany_key" ]] ||
   ! python3 Tests/check_art.py --botany-imported; then
  "$editor" "$project" 9>&- -run=pythonscript "-script=$here/$botany" \
    -unattended -nop4 -nosplash -AllowCommandletRendering -vulkan -stdout -FullStdOutLogOutput
  python3 Tests/check_art.py --botany-imported
  echo "$botany_key" > Saved/botany.sha256
fi
exec 9>&-
case "$mode" in
  import) exit 0 ;;
  editor) exec "$editor" "$project" "$@" ;;
  play) exec "$editor" "$project" -game -windowed -ResX=1600 -ResY=900 "$@" ;;
  tools-test|hands-test)
    extra=()
    if [[ "$mode" == hands-test ]]; then extra=(-ZendCloseWork); fi
    report=$(mktemp -d "$here/Saved/verify-XXXXXXXX")
    echo "Tool replay $report"
    timeout 8m "$editor" "$project" -game -windowed -ResX=1600 -ResY=900 -vulkan -unattended -nosplash \
      -ZendStarterTest -ZendToolCheck "${extra[@]}" "-ModelContextProtocolPort=${GARDEN_TEST_PORT:-8012}" "-abslog=$report/engine.log" "-ZendRun=$(basename "$report")" "$@"
    python3 Tests/check_tools.py "$report" "${extra[@]}" ;;
  botany-test|petal-test|sanctuary-test)
    options=()
    validation=()
    if [[ $mode == sanctuary-test ]]; then
      options=(-ZendSanctuary)
      validation=(--sanctuary)
    elif [[ $mode == petal-test ]]; then
      options=(-ZendPetalCheck)
      validation=(--petals)
    fi
    report=$(mktemp -d "$here/Saved/verify-XXXXXXXX")
    echo "Botany review $report"
    timeout 6m "$editor" "$project" -game -windowed -ResX=1920 -ResY=1080 -vulkan -unattended -nosplash \
      -ZendStarterTest -ZendBotanyCheck "${options[@]}" "-ModelContextProtocolPort=${GARDEN_TEST_PORT:-8012}" '-ExecCmds=r.ScreenPercentage 100,r.VSync 0,t.MaxFPS 0' "-abslog=$report/engine.log" "-ZendRun=$(basename "$report")" "$@"
    python3 Tests/check_botany.py "$report" "${validation[@]}" ;;
  detail-test)
    report=$(mktemp -d "$here/Saved/verify-XXXXXXXX")
    echo "Detail review $report"
    timeout 6m "$editor" "$project" -game -windowed -ResX=1920 -ResY=1080 -vulkan -unattended -nosplash \
      -ZendStarterTest -ZendDetailCheck "-ModelContextProtocolPort=${GARDEN_TEST_PORT:-8012}" "-abslog=$report/engine.log" "-ZendRun=$(basename "$report")" "$@"
    python3 Tests/check_furniture.py "$report" --details ;;
  furniture-test)
    report=$(mktemp -d "$here/Saved/verify-XXXXXXXX")
    echo "Workshop review $report"
    timeout 6m "$editor" "$project" -game -windowed -ResX=1920 -ResY=1080 -vulkan -unattended -nosplash \
      -ZendStarterTest -ZendFurnitureCheck "-ModelContextProtocolPort=${GARDEN_TEST_PORT:-8012}" "-abslog=$report/engine.log" "-ZendRun=$(basename "$report")" "$@"
    python3 Tests/check_furniture.py "$report" ;;
  grove-test)
    report=$(mktemp -d "$here/Saved/verify-XXXXXXXX")
    echo "Orchard and pond review $report"
    timeout 6m "$editor" "$project" -game -windowed -ResX=1920 -ResY=1080 -vulkan -unattended -nosplash \
      -ZendStarterTest -ZendGroveCheck "-ModelContextProtocolPort=${GARDEN_TEST_PORT:-8012}" "-abslog=$report/engine.log" "-ZendRun=$(basename "$report")" "$@"
    python3 Tests/check_grove.py "$report" ;;
  journal-test)
    report=$(mktemp -d "$here/Saved/verify-XXXXXXXX")
    echo "HUD review $report"
    timeout 6m "$editor" "$project" -game -windowed -ResX=1280 -ResY=720 -vulkan -unattended -nosplash \
      -ZendStarterTest -ZendJournalCheck "-ModelContextProtocolPort=${GARDEN_TEST_PORT:-8012}" "-abslog=$report/engine.log" "-ZendRun=$(basename "$report")" "$@"
    python3 Tests/check_journal.py "$report"
    python3 Tools/sweep_report.py "$report" ;;
  starter-test)
    report=$(mktemp -d "$here/Saved/verify-XXXXXXXX")
    echo "Starter test: $report"
    timeout 10m "$editor" "$project" -game -windowed -ResX=1600 -ResY=900 -vulkan -unattended -nosplash \
      -ZendStarterTest "-ModelContextProtocolPort=${GARDEN_TEST_PORT:-8012}" "-abslog=$report/engine.log" "-ZendRun=$(basename "$report")" "$@"
    python3 Tests/check_starter.py "$report"
    timeout 10m "$editor" "$project" -game -windowed -ResX=1600 -ResY=900 -vulkan -unattended -nosplash \
      -ZendStarterTest -ZendStarterResume "-ModelContextProtocolPort=${GARDEN_TEST_PORT:-8012}" "-abslog=$report/resume.log" "-ZendRun=$(basename "$report")" "$@"
    python3 Tests/check_starter.py "$report" --resume ;;
  capture|motion)
    report=${1:?Missing verification directory}
    shift
    log="$report/engine.log"
    size=(-ResX=2560 -ResY=1440)
    extra=()
    if [[ $mode == motion ]]; then size=(-ResX=1280 -ResY=720); extra=(-ZendMotion); fi
    timeout 15m "$editor" "$project" -game -windowed "${size[@]}" "${extra[@]}" -vulkan -unattended -nosplash \
      -ZendSmoke -ZendCapture "-ModelContextProtocolPort=${GARDEN_TEST_PORT:-8012}" "-abslog=$log" "-ZendRun=$(basename "$report")" "$@"
    if [[ $mode == motion ]]; then
      python3 Tests/check_motion.py "$report"
      exit 0
    fi
    grep -F 'In Season ready' "$log"
    grep -F 'In Season timing' "$log"
    checks=()
    for arg in "$@"; do
      if [[ $arg == -ZendScenes ]]; then checks+=(--scenes); fi
      if [[ $arg == -ZendPlants ]]; then checks+=(--plants); fi
      if [[ $arg == -ZendCatalogue ]]; then checks+=(--catalogue); fi
      if [[ $arg == -ZendObjects ]]; then checks+=(--objects); fi
    done
    python3 Tests/check_captures.py "$report" "${checks[@]}" ;;
  smoke)
    log="$here/Saved/garden-smoke.log"
    rm -f "$log"
    timeout 10m "$editor" "$project" -game -windowed -ResX=1280 -ResY=720 -unattended -nosplash \
      -ZendSmoke "-ModelContextProtocolPort=${GARDEN_TEST_PORT:-8012}" "-abslog=$log" "$@"
    grep -F 'In Season ready' "$log" ;;
esac
