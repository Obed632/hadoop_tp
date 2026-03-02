#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import re

# Mapper pour compter les mots par leur premiere lettre
for line in sys.stdin:
    # Nettoyage de la ligne et extraction des mots
    words = re.findall(r'\b[a-zA-Z]\w*\b', line)
    
    for word in words:
        if word:
            # On recupere la premiere lettre
            first_letter = word[0]
            # On emet la lettre et le compteur 1
            print "%s\t1" % first_letter
