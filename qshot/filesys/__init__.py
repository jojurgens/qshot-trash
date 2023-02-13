try:
	import qtemplates
except:
	# this fails in Nuke
	import sys
	sys.path.append(r'S:\pipeline\qscripts\qtemplates\qtemplates-master')
	import qtemplates
del qtemplates

from . import paths, create_files, create_files_gui, launch_files, open_dir, open_dir_2021
from .paths import path_from_entity, default_assetfiles
from .create_files import create_mayafile_from_template

r"""
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\actions\nuke_filecommands.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\actions\open_dir.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\actions\open_dir_2021.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\editorial\import_edit\paths.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\editorial\export_audio.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\packages\qload\integrator.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\packages\qload\actions.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\api\publish.py
"""

