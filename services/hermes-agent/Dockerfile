FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    curl \
    git \
    ca-certificates \
    gnupg \
    && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && npm install -g openclaw@2026.4.2 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir git+https://github.com/NousResearch/hermes-agent.git \
    && pip install --no-cache-dir mcp fastmcp httpx

RUN mkdir -p /opt/data /opt/tools /workspace

ENV HERMES_HOME=/opt/data
ENV PATH="/usr/local/bin:$PATH"

ENTRYPOINT ["hermes"]
CMD ["gateway", "start"]
