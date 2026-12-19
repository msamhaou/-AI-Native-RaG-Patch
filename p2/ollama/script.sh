#!/bin/bash


echo "Ollama model is ready."

ollama serve&
SERVER_PID=$!

until ollama list >/dev/null 2>&1; do
  sleep 1
done

ollama pull qwen2.5:3b

wait $SERVER_PID