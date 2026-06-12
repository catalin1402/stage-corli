import os
import sys
sys.path.insert(1,os.getcwd() + "/../../conv2txt")
sys.path.insert(1, os.getcwd() + "/..")
import conv2txt
import stanza2conllu

def runstanza_eslo(basename):
    conv2txt.conversion2txt.transcription_to_txt_output("../../eslo/tei_corpo_ok/" + basename + ".tei_corpo.xml", 
        "../../eslo/txt/" + basename + ".txt")
    stanza2conllu.stanza_spoken2conllu_withconv.run_stanza_spoken('fr', 'default', 
        '../../eslo/txt/' + basename + '.txt', '../../eslo/conllu/' + basename + '.conllu', False)

if __name__ == "__main__":
    runstanza_eslo(sys.argv[1])
