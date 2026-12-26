# The only way out of a run container: an HTTP proxy that allows the hosts in allowlist.txt
FROM debian:trixie-20261218-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends squid=6.13-2+deb13u4 \
 && rm -rf /var/lib/apt/lists/*
COPY squid.conf /etc/squid/squid.conf
COPY allowlist.txt /etc/squid/allowlist.txt
CMD ["squid", "-N", "-f", "/etc/squid/squid.conf"]
