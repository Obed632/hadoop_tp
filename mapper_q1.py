#!/usr/bin/env python
import sys

QUERY = sys.argv[1]

for line in sys.stdin:
    parts = line.strip().split(",")

    if QUERY == "Q1":
        if len(parts) == 3:
            date = parts[1]
            # Gestion des deux formats : JJ/MM/AAAA ou AAAA-MM-JJ
            if "/" in date:
                date_parts = date.split("/")
                month = date_parts[1]          # Format JJ/MM/AAAA -> index 1
            elif "-" in date:
                date_parts = date.split("-")
                month = date_parts[1]          # Format AAAA-MM-JJ -> index 1
            else:
                continue                       # Format inconnu, on ignore
            print "%s\t1" % month

    elif QUERY == "Q2":
        if len(parts) == 3:
            name = parts[2]
            print "%s\t%s" % (name, line.strip())

    elif QUERY in ["Q3", "Q4"]:
        if len(parts) == 3:
            print "%s\tC,%s" % (parts[0], parts[2])
        elif len(parts) == 2:
            print "%s\tO,%s" % (parts[0], parts[1])