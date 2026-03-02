#!/usr/bin/env python
import sys

current_letter = None
current_count = 0

for line in sys.stdin:
    letter, count = line.strip().split('\t')
    count = int(count)

    if current_letter == letter:
        current_count += count
    else:
        if current_letter:
            print "%s\t%d" % (current_letter, current_count)
        current_letter = letter
        current_count = count

if current_letter:
    print "%s\t%d" % (current_letter, current_count)