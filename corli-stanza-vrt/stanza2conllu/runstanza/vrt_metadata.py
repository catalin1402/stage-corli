import os
import sys
import pathlib
import traceback
import argparse
from pathlib import Path
from lxml import etree

starting_dir = str(pathlib.Path(__file__).parent.resolve())
sys.path.insert(1, starting_dir + "/../conv2txt")
sys.path.insert(1, starting_dir + "/../stanza2conllu")

import conversion2txt
import stanza_written2conllu_withconv
import stanza_spoken2conllu_withconv
import conllu2vrt

def extract_metadata_from_tei(xml_path: str) -> dict:
    """
    Lit un fichier XML (TEI) et extrait les métadonnées avec XPath.
    """
    metadata = {
        "support": "",
        "genre": "",
        "sphere": "",
        "domaine": "",
        "mode": "",
    }
    
    try:
        tree = etree.parse(xml_path)
        root = tree.getroot()

        # Support : <term type="support">
        support = tree.xpath("//profileDesc/textClass/keywords/term[@type='support']/text()")
        if support:
            metadata["support"] = support[0].strip()

        # Mode : <term type="mode">
        mode = tree.xpath("//profileDesc/textDesc/channel/@mode")
        if mode:
            m = mode[0]
            if m in ["s", "oral"]:
                metadata["mode"] = "oral"
            elif m in ["w", "écrit"]:
                metadata["mode"] = "écrit"

        # Domaine : <term type="domain">
        domaine = tree.xpath("//profileDesc/textClass/keywords/term[@type='domain']/text()")
        if domaine:
            metadata["domaine"] = domaine[0].strip()

        # Genre : <term type="genre">
        genre = tree.xpath("//profileDesc/textClass/keywords/term[@type='genre']/text()")
        if genre:
            metadata["genre"] = genre[0].strip()

        # Sphère : <term type="sphere">
        sphere = tree.xpath("//profileDesc/textClass/keywords/term[@type='sphere']/text()")
        if sphere:
            metadata["sphere"] = sphere[0].strip()

    except etree.XMLSyntaxError:
        print(f"XML mal formé ignoré lors de l'extraction des métadonnées : {Path(xml_path).name}")
    except Exception as e:
        print(f"Erreur lors de l'extraction des métadonnées pour {Path(xml_path).name}: {e}")
        
    return metadata


def process_corpus_batch(root_folder: str, temp_files_dir: str, output_dir: str):
    root = Path(root_folder)
    out_root = Path(output_dir)
    
    # création des dossiers principaux de sortie et temporaire
    out_root.mkdir(parents=True, exist_ok=True)
    if not os.path.exists(temp_files_dir):
        os.mkdir(temp_files_dir)

    # parcourt les dossiers de chaque corpus
    for corpus_dir in root.iterdir():
        if not corpus_dir.is_dir():
            continue
            
        corpus_name = corpus_dir.name
        
        # création du sous-dossier de sortie spécifique pour CE corpus
        corpus_out_dir = out_root / corpus_name
        corpus_out_dir.mkdir(parents=True, exist_ok=True)

        # recherche de tous les fichiers xml bruts
        fichiers_bruts = list(corpus_dir.rglob("*.xml"))
        
        if not fichiers_bruts:
            print(f"  -> Aucun fichier .xml trouvé dans {corpus_name}.")
            continue

        print(f"\nDébut du traitement du corpus : '{corpus_name}'")

        for i, input_file in enumerate(fichiers_bruts, 1):
            if input_file.name.startswith("."):
                continue
            input_filename = str(input_file)
            file_base = input_file.stem
            
            print(f"Traitement de {input_file.name}...")
            
            # extraction métadonnnées
            text_attributs = extract_metadata_from_tei(input_filename)
            
            # déduction du format (written vs spoken)
            format_input = "spoken" if "oral" in text_attributs.get("mode", "") else "written"
            
            # définition des chemins de sortie
            output_f_temp = f"{temp_files_dir}/{file_base}_{corpus_name}_temp.txt"
            conllu_file = str(input_file.with_suffix('.conllu'))
            output_final = str(corpus_out_dir / f"{file_base}.vrt")
            text_id = f"text-{i}"
            
            try:
                # conversion conllu
                if format_input == 'written':
                    conversion2txt.written_tei_to_txt_output(input_filename, output_f_temp)
                    stanza_written2conllu_withconv.run_stanza_written('fr', 'default', output_f_temp, conllu_file)
                else: # spoken
                    p = False 
                    conversion2txt.transcription_to_txt_output(input_filename, output_f_temp)
                    stanza_spoken2conllu_withconv.run_stanza_spoken('fr', 'default', output_f_temp, conllu_file, p)

                # conversion vrt + métadonnées
                if os.path.exists(conllu_file):
                    conllu2vrt.conllu_to_vrt(
                        input_path=conllu_file,
                        output_path=output_final,
                        corpus_id=corpus_name,
                        text_id=text_id,
                        text_attributs=text_attributs
                    )
                    
                    # nettoyage
                    os.remove(conllu_file)
                    if os.path.exists(output_f_temp):
                        os.remove(output_f_temp)
                else:
                    print(f"Échec: Le fichier {Path(conllu_file).name} n'a pas été généré")

            except Exception as e:
                print(f"Erreur inattendue sur {input_file.name}: {e}")
                traceback.print_exc()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Traitement : XML -> Conllu -> VRT avec métadonnées")
    parser.add_argument("dossier_principal", help="Le chemin vers le dossier principal contenant les corpus.")
    parser.add_argument("dossier_sortie", help="Dossier final où seront créés les dossiers des corpus VRT.")
    parser.add_argument("--temp", default="./.__tempfiles__", help="Dossier pour les fichiers textes intermédiaires.")
    
    args = parser.parse_args()
    
    print(f"Lancement du pipeline dans {args.dossier_principal}...")
    process_corpus_batch(args.dossier_principal, args.temp, args.dossier_sortie)
    print("\nTous les corpus ont été traités")