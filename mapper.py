#!/usr/bin/env python
import sys
import re

for line in sys.stdin:
    words = re.findall(r'\b\w+\b', line)
    for word in words:
        first_letter = word[0]
        if first_letter.isalpha():   # <-- FILTRE IMPORTANT
            print "%s\t1" % first_letter