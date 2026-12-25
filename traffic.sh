#!/bin/sh
U=http://localhost:8000
for i in $(seq 1 60); do
  curl -s -o /dev/null -X POST $U/notes -H 'Content-Type: application/json' -d '{"text":"hello"}'
  curl -s -o /dev/null $U/notes
  [ $((i % 10)) = 0 ] && curl -s -o /dev/null $U/notes/999 && curl -s -o /dev/null -X POST $U/notes -H 'Content-Type: application/json' -d '{"text":"crash"}'
  sleep 1
done
