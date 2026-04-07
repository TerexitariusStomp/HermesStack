FROM node:23.3.0-slim

ENV NODE_ENV=production
ENV ELIZA_PROJECT_HOME=/app/project

WORKDIR /app

RUN apt-get update \
  && apt-get install -y --no-install-recommends ca-certificates curl git unzip \
  && rm -rf /var/lib/apt/lists/*

RUN npm install -g @elizaos/cli --ignore-scripts

# Eliza CLI invokes bun for project operations.
RUN curl -fsSL https://bun.sh/install | bash
ENV PATH="/root/.bun/bin:${PATH}"

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

EXPOSE 3000

CMD ["/usr/local/bin/entrypoint.sh"]
