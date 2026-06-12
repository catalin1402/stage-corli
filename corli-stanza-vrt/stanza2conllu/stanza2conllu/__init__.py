#!/usr/bin/env python
# -*- coding: utf-8 -*-
 
"""
    Annotate TXT or TEXT files with Stanza and creates annotated CoNLL-U files 
    13 columns for spoken input files
    10 columns for written input files
"""

__version__ = "0.1.0"

from stanza2conllu.stanza_pipeline import stanza_pipe
from stanza2conllu.stanza_spoken2conllu_withconv import *
from stanza2conllu.stanza_written2conllu_withconv import *
