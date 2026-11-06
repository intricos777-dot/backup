# Arch-Zen: Hardened Daily-Driver Distribution
FROM archlinux:latest

ENV LANG=en_US.UTF-8
ENV LC_ALL=en_US.UTF-8
ENV TZ=UTC

RUN pacman -Syu --noconfirm && \
    pacman -S --noconfirm --needed \
    base-devel \
    git \
    curl \
    wget \
    gnupg \
    ca-certificates \
    arch-install-scripts \
    mkinitcpio \
    squashfs-tools \
    xorriso \
    dosfstools \
    mtools \
    python \
    python-pip \
    nodejs \
    npm \
    docker \
    && rm -rf /var/cache/pacman/pkg/*

WORKDIR /zen-build

COPY arch-zen/build.sh /zen-build/build.sh
COPY arch-zen/packages.txt /zen-build/packages.txt
COPY zen-core /zen-core

RUN chmod +x /zen-build/build.sh

ENTRYPOINT ["/zen-build/build.sh"]
