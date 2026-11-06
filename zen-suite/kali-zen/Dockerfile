# Kali-Zen: Hardened Pentest Distribution
FROM kalilinux/kali-rolling:latest

ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8
ENV TZ=UTC

RUN apt-get update && apt-get install -y --no-install-recommends \
    debootstrap \
    squashfs-tools \
    genisoimage \
    xorriso \
    isolinux \
    syslinux-utils \
    live-build \
    git \
    curl \
    wget \
    gnupg \
    ca-certificates \
    python3 \
    nodejs \
    npm \
    docker.io \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /zen-build

COPY kali-zen/build.sh /zen-build/build.sh
COPY kali-zen/packages.txt /zen-build/packages.txt
COPY zen-core /zen-core

RUN chmod +x /zen-build/build.sh

ENTRYPOINT ["/zen-build/build.sh"]
