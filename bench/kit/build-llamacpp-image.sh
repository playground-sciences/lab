#!/usr/bin/env bash
# The CUDA llama.cpp image behind the published NVIDIA rows: CUDA 12.8 base, built for three GPU generations (61 Pascal, 75 Turing, 86 Ampere), MMQ forced.
# usage: build-llamacpp-image.sh [git-ref]   (default: the pinned commit) -> localhost/llamacpp-bench:round0 and :<commit>. Needs podman and the NVIDIA container toolkit.
set -euo pipefail
REF=${1:-0893ec98}
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
cat > "$W/Containerfile" <<'EOF'
FROM nvidia/cuda:12.8.1-devel-ubuntu24.04 AS build
RUN apt-get update && apt-get install -y --no-install-recommends git cmake build-essential libcurl4-openssl-dev ca-certificates && rm -rf /var/lib/apt/lists/*
ARG REF=master
RUN git clone https://github.com/ggml-org/llama.cpp /src && cd /src && git checkout "$REF" && git rev-parse HEAD > /COMMIT
RUN cd /src && cmake -B build -DGGML_CUDA=ON -DGGML_NATIVE=OFF -DCMAKE_CUDA_ARCHITECTURES="61;75;86" -DGGML_CUDA_FORCE_MMQ=ON -DLLAMA_CURL=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_EXE_LINKER_FLAGS=-Wl,--allow-shlib-undefined \
 && cmake --build build --config Release -j"$(nproc)" --target llama-bench llama-server llama-cli
FROM nvidia/cuda:12.8.1-runtime-ubuntu24.04
RUN apt-get update && apt-get install -y --no-install-recommends libcurl4 libgomp1 && rm -rf /var/lib/apt/lists/*
COPY --from=build /src/build/bin/ /usr/local/bin/
COPY --from=build /COMMIT /COMMIT
ENV PATH=/usr/local/bin:$PATH
EOF
podman build --build-arg REF="$REF" -t localhost/llamacpp-bench:round0 "$W"
C=$(podman run --rm localhost/llamacpp-bench:round0 cat /COMMIT)
podman tag localhost/llamacpp-bench:round0 "localhost/llamacpp-bench:${C:0:12}"
echo "llama.cpp commit $C -> localhost/llamacpp-bench:round0 and :${C:0:12}  (record in the round's pin table)"
podman run --rm --device nvidia.com/gpu=all localhost/llamacpp-bench:round0 llama-bench --help >/dev/null && echo "binary runs with the GPU device mapped"
