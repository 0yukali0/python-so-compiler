# This is the template builder Dockerfile.
# The actual Dockerfile is generated dynamically by services/compiler.py
# with the correct Python version and dependency install commands injected.
#
# ARG PYTHON_VERSION is replaced at build time.
ARG PYTHON_VERSION=3.11

FROM python:${PYTHON_VERSION}-slim

RUN apt-get update && apt-get install -y gcc python3-dev --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

RUN pip install cython uv

WORKDIR /project
COPY project/ .

# Dependency installation is injected here by compiler.py
# e.g.: RUN uv sync --no-dev --lock
#       RUN pip install -r requirements.txt

COPY compile.sh /compile.sh
RUN chmod +x /compile.sh
