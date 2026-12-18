FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    wget \
    git \
    unzip \
    xz-utils \
    build-essential \
    python3 \
    ninja-build \
    cmake \
    ccache \
    clang-20 \
    clang-tools-20 \
    lld-20 \
    llvm-20 \
    libvulkan-dev \
    libicu-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

RUN ln -sf /usr/lib/llvm-20/bin/clang-cl /usr/local/bin/clang-cl \
    && ln -sf /usr/lib/llvm-20/bin/lld-link /usr/local/bin/lld-link \
    && ln -sf /usr/lib/llvm-20/bin/llvm-lib /usr/local/bin/llvm-lib \
    && ln -sf /usr/lib/llvm-20/bin/llvm-rc  /usr/local/bin/llvm-rc \
    && ln -sf /usr/lib/llvm-20/bin/llvm-ml  /usr/local/bin/llvm-ml \
    && ln -sf /usr/lib/llvm-20/bin/llvm-mt  /usr/local/bin/llvm-mt \
    && clang-cl --version && lld-link --version

ARG XWIN_VERSION=0.10.0
RUN curl -fsSL "https://github.com/Jake-Shadle/xwin/releases/download/${XWIN_VERSION}/xwin-${XWIN_VERSION}-x86_64-unknown-linux-musl.tar.gz" \
    | tar -xz -C /usr/local/bin --strip-components=1 "xwin-${XWIN_VERSION}-x86_64-unknown-linux-musl/xwin" \
    && xwin --version

ENV UE_XWIN_ROOT=/opt/xwin
ENV UE_XWIN_MSVC_VERSION=14.44.35211
ENV UE_XWIN_MSVC_VERSION=14.44.35211

ARG UID=1000
ARG GID=1000
RUN (userdel -r ubuntu 2>/dev/null || true) \
    && (groupdel ubuntu 2>/dev/null || true) \
    && groupadd -g ${GID} uelinuxgroup \
    && useradd -m -s /bin/bash -u ${UID} -g ${GID} uelinux \
    && mkdir -p /opt/xwin /workspace \
    && chown -R uelinux:uelinuxgroup /opt/xwin /workspace

USER uelinux
WORKDIR /workspace
