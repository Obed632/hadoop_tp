#!/usr/bin/env python
import sys

local_sum = 0.0
local_sum_sq = 0.0
local_count = 0
local_min = None
local_max = None

for line in sys.stdin:
    line = line.strip()
    if line:
        value = float(line)

        local_sum += value
        local_sum_sq += value * value
        local_count += 1

        if local_min is None or value < local_min:
            local_min = value

        if local_max is None or value > local_max:
            local_max = value

if local_count > 0:
    print "stats\t%s,%s,%s,%s,%s" % (
        local_sum,
        local_sum_sq,
        local_count,
        local_min,
        local_max
    )