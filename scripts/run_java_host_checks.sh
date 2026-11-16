#!/usr/bin/env bash
# Java host checks: never claim Android SDK/HDMI hardware success.
set -euo pipefail
if ! command -v javac >/dev/null 2>&1 || ! command -v java >/dev/null 2>&1; then
  echo 'JDK 17+ unavailable; Java host checks cannot run' >&2
  exit 2
fi
repo="$(cd "$(dirname "$0")/.." && pwd)"
source_dir="$repo/android-tv/app/src/main/java/com/crplaystationsubs/tv"
tests="$repo/android-tv/tests/jvm"
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT
javac -d "$out" \
  "$source_dir/CaptionOrderGuard.java" \
  "$source_dir/LatestCaptionUiBuffer.java" \
  "$source_dir/ConnectionRetryPolicy.java" \
  "$source_dir/NetworkListenerSupervisor.java" \
  "$source_dir/CaptionStyle.java" \
  "$source_dir/HdmiOverlayProbe.java" \
  "$source_dir/HdmiEvidence.java" \
  "$source_dir/TvRuntimeDiagnostics.java" \
  "$source_dir/CaptionPresentationClock.java" \
  "$source_dir/ApiClient.java" \
  "$source_dir/LanDiscovery.java" \
  "$source_dir/SetupRequestGuard.java" \
  "$tests/stubs/org/json/JSONObject.java" \
  "$tests/CaptionOrderGuardTest.java" \
  "$tests/LatestCaptionUiBufferTest.java" \
  "$tests/ConnectionRetryPolicyTest.java" \
  "$tests/NetworkListenerSupervisorTest.java" \
  "$tests/ConnectionReplacementTest.java" \
  "$tests/PairedHostSwitchWireTest.java" \
  "$tests/ConnectionQueueGenerationTest.java" \
  "$tests/CaptionStyleTest.java" \
  "$tests/HdmiOverlayProbeTest.java" \
  "$tests/HdmiEvidenceTest.java" \
  "$tests/TvRuntimeDiagnosticsTest.java" \
  "$tests/CaptionPresentationClockTest.java" \
  "$tests/ApiClientLocalNetworkTest.java" \
  "$tests/LanDiscoveryTest.java" \
  "$tests/SetupRequestGuardTest.java" \
  "$tests/PairedRequestRaceWireTest.java" \
  "$tests/HostSwitchCaptionSessionTest.java"
for main in CaptionOrderGuardTest ConnectionRetryPolicyTest CaptionStyleTest ApiClientLocalNetworkTest LatestCaptionUiBufferTest CaptionPresentationClockTest HdmiOverlayProbeTest NetworkListenerSupervisorTest HdmiEvidenceTest TvRuntimeDiagnosticsTest LanDiscoveryTest ConnectionReplacementTest PairedHostSwitchWireTest ConnectionQueueGenerationTest SetupRequestGuardTest PairedRequestRaceWireTest HostSwitchCaptionSessionTest; do
  java -cp "$out" "com.crplaystationsubs.tv.$main"
done
