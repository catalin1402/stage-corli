import os
import sys

import pathlib
starting_dir = str(pathlib.Path(__file__).parent.resolve())

print("os getcwd is:", os.getcwd())
print("current file dir", starting_dir)

sys.path.insert(1, starting_dir + "/../conv2txt")
sys.path.insert(1, starting_dir + "/../stanza2conllu")
# sys.path.insert(1, starting_dir + "..")
import conversion2txt
import stanza_written2conllu_withconv
import stanza_spoken2conllu_withconv
import conllu2vrt  # <-- nouveau module de conversion VRT

import sys, getopt
import traceback
from pathlib import Path
import tempfile


def printhelp():
    print('RUNSTANZA pour CORLI v2')
    print(
        'runstanza.py <inputfiles ...> -f <format-orig> -d <format-dest> -p <participant> -o <dossier> -t <tempdossier> -c <corpus_id>')
    print('   inputfiles = listes des fichiers a traiter')
    print('                Les fichiers sont convertis en VRT avec extension .vrt')
    print('                Il est possible avec format et participants de produire ou non des fichiers')
    print('                de type CONLLU avec information participants ou non')
    print('   -f format-origine = written spoken')
    print('   -d format-destination = conllu conllu13')
    # print("   -p participant = nom d'un participant à ajouter pour tout le fichier")
    print("   -o dossier = dossier où sont crées les fichiers résultats (sinon même dossier que input)")
    print(
        "   -t tempdossier = dossier où sont générés les fichiers text intermédiaires (sinon effacés après traitement)")
    print("   -c corpus_id = identifiant du corpus pour la balise <corpus id='...'> du VRT (défaut: 'corpus')")
    print("   --keep-conllu = conserver le fichier .conllu intermédiaire (supprimé par défaut)")


def printnotice():
    print(
        'runstanza.py <inputfiles ...> -f <format-orig> -d <format-dest> -p <participant> -o <dossier> -t <tempdossier> -c <corpus_id>')
    print('runstanza.py -h for help')


def runstanza(args):
    format_input = ''
    format_output = 'conllu'
    part = ''
    output = ''
    temp_files = ''
    corpus_id = 'corpus'       # identifiant générique pour le VRT
    keep_conllu = False        # supprimer le .conllu intermédiaire par défaut

    try:
        opts, args = getopt.gnu_getopt(args, "o:p:f:d:c:h",
                                       ["formatorig=", "output=", "part=", "formatdest=",
                                        "tempfiles=", "help", "corpus=", "keep-conllu"])
    except getopt.GetoptError:
        printnotice()
        sys.exit(3)
    if len(args) == 0:
        printnotice()
        sys.exit(3)

    for opt, arg in opts:
        if opt in ("-h", "--help"):
            printhelp()
            sys.exit(2)
        elif opt in ("-p", "--part"):
            part = arg
        elif opt in ("-f", "--formatorig"):
            format_input = arg.lower()
            if format_input != "written" and format_input != "spoken" and format_input != "w" and format_input != "s":
                print('Error: the format has to be written or spoken, not ' + arg)
                sys.exit(2)
            if format_input == 'w':
                format_input = 'written'
            if format_input == 's':
                format_input = 'spoken'
        elif opt in ("-d", "--formatdest"):
            format_output = arg.lower()
            if format_output != "conllu" and format_output != "conllu13" and format_output != "c" and format_output != "13" and format_output != "vrt":
                print('Error: the format has to be vrt, conllu or conllu13, not ' + arg)
                sys.exit(2)
            if format_output == 'c':
                format_output = 'conllu'
            if format_output == '13':
                format_output = 'conllu13'
        elif opt in ("-c", "--corpus"):
            corpus_id = arg
        elif opt == "--keep-conllu":
            keep_conllu = True
        elif opt in ("-o", "--output"):
            output = arg
        elif opt in ("-t", "--tempfiles"):
            temp_files = arg

    if temp_files == '':
        temp_files = './.__tempfiles__'
        print('Fmt input', format_input, 'Fmt output', format_output, 'Tmp files', temp_files, 'Output', output)
    if not os.path.exists(temp_files):
        os.mkdir(temp_files)
    else:
        if os.path.isfile(temp_files):
            print("Temporary dir", temp_files, "exists and is not a directory")
            sys.exit(4)

    text_counter = 0  # compteur pour générer text-1, text-2, ...

    for input_filename in args:
        file_extension = Path(input_filename).suffix
        file_name = Path(input_filename).name
        file_path = Path(input_filename).parent
        file_base = Path(input_filename).stem
        print("FILE", file_extension, file_name, file_path, file_base)

        if format_input == '':
            print("FORMAT INPUT == ''")
            # try to guess written or spoken
            if file_extension == ".txt" or file_extension == ".text":
                format_input = 'written'
            elif file_extension == ".xml":
                # to be improved
                format_input = 'written' # test if spoken to be done
            else:
                format_input = 'spoken'

        # fichier txt intermédiaire (si conversion nécessaire)
        if file_extension != ".txt" and file_extension != ".text":
            output_f_temp = str(temp_files) + '/' + file_base + '.txt'
        else:
            output_f_temp = ''

        # fichier conllu intermédiaire (dans temp ou dans output)
        if output != '':
            conllu_file = output + '/' + file_base + '.conllu'
        else:
            conllu_file = str(file_path) + '/' + file_base + '.conllu'

        # fichier VRT final
        if output != '':
            output_final = output + '/' + file_base + '.vrt'
        else:
            output_final = str(file_path) + '/' + file_base + '.vrt'

        # identifiant de texte générique incrémental
        text_counter += 1
        text_id = f"text-{text_counter}"

        print('Format source', format_input)
        print('Format dest', format_output)
        print('Tempfile', output_f_temp)
        print('CoNLL-U intermédiaire', conllu_file)
        print('VRT output', output_final)
        print('Corpus ID', corpus_id, '/ Text ID', text_id)

        try:
            # produire le conllu
            if format_input == 'written':
                if file_extension == ".txt" or file_extension == ".text":
                    stanza_written2conllu_withconv.run_stanza_written('fr', 'default', input_filename,
                                                                      conllu_file)
                else:
                    conversion2txt.written_tei_to_txt_output(input_filename, output_f_temp)
                    stanza_written2conllu_withconv.run_stanza_written('fr', 'default', output_f_temp,
                                                                      conllu_file)
            else:  # formatoutput == 'spoken':
                if format_output == 'conllu13':
                    p = True
                else:
                    p = False
                if file_extension == ".txt" or file_extension == ".text":
                    stanza_spoken2conllu_withconv.run_stanza_spoken('fr', 'default', input_filename,
                                                                    conllu_file, p)
                else:
                    conversion2txt.transcription_to_txt_output(input_filename, output_f_temp)
                    stanza_spoken2conllu_withconv.run_stanza_spoken('fr', 'default', output_f_temp,
                                                                    conllu_file, p)

            # convertir le conllu en VRT
            conllu2vrt.conllu_to_vrt(
                input_path=conllu_file,
                output_path=output_final,
                corpus_id=corpus_id,
                text_id=text_id,
            )

            # supprimer le .conllu intermédiaire si non demandé
            if not keep_conllu and os.path.exists(conllu_file):
                os.remove(conllu_file)
                print(f"[runstanza] Fichier intermédiaire supprimé: {conllu_file}")

        except KeyError:
            # exc = sys.exception()
            # print("*** print_tb:")
            # traceback.print_tb(exc.__traceback__, limit=1, file=sys.stdout)
            # print("*** print_exception:")
            # traceback.print_exception(exc, limit=2, file=sys.stdout)
            # print("*** print_exc:")
            traceback.print_exc()  # (limit=2, file=sys.stdout)
            print('Probably bad format for input file: ' + input_filename)
            pass
        except KeyboardInterrupt:
            sys.exit(1)
        except Exception as e:
            print('Probably bad input file or general error?')
            print(e)
            traceback.print_exc()
            sys.exit(6)

    sys.exit(0)


if __name__ == "__main__":
    runstanza(sys.argv[1:])
