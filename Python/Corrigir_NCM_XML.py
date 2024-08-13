from lxml import etree
import os

# Define the XML namespace
NAMESPACE = 'http://www.portalfiscal.inf.br/nfe'
NSMAP = {'nfe': NAMESPACE}

# Function to modify the NCM tag based on the xProd tag content
def modify_ncm_based_on_xprod(xml_file):
    # Parse the XML file with lxml
    parser = etree.XMLParser(remove_blank_text=True)
    tree = etree.parse(xml_file, parser)
    root = tree.getroot()

    # Iterate over each 'prod' element within the 'det' elements
    for prod in root.xpath('.//nfe:det/nfe:prod', namespaces=NSMAP):
        xProd = prod.find('nfe:xProd', namespaces=NSMAP)
        ncm = prod.find('nfe:NCM', namespaces=NSMAP)

        if xProd is not None and xProd.text is not None and ncm is not None:
            # Modify the NCM based on different xProd contents
            if 'PEITO' in xProd.text and ncm.text == '02071400':
                ncm.text = '02071411'  # New NCM code for PEITO
            if 'COXA' in xProd.text and ncm.text == '02071400':
                ncm.text = '02071412'  # New NCM code for COXA
            if 'ASA' in xProd.text and ncm.text == '02071400':
                ncm.text = '02071413'  # New NCM code for ASA
            if 'FIGADO' in xProd.text and ncm.text == '02071400':
                ncm.text = '02071431'  # New NCM code for FIGADO
            if 'MOELA' in xProd.text and ncm.text == '02071400':
                ncm.text = '02071432'  # New NCM code for MOELA
            if 'CORACAO' in xProd.text and ncm.text == '02071400':
                ncm.text = '02071433'  # New NCM code for CORACAO
            elif ncm.text == '02071400':
                ncm.text = '02071419'

    # Write the modified XML back to a file, preserving namespaces
    output_file = os.path.splitext(xml_file)[0] + '_modified.xml'
    tree.write(output_file, encoding='utf-8', xml_declaration=True, pretty_print=True)

# Function to process all XML files in a given directory
def process_xml_files_in_directory(directory):
    # List all XML files in the directory
    xml_files = [os.path.join(directory, f) for f in os.listdir(directory) if f.endswith('.xml')]

    # Process each XML file
    for xml_file in xml_files:
        print(f"Processing file: {xml_file}")
        modify_ncm_based_on_xprod(xml_file)
        print(f"Modification complete for {xml_file}. Check the modified file.")

xml_directory = 'test\\202408'  # Update this path to your folder
      
currentpath = os.path.dirname(os.path.abspath(__file__))
folderpath = os.path.join(currentpath, xml_directory)

# Process all the XML files in the directory
process_xml_files_in_directory(folderpath)
