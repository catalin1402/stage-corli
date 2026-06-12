import subprocess
from common import DEFAULT_RESOURCES_DIR, DEFAULT_SAXON_VERSION, download_saxon_xsl
from pathlib import Path


def written_tei_to_txt(input_file):
    """
    Converts the XML/TEI file to a TXT file with Saxon and the tei-to-txt XSL stylesheet
    Returns the TXT file

        Args:
            input_file(Path): Path to the written TEI file
        Returns:
            output_file(Path): Path to the TXT file
    """
    output_file = str(input_file) + ".txt"
    written_tei_to_txt_output(input_file, Path(output_file))
    return output_file

def written_tei_to_txt_output(input_file, output_file):
    """
    Converts the XML/TEI file to a TXT file with Saxon and the tei-to-txt XSL stylesheet
    Returns the TXT file

        Args:
            input_file(Path): Path to the written TEI file
            output_file(Path): Path to the TXT file
        Returns:
            true or false
    """
    # checks if input file exists
    try:
        open(input_file)
        if Path(input_file).exists():
            print(f"File '{input_file}' exists.")
    except FileNotFoundError:
        print(f"File '{input_file}' does not exist.")
        return ""

    # checks if the given file is empty
    if check_empty_file(input_file) == True:
        print(f"File '{input_file}' is empty.")
        return ""

    path_saxon = Path(DEFAULT_RESOURCES_DIR, f"Saxon-HE-{DEFAULT_SAXON_VERSION}.jar")
    path_teitotext = Path(DEFAULT_RESOURCES_DIR, "tei-to-text.xsl")

    print("DEFAULT_RESOURCES_DIR", DEFAULT_RESOURCES_DIR)

    # checks if the different files exist
    if Path(path_saxon).exists() and Path(path_teitotext).exists():
        print(f"Saxon-HE-{DEFAULT_SAXON_VERSION}.jar exists. \ntei-to-text.xsl exists.")
    else:
        download_saxon_xsl()
        if not (Path(path_saxon).exists() and Path(path_teitotext).exists()):
            print(f"Saxon-HE-{DEFAULT_SAXON_VERSION}.jar and/or tei-to-text.xsl does not exist. download_saxon_xsl() did not work ")
        # print(f"Saxon-HE-{DEFAULT_SAXON_VERSION}.jar and/or tei-to-text.xsl does not exist. Did you try to run download_saxon_xsl()? ")
        return ""

    # runs command and checks if it works
    try:
        status = run_written_cmd(path_saxon, input_file, path_teitotext, output_file)
        print("Success (written). Code : ", status)
        return True
    except subprocess.CalledProcessError:
        print("Something went wrong during the execution of the command.")
        return False


def run_written_cmd(path_saxon, input_file, path_teitotext, output_file):
    """
    Runs the command that converts written TEI files to TXT by using Saxon and tei-to-txt
    Returns 0 if the command was a success
    """
    cmd = ['java', '-jar', path_saxon, '-s:' + str(input_file), '-xsl:' + str(path_teitotext), '-o:' + str(output_file)]
    # subprocess.run(cmd)
    status = subprocess.check_call(cmd)
    return status


def transcription_to_txt(input_file):
    """
    Converts the transcription file (from spoken) to a TXT file with the teicorpo JAR file
    Returns the TXT file

        Args:
            input_file(Path): Path to a transcription file
        Returns:
            output_file(Path): Path to the TXT file
    """
    # checks if input file exists
    output_file = str(input_file) + ".txt"  # modification : use TXT instead of TEXT
    if transcription_to_txt_output(input_file, Path(output_file)):
        return output_file
    else:
        return ""


def transcription_to_txt_output(input_file, output_file):
    """
    Converts the transcription file (from spoken) to a TXT file with the teicorpo JAR file

        Args:
            input_file(Path): Path to a transcription file
            output_file(Path): Path to the TXT file
        Returns:
            True if ok, False if error
    """
    # checks if input file exists
    import os.path
    if (os.path.isfile(input_file) != True):
        print(f"File '{input_file}' does not exist.")
        return False

    # checks if the given file is empty 
    if check_empty_file(input_file) == True:
        print(f"File '{input_file}' is empty.")
        return False

    path_teicorpo = Path(DEFAULT_RESOURCES_DIR, "teicorpo.jar")

    # checks if the different files exist 
    if Path(path_teicorpo).exists():
        print("teicorpo.jar exists.")
    else:
        print("teicorpo.jar does not exist. Did you try to run download_teicorpo()? ")
        return False

    # runs cmd and checks if the command works
    try:
        status = run_spoken_cmd(path_teicorpo, input_file, output_file)
        print("Success (spoken). Code : ", status)
        return True
    except subprocess.CalledProcessError:
        print("Something went wrong during the execution of the command.")
        return False


def run_spoken_cmd(path_teicorpo, input_file, output_file):
    """
    Runs the command that converts spoken - transcription files to TXT by using teicorpo
    Returns 0 if the command was a success
    """
    cmd = ['java', '-cp', path_teicorpo, 'fr.ortolang.teicorpo.TeiCorpo', input_file, '-o', output_file, '-to', 'text',
           '-n', '1', '-raw', '-tiernames', '-tierxmlid', '-tiertimes']
    # subprocess.run(cmd)
    status = subprocess.check_call(cmd)
    return status


def check_empty_file(input_file):
    """Returns True if the given file is empty, False otherwise"""
    file = Path(input_file)
    is_empty = file.stat().st_size == 0
    return is_empty
