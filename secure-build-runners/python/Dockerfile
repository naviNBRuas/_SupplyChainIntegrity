FROM python:3.11-slim-bookworm

# Pinned toolchain
RUN apt-get update && apt-get install -y --no-install-recommends \
  build-essential=12.9 \
  git=1:2.39.5-0+deb12u3 \
  && rm -rf /var/lib/apt/lists/*

# Non-root user
RUN useradd -m -u 1000 builder

COPY scripts/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

USER builder
WORKDIR /workspace
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]

# Optional: pip pinning example
# COPY requirements.txt /tmp/requirements.txt
# RUN pip install --no-cache-dir -r /tmp/requirements.txt
