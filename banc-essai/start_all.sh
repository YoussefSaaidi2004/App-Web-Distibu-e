#!/bin/bash
cd /home/claude/work
rm -f logs/*; mkdir -p logs
M=/home/claude/work/out/codeSource_correctionProsit/backend/microservices
setsid nohup python3 harness/fake_eureka.py > logs/registry.log 2>&1 < /dev/null &
sleep 1
(cd $M/meeting && PORT=8083 setsid nohup node src/server.js > /home/claude/work/logs/meeting-8083.log 2>&1 < /dev/null &)
(cd $M/meeting && PORT=8093 setsid nohup node src/server.js > /home/claude/work/logs/meeting-8093.log 2>&1 < /dev/null &)
(cd $M/notification && PORT=8084 setsid nohup python3 -m app.main > /home/claude/work/logs/notification-8084.log 2>&1 < /dev/null &)
(cd $M/notification && PORT=8094 setsid nohup python3 -m app.main > /home/claude/work/logs/notification-8094.log 2>&1 < /dev/null &)
