# Multi-stage Linux build agent
# Stage 1: Build tools layer
FROM ubuntu:22.04 AS build-tools
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc g++ cmake ninja-build python3 python3-pip \
    git curl wget ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Stage 2: Runtime image (build artefacts only)
FROM ubuntu:22.04 AS runtime
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip git curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY --from=build-tools /usr/bin/gcc /usr/bin/gcc
COPY --from=build-tools /usr/bin/g++ /usr/bin/g++

WORKDIR /workspace
RUN useradd -m -u 1000 builder
USER builder
CMD ["/bin/bash"]
