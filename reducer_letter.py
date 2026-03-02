#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

current_letter = None
current_count = 0

# Reducer pour agreger les comptes par lettre
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
        
    try:
        letter, count = line.split('\t', 1)
        count = int(count)
    except ValueError:
        continue

    # Logique d'agregation (donnees triees)
    if current_letter == letter:
        current_count += count
    else:
        if current_letter:
            print "%s %d" % (current_letter, current_count)
        current_letter = letter
        current_count = count

if current_letter:
    print "%s %d" % (current_letter, current_count)
