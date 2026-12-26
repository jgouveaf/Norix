FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates nodejs npm && rm -rf /var/lib/apt/lists/*
RUN useradd --uid 10001 --create-home agent
USER agent
WORKDIR /workspace
CMD ["sleep", "infinity"]
