# The moon CLI. Its launcher downloads the CLI and runtime here, so a run downloads nothing.
# Only the launcher can be pinned: moonomat.com serves the latest runtime only. Its version is recorded below.
FROM agentic3d-base

ARG MOON_LAUNCHER=0.1.0

USER root
RUN npm install -g @moonomat/moon@${MOON_LAUNCHER} && npm cache clean --force
USER node
RUN printf 'moon: "1.0"\ndoc: Warm-up.\nrender:\n    op: Box\n    with:\n        size: [1, 1, 1]\n' > /tmp/warmup.moon \
 && moon run /tmp/warmup.moon \
 && rm -rf /tmp/warmup.moon* ~/.cache/moonomat/results ~/.config/moonomat
USER root
RUN { echo "moon $(su node -c 'moon --version' | cut -d' ' -f2,3) build $(cat /home/node/.cache/moonomat/cli/current)"; \
       echo "moon-launcher ${MOON_LAUNCHER}"; } >> /etc/bench/versions
USER node
