FROM node:20-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
  git=1:2.39.5-0+deb12u3 \
  && rm -rf /var/lib/apt/lists/*

RUN userdel -r node && useradd -m -u 1000 builder

COPY scripts/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

USER builder
WORKDIR /workspace
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]

# Optional: lock npm/yarn versions
# RUN npm install -g npm@10.2.3
