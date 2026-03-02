#!/usr/bin/env python
import sys
import re

for line in sys.stdin:
    words = re.findall(r"[a-zA-Z]+", line)
    for word in words:
        print "%s\t1" % word.lower()