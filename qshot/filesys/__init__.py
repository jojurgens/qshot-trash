#try:
	#import qtemplates
#except:
	## this fails in Nuke
	#import sys
	#sys.path.append(r'S:\pipeline\qscripts\qtemplates\qtemplates-master')
	#import qtemplates
#del qtemplates

from . import paths, create_files, create_files_gui, launch_files, open_dir, open_dir_2021
from .paths import path_from_entity, default_assetfiles
from .create_files import create_mayafile_from_template
