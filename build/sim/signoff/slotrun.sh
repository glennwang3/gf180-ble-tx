#!/bin/bash
# runs a command while holding one of three slots (file locks), so at most 3 sign-off simulations run at a time
#   slotrun.sh COMMAND ARGS...
while :; do
  for i in 1 2 3; do
    exec 9>/tmp/so_slot$i
    flock -n 9 && { "$@"; exit $?; }
  done
  sleep 5
done
