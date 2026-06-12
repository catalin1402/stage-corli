from pathlib import Path
import os
import urllib.request
from lxml import etree

HOME_DIR = str(Path.home())
# source : https://github.com/stanfordnlp/stanza/tree/main/stanza/resources
DEFAULT_RESOURCES_DIR = os.getenv(
'CONV2TXT_RESOURCES_DIR',
Path(HOME_DIR, 'conv2txt_resources')
)
DEFAULT_SAXON_VERSION = "10.5"
DEFAULT_TEICORPO_VERSION = "1.4.38"
DEFAULT_TEICORPO_BASEURL = os.getenv(
'TEICORPO_BASEURL',
"https://maven.ortolang.fr"
)

def download_teicorpo():
    '''
    Downloads the JAR file teicorpo.jar needed to convert transcription files to TXT
    Saves the JAR file in the 'conv2txt_resources' directory
    '''
    
    # URL to JAR
    url_teicorpo = f"{DEFAULT_TEICORPO_BASEURL}/content/repositories/releases/teicorpo/teicorpo/{DEFAULT_TEICORPO_VERSION}/teicorpo-{DEFAULT_TEICORPO_VERSION}.jar"
    print("Access " + url_teicorpo)

    # creates the resources directory
    os.makedirs(DEFAULT_RESOURCES_DIR, exist_ok=True)
    # downloads the JAR file from its URL
    try:
        urllib.request.urlretrieve(url_teicorpo, Path(DEFAULT_RESOURCES_DIR, "teicorpo.jar"))
    except BaseException:
        print("Oops! Could not access " + url_teicorpo)
        print("Use previous file: " + str(DEFAULT_RESOURCES_DIR))

def download_saxon_xsl():
    '''
    Downloads the resources needed to convert written TEI to TXT :
    Saxon, the stylesheet tei-to-text.xsl, functions.xsl
    Saves the files in the 'conv2txt_resources' directory
    '''
    # URL to JAR and XSL files
    url_saxon = f"https://repo1.maven.org/maven2/net/sf/saxon/Saxon-HE/{DEFAULT_SAXON_VERSION}/Saxon-HE-{DEFAULT_SAXON_VERSION}.jar"
    url_teitotext = "https://raw.githubusercontent.com/TEIC/Stylesheets/dev/txt/tei-to-text.xsl"
    url_functions = "https://raw.githubusercontent.com/TEIC/Stylesheets/dev/common/functions.xsl"
    # creates the resources directory
    os.makedirs(DEFAULT_RESOURCES_DIR, exist_ok=True)

    # downloads the Saxon JAR file
    urllib.request.urlretrieve(url_saxon, Path(DEFAULT_RESOURCES_DIR, f"Saxon-HE-{DEFAULT_SAXON_VERSION}.jar"))

    # downloads the XSL stylesheet and file
    urllib.request.urlretrieve(url_teitotext, Path(DEFAULT_RESOURCES_DIR, "tei-to-text.xsl"))
    urllib.request.urlretrieve(url_functions, Path(DEFAULT_RESOURCES_DIR, "functions.xsl"))
    replace_functions_path(Path(DEFAULT_RESOURCES_DIR, "tei-to-text.xsl"))

def replace_functions_path(xsl_stylesheet) :
    '''
    Corrects the path to the XSL file 'functions' in the tei-to-text stylesheet

        Args:
            xsl_stylesheet(Path): Path to the XSL Stylesheet

    '''
    with open(xsl_stylesheet, "r", encoding="utf-8") as xsl :
        xsl_lines = xsl.readlines()
        content = []
        for l in xsl_lines :
            if '<xsl:import href="../common/functions.xsl"/>' in l :
                l = l.replace('<xsl:import href="../common/functions.xsl"/>', '<xsl:import href="functions.xsl"/>')
                content.append(l)
            else :
                content.append(l)
    with open(xsl_stylesheet, "w", encoding="utf-8") as target_file :
        for line in content :
            target_file.write(line)

def check_tei_type(input_filename):
    '''
    Checks if the TEI file's type is written TEI or spoken TEI - transcription of speech
    Uses the LXML package
    Returns a boolean

        Args:
            input_filename(Path): Path to the XML-TEI file
        Returns:
            string: "text", "XML", "TEI", "spoken" : XML == not TEI, spoken == TEI spoken, TEI == all TEI but not spoken
    '''
    with open(input_filename, "r", encoding="utf-8", errors='ignore') as f :
        # parse file
        parser = etree.XMLParser(recover=True)
        print(parser)
        parsed_file = etree.parse(f, parser=parser)
        tree = etree.tostring(parsed_file)

        # 'remove namespace and prefix...', source :
        # https://stackoverflow.com/questions/18159221/remove-namespace-and-prefix-from-xml-in-python-using-lxml
        root = etree.fromstring(tree, parser=parser)
        print("ROOT" + str(etree.QName(root)))
        for element in root.getiterator():
            if not (
                isinstance(element, etree._Comment)
                or isinstance(element, etree._ProcessingInstruction)
            ):
                element.tag = etree.QName(element).localname
        etree.cleanup_namespaces(root)

        # choose the teiHeader node to search for tags instead of the entire XML file
        tei_header = root.find('teiHeader')
        print("HEADER: " + str(tei_header))
        if (tei_header == None):
            return "XML"

        tree = etree.tostring(tei_header).decode()

        # incremental event parsing
        event_types = ("start", "end")
        # search for tag <recordingStmt>
        parser = etree.XMLPullParser(event_types, tag="recordingStmt")
        parser.feed(tree)

        # call search_tag function for recordingStmt
        has_recordingStmt = search_tag(parser)

        if has_recordingStmt  :
            print("FOUND Spoken")
            return "spoken"

        print("FOUND TEI")
        return "TEI"
        # search for tag <scriptStmt>
        # parser = etree.XMLPullParser(event_types, tag="scriptStmt")
        # parser.feed(tree)

        # # call search_tag function for scriptStmt
        # has_scriptStmt = search_tag(parser)
        # if has_scriptStmt :
        #     return has_scriptStmt
        # else :
        #     return False

def search_tag(parser):
    "Returns a boolean : True if the given tag is in the XML node, False otherwise"
    for action, element in parser.read_events():
        if element.tag :
            return True
    return False
