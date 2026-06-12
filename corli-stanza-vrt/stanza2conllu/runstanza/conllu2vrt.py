"""
conversion d'un fichier conllu en vrt

from conllu2vrt import conllu_to_vrt
conllu_to_vrt(input_path, output_path, corpus_id="corpus", text_id="text-1")
"""

import sys
import re
from pathlib import Path


# métadonnées VRT pour OFC (valeurs génériques/vides)
TEXT_ATTRIBUTS_TEMPLATE = {
    "support": "",
    "genre": "",
    "sphere": "",
    "domaine": "",
    "mode": "",
}


def format_text_attributs(text_id: str, attributs: dict) -> str:
    parts = [f'id="{text_id}"']
    for k, v in attributs.items():
        parts.append(f'{k}="{v}"')
    return " ".join(parts)


def is_comment(line: str) -> bool:
    return line.startswith("#")


def is_empty(line: str) -> bool:
    return line.strip() == ""


def is_multiword(line: str) -> bool:
    # pour les mots décomposés au moment de l'analyse (comme "du" = "de" + "le")
    fields = line.split("\t")
    return bool(re.match(r"^\d+-\d+$", fields[0]))


def is_empty_node(line: str) -> bool:
    # pour les mots sous entendus (représentés par un indice du type 1.1)
    fields = line.split("\t")
    return bool(re.match(r"^\d+\.\d+$", fields[0]))


def parse_conllu(filepath: str):
    """
    Lecture du fichier conllu ligne par ligne
    """
    sentences = []
    current = []
    with open(filepath, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if is_empty(line):
                if current:
                    sentences.append(current)
                    current = []
            elif is_comment(line):
                # keep sentence-level comments
                current.append(("comment", line))
            else:
                fields = line.split("\t")
                if is_multiword(line):
                    current.append(("multiword", fields))
                elif is_empty_node(line):
                    current.append(("empty_node", fields))
                else:
                    current.append(("token", fields))
    if current:
        sentences.append(current)
    return sentences


def token_to_vrt_line(fields: list) -> str:
    """
    Connversion de la liste de champs d'un token en une ligne de type VRT (champs séparés par des tabulations)
    """
    return "\t".join(fields)


def conllu_to_vrt(
    input_path: str,
    output_path: str,
    corpus_id: str = "corpus",
    text_id: str = "text-1",
    text_attributs: dict = None,
):
    """
    Conversion d'un fichier conllu en VRT

    input_path  : chemin vers le fichier d'entrée .conllu
    output_path : chemin vers le fichier de sortie .vrt
    corpus_id   : valeur de <corpus id="...">
    text_id     : valeur de <text id="..."> (e.g. "text-1")
    text_attributs  : dictionnnaire des attributs de métadonnées
    """
    if text_attributs is None:
        text_attributs = dict(TEXT_ATTRIBUTS_TEMPLATE)

    sentences = parse_conllu(input_path)

    with open(output_path, "w", encoding="utf-8") as out:
        out.write(f'<corpus id="{corpus_id}">\n')
        out.write(f'<text {format_text_attributs(text_id, text_attributs)}>\n')

        sent_index = 0
        for sentence in sentences:
            token_rows = [r for r in sentence if r[0] == "token"]
            if not token_rows:
                continue

            sent_index += 1
            sent_id = f"{text_id}.s{sent_index}"
            out.write(f'<s id="{sent_id}">\n')

            token_index = 0
            for row_type, fields in sentence:
                if row_type == "comment":
                    # commentaires conllu en commentaires XML
                    out.write(f"<!-- {fields[1:].strip() if isinstance(fields, str) else fields} -->\n")
                elif row_type == "multiword":
                    out.write(token_to_vrt_line(fields) + "\n")
                elif row_type == "token":
                    token_index += 1
                    word_id = f"{sent_id}.w{token_index}"
                    out.write(token_to_vrt_line(fields) + f"\t{word_id}\n")
                # on ignore les empty_nodes

            out.write("</s>\n")

        out.write("</text>\n")
        out.write("</corpus>\n")

    print(f"[conllu2vrt] Written: {output_path}  ({sent_index} sentence(s))")