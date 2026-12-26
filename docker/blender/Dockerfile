# Blender 4.5 LTS from the official tarball, on the PATH
FROM agentic3d-base

ARG BLENDER=4.5.18
ARG BLENDER_SHA256=1109ac2261edee8d1074283ddefc6f150a7590e1d6c73ac00144ce64cc81ffad

USER root
# Libraries the Linux tarball expects from the system
RUN apt-get update \
 && apt-get install -y --no-install-recommends libegl1 libgl1 libice6 libsm6 libx11-6 libxext6 libxfixes3 \
      libxi6 libxkbcommon0 libxrender1 libxxf86vm1 \
 && rm -rf /var/lib/apt/lists/* \
 && curl -fsSLo /tmp/blender.tar.xz https://download.blender.org/release/Blender4.5/blender-${BLENDER}-linux-x64.tar.xz \
 && echo "${BLENDER_SHA256}  /tmp/blender.tar.xz" | sha256sum -c \
 && tar -xJf /tmp/blender.tar.xz -C /opt \
 && rm /tmp/blender.tar.xz
ENV PATH=/opt/blender-${BLENDER}-linux-x64:$PATH
RUN echo "blender $(blender --version | head -1 | cut -d' ' -f2)" >> /etc/bench/versions
USER node
