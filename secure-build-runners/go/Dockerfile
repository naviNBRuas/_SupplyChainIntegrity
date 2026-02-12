FROM golang:1.21-alpine3.19

# Pinned git version
RUN apk add --no-cache git=~2.43

RUN adduser -D -u 1000 builder

COPY scripts/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

USER builder
WORKDIR /workspace
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
