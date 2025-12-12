#!/bin/sh

# Entrypoint for Super Prompt Docker container

# The server can be configured using environment variables.  See README.
exec uvicorn api.main:app --host 0.0.0.0 --port 8000