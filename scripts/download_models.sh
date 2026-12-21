#!/usr/bin/env bash
# Downloads the OpenCV face models (YuNet detector: MIT, SFace recognizer: Apache-2.0).
set -euo pipefail
DIR="${1:-${MODELS_DIR:-models}}"
mkdir -p "$DIR"
fetch() {
  local url="$1" out="$DIR/$2" sha="$3"
  if [ ! -s "$out" ]; then curl -fsSL "$url" -o "$out"; fi
  echo "$sha  $out" | sha256sum -c -
}
fetch https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx \
  face_detection_yunet_2023mar.onnx 8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4
fetch https://huggingface.co/opencv/face_recognition_sface/resolve/main/face_recognition_sface_2021dec.onnx \
  face_recognition_sface_2021dec.onnx 0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79
