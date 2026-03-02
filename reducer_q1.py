#!/usr/bin/env python
import sys

QUERY = sys.argv[1]

if QUERY == "Q1":
    current_month = None
    current_count = 0

    for line in sys.stdin:
        month, count = line.strip().split("\t")
        count = int(count)

        if current_month == month:
            current_count += count
        else:
            if current_month is not None:
                print "%s\t%d" % (current_month, current_count)
            current_month = month
            current_count = count

    if current_month is not None:
        print "%s\t%d" % (current_month, current_count)


elif QUERY == "Q2":
    for line in sys.stdin:
        print line.strip().split("\t")[1]


elif QUERY in ["Q3", "Q4"]:
    current_id = None
    name = None
    totals = []

    for line in sys.stdin:
        key, value = line.strip().split("\t")
        tag, data = value.split(",", 1)

        if current_id != key:
            if current_id is not None and name is not None:
                if QUERY == "Q3":
                    for total in totals:
                        print "%s\t%s" % (name, total)

                elif QUERY == "Q4":
                    if len(totals) > 0:
                        avg = sum(map(float, totals)) / float(len(totals))
                        print "%s\t%.2f" % (name, avg)

            current_id = key
            name = None
            totals = []

        if tag == "C":
            name = data
        elif tag == "O":
            totals.append(data)

    if current_id is not None and name is not None:
        if QUERY == "Q3":
            for total in totals:
                print "%s\t%s" % (name, total)

        elif QUERY == "Q4":
            if len(totals) > 0:
                avg = sum(map(float, totals)) / float(len(totals))
                print "%s\t%.2f" % (name, avg)