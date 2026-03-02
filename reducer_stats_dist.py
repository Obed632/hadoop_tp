#!/usr/bin/env python
import sys
import math

total_sum = 0.0
total_sum_sq = 0.0
total_count = 0
global_min = None
global_max = None

for line in sys.stdin:
    key, values = line.strip().split("\t")
    s, s_sq, count, min_val, max_val = values.split(",")

    s = float(s)
    s_sq = float(s_sq)
    count = int(count)
    min_val = float(min_val)
    max_val = float(max_val)

    total_sum += s
    total_sum_sq += s_sq
    total_count += count

    if global_min is None or min_val < global_min:
        global_min = min_val

    if global_max is None or max_val > global_max:
        global_max = max_val

if total_count == 0:
    sys.exit(0)

mean = total_sum / float(total_count)

variance = (total_sum_sq / float(total_count)) - (mean * mean)
std_dev = math.sqrt(variance)

print "Moyenne: %.2f" % mean
print "Ecart-type: %.2f" % std_dev
print "Minimum: %.2f" % global_min
print "Maximum: %.2f" % global_max