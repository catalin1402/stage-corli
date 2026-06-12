# -*- coding: utf-8 -*-
"""
Date : avril 2021
Auteure : Johana Libman
Librairies : stanza, getopt
Sources :
    - https://stanfordnlp.github.io/stanza/
    - https://docs.python.org/fr/3/library/getopt.html
    - https://python.developpez.com/cours/DiveIntoPython/php/frdiveintopython/scripts_and_streams/command_line_arguments.php
    - https://docs.python.org/fr/3/library/subprocess.html
Annotation avec stanza de fichiers de l'oral convertis au préalable vers TXT,
vers un format conllu en 13 colonnes inspiré des travaux d'ORFEO

Usage:

    >>> from stanza2conllu import run_stanza_spoken
    >>> run_stanza_spoken(lang, pack, input_file, output_file)
"""

import getopt
import sys
from pathlib import Path
from stanza_pipeline import stanza_pipe
from stanza.utils.conll import CoNLL

__all__ = ['run_stanza_spoken']

def float_or_none(value):
    try:
        # Return true if float
        return float(value)
    except ValueError:
        # Return False if Error
        return 'none'
   
def print_conll(conll, start, end, speaker, senttext, xmlid, g):
    # ecrire le resultat dans un fichier conllu et ajouter les informations manquantes : 
    # colonnes 11, 12 et 13
    fstart = float_or_none(start)
    fend = float_or_none(end)
    if fstart == 'none' or fend == 'none':
        for sentence in conll :
            g.write(f"# sent_id = {speaker} {xmlid}\n")
            g.write(f"# text = {senttext}\n")
            # g.write("".join(["\t". for sent in sentence])+"\n")
            for sent in sentence:
                p = "\t".join([e for e in sent]) + "\t"  + 'none' + "\t" + 'none' + "\t" + speaker + "\n"
                g.write(p)
            g.write(f"\n")
            return
    total = fend - fstart
    nbsteps = 0
    for sentence in conll :
        for sent in sentence:
            nbsteps = nbsteps + 1
    if nbsteps >= 1:
        step = total / nbsteps
    else:
        step = total
    for sentence in conll :
        g.write(f"# sent_id = {speaker} {xmlid}\n")
        g.write(f"# text = {senttext}\n")
        # g.write("".join(["\t". for sent in sentence])+"\n")
        for sent in sentence:
            p = "\t".join([e for e in sent]) + "\t"  + str(fstart) + "\t" + str(fstart + step) + "\t" + speaker + "\n"
            g.write(p)
            fstart = fstart + step
        g.write(f"\n")

def print_conll_empty_line(g):
    print("Empty line")

def print_conll_speaker_only(speaker, g):
    print("Speaker only:", speaker)

def print_incomplete(start, end, speaker, xmlid, g):
    print("Incomplete line:", speaker, xmlid, start, end)

def run_stanza_spoken(lang, pack, input_file, output_file, info_speaker = True):
    """Annotate a TXT or TEXT spoken file with stanza and 
    create a 13 columns CoNLL-U file.
    
        Args:
            lang (str): Language of the input file
            pack (str): Stanza language model, "default" as default model
            input_file (Path): Path to the TXT or TEXT input file
            output_file (Path): Path to the output file in CoNLL-U format
    """
    with open(input_file, "r", encoding="utf-8") as f,\
        open(output_file, "w", encoding="utf-8") as g :
        # call pipeline with the correct model
        nlp = stanza_pipe(lang, pack)
        for line in f.readlines():
            words = line.split()
            # define speaker and xmlid and start and end
            if len(words) > 1:
                speaker = words[0]
            else:
                print_conll_empty_line(g)
                continue
            if len(words) > 2:
                xmlid = words[1]
            else:
                print_conll_speaker_only(speaker, g)
                continue
            if len(words) > 3:
                start = words[2]
            else:
                start = 'none'
                end = 'none'
                print_incomplete(start, end, speaker, xmlid, g)
                continue
            if len(words) > 4:
                end = words[3]
            else:
                end = 'none'
                print_incomplete(start, end, speaker, xmlid, g)
                continue
            senttext = " ".join(words[4:])
            if senttext.strip() == "":
                print_incomplete(start, end, speaker, xmlid, g)
                continue
            # create an annotated Document Object for each line of the document 
            doc = nlp(senttext)
            # convert Document into Python Object
            dicts = doc.to_dict()
            # convert Python Object into CoNLL
            conll = CoNLL.convert_dict(dicts)
            print_conll(conll, start, end, speaker, senttext, xmlid, g)

def usage():
    print("-p, --package:\tStanza language model, 'default' to run default "\
          "language model.\n"\
        "-l, --lang:\tLanguage of the input file.\n"\
        "-i, --input:\tPath to the TXT or TEXT input file.\n"\
        "-o, --output:\tPath to the output file in CoNLL-U format.")

def main(argv):
    package = "default"
    lang = "fr"
    input_file = None
    output_file = None
    if len(argv) < 2 :
        usage()
        sys.exit(2)
    try:
        opts, args = getopt.getopt(argv, "hl:p:i:o:", ["help", "lang=", 
                                                      "package=","input=", 
                                                      "output="])
    except getopt.GetoptError:
        usage()
        sys.exit(2)
    for opt, arg in opts:
        if opt in ("-h", "--help"):
            usage()
            sys.exit()
        elif opt in ("-p", "--package"):
            package = arg
        elif opt in ("-l", "--lang"):
            lang = arg
        elif opt in ("-i", "--input"):
            input_file = arg
            if Path(input_file).suffix not in [".txt", ".text"] :
                print("Unsupported media type")
                usage()
                sys.exit(2)
        elif opt in ("-o", "--output"):
            output_file = arg
    run_stanza_spoken(lang, package, input_file, output_file)

if __name__ == "__main__":
    main(sys.argv[1:])
