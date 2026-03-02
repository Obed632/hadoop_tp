#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

for line in sys.stdin:
    value = line.strip()
    if value:
        try:
            float(value)          # Verifie que c'est bien un nombre
            print "key\t%s" % value  # Cle fixe : tout va vers un seul Reducer
        except ValueError:
            continue              # Ignore les lignes non numeriques
