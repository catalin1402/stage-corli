# -*- coding: utf-8 -*-

import stanza

__all__ = ['stanza_pipe']

langpack = {}
def stanza_pipe(lang, pack):
    if (lang in langpack):
        return langpack[lang]
    print("will download and prepare pipeline" + pack)
    # download language package if necessary (gsd, partut, sequoia, spoken)
    stanza.download(lang, package=pack) 
    nlp = stanza.Pipeline(lang, use_gpu=False, package=pack, processors='tokenize,mwt,pos,lemma,depparse')
    print('Pipeline ok.')
    langpack[lang] = nlp
    return nlp
