from . import paths, create_files, create_files_gui, launch_files, open_dir, open_dir_2021
from .paths import path_from_entity, default_assetfiles
from .create_files import create_mayafile_from_template


PROJECTPATHS_NEEDFIX = 'oh noes'

if 0:
	# We have path code ALL OVER THE PLACE in QShot
	# it really is fucking madness
	# this is just a reminder of stuff we want to refactor, merge or move

	# Helpert  functions that - more or less - use the correct functions to get paths
	from qshot.gui.pages.tabs.infopanel import getMovie
	from qshot.gui.explorer.explorer_widget_scratch import GetShotPath, set_shot_sm

	# Hard coded crap
	from qshot.gui.explorer.explorer_widget_scratch import set_sequence
	from qshot.filesys.create_files import _get_maya_seqfile_paths
	from qshot.editorial.import_edit.paths import EditPaths; EditPaths.main

	# resolvers
	from qshot.gui.create_asset import resolve_asset_from_path

