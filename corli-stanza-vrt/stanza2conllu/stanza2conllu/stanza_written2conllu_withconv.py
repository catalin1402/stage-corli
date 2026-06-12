# -*- coding: utf-8 -*-
"""
Date : avril 2021
Auteure : Johana Libman
Librairies : stanza, getopt
Sources :
    - https://stanfordnlp.github.io/stanza/
    - https://docs.python.org/fr/3/library/getopt.html
    - https://python.developpez.com/cours/DiveIntoPython/php/frdiveintopython/scripts_and_streams/command_line_arguments.php
Annotation de fichiers de l'écrit .txt ou .text avec stanza vers le format de sortie .conllu

Usage:

    >>> from stanza2conllu import run_stanza_written
    >>> run_stanza_written(lang, pack, input_file, output_file)
"""

import getopt
import sys
from pathlib import Path
from stanza_pipeline import stanza_pipe
from stanza.utils.conll import CoNLL

__all__ = ['run_stanza_written']

def run_stanza_written(lang, pack, input_file, output_file):
    """Annotate a TXT or TEXT written file with stanza and 
    create a 10 columns CoNLL-U file.
    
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
        # create a stanza document objet of the input file
        doc = nlp(f.read())
        # convert the document into a python object
        dicts = doc.to_dict()
        # convert python object into CoNLL
        conll = CoNLL.convert_dict(dicts)
        nb = 0
        # write the results of the annotation into the CoNLL-U output file 
        for sentence in conll :
            g.write(f"#sent_id = {nb+1}"+"\n")
            g.write("#text = "+[" ".join(sentence.text.split()) 
                    for sentence in doc.sentences][nb]+"\n")
            nb += 1
            for s in sentence :
                g.write("\t".join([e for e in s])+'\n')
            g.write("\n")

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
    run_stanza_written(lang, package, input_file, output_file)

if __name__ == "__main__":
    main(sys.argv[1:])
