# Base of every run image: Node, Python 3 with NumPy and Pillow, Google Chrome, Claude Code
FROM node:22.24.0-trixie-slim

# Google removes old Chrome versions from its download pool. Then the build takes the current stable one and says so.
# The version used is recorded below.
ARG CHROME=159.0.8154.112
ARG CLAUDE_CODE=2.1.354
ARG NUMPY=2.5.5
ARG PILLOW=13.0.0

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl procps python3 python3-pip xz-utils \
 && { curl -fsSLo /tmp/chrome.deb https://dl.google.com/linux/chrome/deb/pool/main/g/google-chrome-stable/google-chrome-stable_${CHROME}-1_amd64.deb \
      || { echo "Chrome ${CHROME} is no longer available, installing the current stable version" >&2 \
           && curl -fsSLo /tmp/chrome.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb; }; } \
 && apt-get install -y --no-install-recommends /tmp/chrome.deb \
 && rm -rf /tmp/chrome.deb /var/lib/apt/lists/*

# pip installs into the system Python, as on a personal machine
ENV PIP_BREAK_SYSTEM_PACKAGES=1
RUN pip install --no-cache-dir numpy==${NUMPY} pillow==${PILLOW} \
 && npm install -g @anthropic-ai/claude-code@${CLAUDE_CODE} \
 && npm cache clean --force

# No telemetry, error reports or auto-updates from Claude Code
ENV CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
    ENABLE_CLAUDEAI_MCP_SERVERS=false

# Versions recorded with each run
RUN mkdir -p /etc/bench && { \
      echo "node $(node --version)"; \
      echo "python $(python3 -c 'import platform; print(platform.python_version())')"; \
      echo "numpy ${NUMPY}"; echo "pillow ${PILLOW}"; \
      echo "chrome $(google-chrome --version | grep -o '[0-9][0-9.]*')"; \
      echo "claude-code $(claude --version | cut -d' ' -f1)"; \
    } > /etc/bench/versions

RUN mkdir /work && chown node:node /work
USER node
WORKDIR /work
