#!/bin/bash
# Pad-to-pad part 2 queue (user 2026-12-04): RF windows on part 1's DAC_M as soon as part 1's checkpoints cover them.
#   window 1: bits 0..9 (preamble + first access-address bits)     starts when part 1 passes ~141 us
#   window 2: bits 118..127 (end of the CRC, the packet's last bits) starts when part 1 is complete
# then p2p_check.py on the finished part 1 (all 1024 codes, all 128 bits from DAC_M, CRC).   bash p2p_queue.sh PART1_TAG
cd /foss/designs/pll_compact/sim/signoff
P=$1
wait_ready() {   # $1 window tag, $2 first bit, $3 bits
  until DRY=1 python3 p2p_rf.py $P $1 $2 $3 > /dev/null 2>&1; do
    pgrep -f "p2p_dig.py $P " > /dev/null || [ -f p2p/$P/p2p.raw ] || { echo "$(date +%T) part 1 is not running"; return 1; }
    sleep 600
  done
}
( wait_ready rfw1_$P 0 10 && echo "$(date +%T) window 1 start" && ./slotrun.sh python3 p2p_rf.py $P rfw1_$P 0 10 > p2p/$P/rfw1.log 2>&1
  echo "$(date +%T) window 1 done: $(grep -E '"bits_wrong"|"bits_rx"' p2p/$P/rfw1.log | tr -d ' \n')" ) &
( until [ -f p2p/$P/p2p.raw ]; do pgrep -f "p2p_dig.py $P " > /dev/null || { echo "$(date +%T) part 1 stopped without p2p.raw"; exit 1; }; sleep 600; done
  echo "$(date +%T) part 1 done"; python3 p2p_check.py $P > p2p/$P/check.log 2>&1
  echo "$(date +%T) check: $(grep -E '"codes_wrong"|"bits_wrong"|"crc_ok"|"index"|"pass"' p2p/$P/check.log | tr -d ' \n')"
  echo "$(date +%T) window 2 start"; ./slotrun.sh python3 p2p_rf.py $P rfw2_$P 118 10 > p2p/$P/rfw2.log 2>&1
  echo "$(date +%T) window 2 done: $(grep -E '"bits_wrong"|"bits_rx"' p2p/$P/rfw2.log | tr -d ' \n')" ) &
wait
echo P2PQUEUEDONE
