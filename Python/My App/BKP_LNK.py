import os
from pyshortcuts import make_shortcut

# Define the path to your script
script_path = os.path.join(os.getcwd(), 'BKP.py')

# Create the shortcut
make_shortcut(script_path, name='Run My Function', icon=None, desktop=True, startmenu=True)