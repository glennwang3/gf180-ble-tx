#!/bin/bash
# runs a command while holding one of three slots (file locks), so at most 3 sign-off simulations run at a time
#   slotrun.sh COMMAND ARGS...
# PRIO=1 (2026-12-05): first in line.  While a PRIO=1 command waits (marker /tmp/so_hiwait.<pid>), other commands do not take
# a free slot.  Markers of processes that no longer exist are removed, so a killed waiter cannot block the queue.
hi=""
if [ "$PRIO" = 1 ]; then hi=/tmp/so_hiwait.$$; touch $hi; trap 'rm -f $hi' EXIT; fi
hiwaiting() {
  local f p
  for f in /tmp/so_hiwait.*; do
    [ -e "$f" ] || continue
    p=${f##*.}
    kill -0 "$p" 2>/dev/null && return 0
    rm -f "$f"
  done
  return 1
}
while :; do
  if [ -n "$hi" ] || ! hiwaiting; then
    for i in 1 2 3; do
      exec 9>/tmp/so_slot$i
      flock -n 9 && { [ -n "$hi" ] && rm -f $hi; "$@"; exit $?; }
    done
  fi
  sleep 5
done
