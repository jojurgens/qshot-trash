# The open/create files & folders functionality is a total mess that has
# been written over a period of 4 or 5 years. We're moving all the code
# into a couple of modules, then we'll clean it all up in time for Qshot 4

# Most of the create filesstuff is divided in two parts. This thing here is
# the gui part, that is closely tied to the Qshot gui. Than the actual
# code for creating files - is in `create_files`

from __future__ import print_function, absolute_import
import six

import sys
import subprocess

import qshot
from qshot import Path
from qshot import loggers
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.QtGui import QMessageBox
from qshot.qt import qthelpers as qth
from qshot import icons2 as qicons

from . import paths
from . import create_files
from . import launch_files
from . import open_dir

LOG = loggers.getLogger(__name__)


def taskMenu_seqFileFolderCommands(view, menu):
	# type: (QtGui.QAbstractItemView, QtGui.QMenu)
	"""
	Seq/shot related commands shown in top of Task summary menu.
	Called by Shot contextmenu when right clicking tasks, and by Task context menu.
	"""

	def EXECUTE(func, *args, **kwargs):
		func(*args, **kwargs)
		LOG.debug(str(func).split(' ')[1])

	entities = menu.selectedEntities()
	entity = entities[0]

	if entity['entity_type'] == 'Task':
		step = entity['step']
	else:
		underMouse = view.cellUnderMouse()

		# Sometimes getting invalid modelIndex. Not sure when or why
		if underMouse is None:
			qshot.report_message(
				'taskMenu_fileFolderCommands failed - indexAt is invalid',
				level='debug', extra_data=qshot._entity_hash(entities[0]),
			)
			return

		step = underMouse['columnConfig'].step

	if step == 'assetsim':
		qth.makeAction(
			menu, "Open in Houdini Core",
			lambda *x: EXECUTE(
				launch_files.assetsim_houdini, 'houdinicore', entity, view
			),
			icon = qicons.logos.houdini
		)
		qth.makeAction(
			menu, "Open in Houdini Fx",
			lambda *x: EXECUTE(
				launch_files.assetsim_houdini, 'houdinifx', entity, view
			),
			icon = qicons.logos.houdini
		)
		menu.addSeparator()

	if step == 'cache_anim':
		qth.makeAction(
			menu, "UsdView: Anim Cache",
			lambda *x: EXECUTE(launch_files.cache_usd, 'launch', entity, step, view),
			icon = qicons.logos.usd
		)
		qth.makeAction(
			menu, "UsdView: Render Preview",
			lambda *x: EXECUTE(
				launch_files.cache_usd, 'render_preview', entity, step, view
			),
			icon = qicons.logos.usd
		)
		qth.makeAction(
			menu, "Open Cache Folder",
			lambda *x: EXECUTE(
				launch_files.cache_usd, 'open_cachedir', entity, step, view
			),
			icon = qicons.filetypes.folder
		)
		menu.addSeparator()

	elif step in ('animcache', 'slaprender'):
		qth.makeAction(
			menu, "UsdView: %s" % step,
			lambda *x: EXECUTE(launch_files.cache_usd, 'launch', entity, step, view),
			icon = qicons.logos.usd
		)
		qth.makeAction(
			menu, "Open Cache Folder",
			lambda *x: EXECUTE(
				launch_files.cache_usd, 'open_dir', entity, step, view
			),
			icon = qicons.filetypes.folder
		)

	if step in ('anim2d', 'vfx', 'render', 'comp'):
		from .projectpaths import get_stupid_outputdir_hack_2022
		pth = get_stupid_outputdir_hack_2022(entity, step)

		dingdangdong = lambda pth: Path(pth).mkdir().startfile()
		qth.makeAction(
			menu, 'Create/Open Output Folder',
			lambda *x: EXECUTE(dingdangdong, pth),
			icon = qicons.filetypes.folder
		)
		return

	if step not in ('previz', 'layout', 'block', 'anim'):
		return

	default_files, default_folders = create_files._get_maya_seqfile_paths(entity, step)
	animfile = default_files[0]

	if animfile.exists():
		file_exists = True
		folder_exist = True
	else:
		file_exists = False
		folder_exist = animfile.parent.exists()

	qth.makeAction(
		menu, 'Open Anim Folder',
		lambda *x: EXECUTE(animfile.parent.startfile),
		icon = qicons.filetypes.folder,
		tooltip = animfile.parent,
		enabled = folder_exist
	)  # Will be wrongness if texture exists and not model, when right clicking model

	# The code for creating assets is pretty elaborate, but Im getting bored
	# of all this, so just a quick'n dirty solution for seqs/shots. Unlike
	# assets, we only support creating one file at a time
	qth.makeAction(
		menu, 'Create Files && Folders',
		lambda *x: EXECUTE(
			create_files.create_mayafile_from_template,
			entity['project'], entity, step, animfile, show_file=True,
		),
		icon = qicons.filetypes.folder,
		tooltip = animfile,
		enabled = not file_exists
	)


def taskMenu_assetFileFolderCommands(view, menu):
	"""
	Asset related commands shown in top of Task summary menu.
	Called by Asset contextmenu when right clicking tasks, and by Task context menu.
	"""
	from qshot import api # avoid circular import

	entities = menu.selectedEntities()

	if entities[0]['entity_type'] == 'Task':
		step = entities[0]['step']
	else:
		underMouse = view.cellUnderMouse()

		if underMouse is None:
			# Sometimes getting invalid modelIndex. Seems to happen when
			# selecting the lower part of the row
			qshot.report_message(
				'taskMenu_fileFolderCommands failed - indexAt is invalid',
				level='debug', extra_data=qshot._entity_hash(entities[0])
			)
			if qshot.DEBUGMODE:
				qth.makeAction(menu, 'underMouse is None')
			return

		step = underMouse['columnConfig'].step

	if entities[0]['entity_type'] == 'Asset':
		assets = entities
	else:
		asset_ids = [e['asset_id'] for e in entities]
		assets = api.find('Asset', id=asset_ids, map_entity=False)

	asset_stepdirs = [paths.path_from_entity(e, step) for e in assets]
	asset_stepdirs_exist = [p for p in asset_stepdirs if p.exists()]
	default_paths = paths.default_assetfiles(assets, step)

	files_exists, files_missing = [], []
	for p in default_paths:
		if p.exists():
			files_exists.append(p)
		else:
			files_missing.append(p)

	def EXECUTE(func, *args, **kwargs):
		func(*args, **kwargs)
		LOG.debug(str(func).split(' ')[1])

	# Set file/folders command to enabled depending on whether things exist or not.
	# We'll have to see if this gets painfully slow
	qth.makeAction(
		menu, 'Open %s Folder' % step.capitalize(),
		lambda *x: EXECUTE(open_dir.open_folders_2023,
						   asset_stepdirs_exist,
						   qshot.get_app(view),
						   check_exists=False,
						   check_is_folder=False),
		icon = qicons.filetypes.folder,
		tooltip = sorted(asset_stepdirs)[0],
		enabled = len(asset_stepdirs_exist) > 0
		) # Will be wrongness if texture exists and not model, when right clicking model

	qth.makeAction(
		menu, 'Create Files && Folders',
		lambda *x: EXECUTE(
			batch_create_asset_step_files,
			parent = qshot.get_app(view).window,
			rows = menu.selected
		),
		icon = qicons.filetypes.folder,
		tooltip = '\n'.join(files_missing) if files_missing else 'All files exist',
		enabled = len(files_missing) > 0
	)


def batch_create_asset_step_files(parent, rows, create_rootdir=False):
	"""
	Create asset step folders/files for multiple assets/tasks.
	Called from Task menu and TaskSummary menu.
	"""
	from qshot import api

	if rows[0].sourcedata['projectname']=='fullgass':
		# Dirty hack, fix later
		show_qsd_create_dialog([row.sourcedata for row in rows])
		return
	assert isinstance(parent, QtGui.QWidget)
	if len(rows)>1:
		# Just call this function multiple times to create files/folders for several entities
		for row in rows:
			create_asset_step_files(
				widget = parent,
				entity = row.sourcedata,
				step = row.sourcedata['step'],
				create_rootdir = create_rootdir
			)
		return

	if rows[0].sourcedata['entity_type'] == 'Task':
		assetdata = api._gui_find_one('Asset', id=rows[0].sourcedata['asset_id'])
		task = rows[0].sourcedata
		step = task['step']
	else:
		assetdata = rows[0].sourcedata
		step = rows[0].kolumnConfig.step
		task = [t for t in assetdata[qshot.RELX + 'tasks'] if t['step'] == step]
		if task:
			task = task[0]

	# Assert that asset type has been set, and that asset.path_root is valid if it has been set
	valid, message, column = _validate_create_stepfiles(assetdata, step)
	if not valid:
		try:
			item = rows[0].treeItemx
			item.cell(column).highlightCell(item.parent().model(), (200, 1, 1), 4000)
		except:
			pass
		QtGui.QMessageBox.critical(parent, 'Error', message, QtGui.QMessageBox.Ok)
		return

	result = create_asset_step_files(
	    parent, assetdata, step, task, create_rootdir=False
	)
	parent.setCursor(Qt.ArrowCursor)
	return result

def show_qsd_create_dialog(entities):
	projectname = entities[0]['project']['code']
	qshot.core.support.Environment.get('houdini', projectname)

	for asset in entities:
		qsd_gui = r'S:\pipeline\qscripts\qsd\qsd-dev\qsd\builders\asset\show_gui.py'
		flags = []
		for flag, arg in (
			('projectname', asset['project']['code']),
			('projectdir',  asset['project']['path_root']),
			('asset_name',  asset['code']),
			('asset_type',  asset['type']),
			('asset_subtype',  asset['subtype'] or '""'),
		    ):
			flags.append('-%s %s' % (flag, arg))

		command = r'"C:\Python37\pythonw.exe" %s %s' % (qsd_gui, ' '.join(flags))
		print(command)
		subprocess.Popen(command)

	qshot.core.support.Environment.restore()


def _validate_create_stepfiles(asset, step):  # migrate to asset_commands
	"""Assert that asset type has been set, and that asset.path_root is valid if it has been set"""
	if not asset['type'] and not asset['path_root']:
		message = (
		    "Asset type has not been set. Can't figure out path to asset folder."
		)
		return False, message, 'type'

	if asset['path_root']:
		illegal = [
		    x for x in asset['path_root'] if x in list('<>"|?*')
		    ] or ':' in asset['path_root'][2:]

		if illegal:
			message = (
			    "The Root Folder that has been defined in Qshot for\n"
			    "this asset contains one of the following illegal characters:\n"
			    "< > : \" | ? : *\n\n"
			    "Please correct the Root Folder path, then try again."
			)
			return False, message, 'path_root'
	return True, '', ''


def create_asset_step_files(
    widget, entity, step, task=None, create_rootdir=False, debug=None
	):
	"""
	Create asset step folders/files for a *single* asset/task.

	Returns ``True`` if files/folders were created; ``False`` if something
	was wrong, and ``None`` if there was nothing to do, like the files
	already existed.
	"""

	if widget is None:
		widgets = [
		    x for x in QtGui.QApplication.topLevelWidgets()
		    if isinstance(x, QtGui.QMainWindow)
		]
		if widgets:
			widget = widgets[0]  # type: QtGui.QWidget
			
	if widget:
		widget.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(5000, lambda: widget.setCursor(Qt.ArrowCursor))

	files_create = paths.default_assetfiles([entity], step, missing_only=True)

	# --------------------------------------------------------------------------
	# Error warning, return
	if not files_create:
		if not paths.default_assetfiles([entity], step, existing_only=True):
			QMessageBox.critical(
			    widget, 'Error',
				'Couldn\'t figure out what needs to be created. Please complain to Pipe',
				QMessageBox.Ok,
			)
		return False

	# All files exist, return
	if not files_create:
		message = '<h3>%s</h3>All default files already exist.' % entity['code']
		if widget:
			QMessageBox.warning(widget, 'Warning', message, QMessageBox.Ok)
		else:
			print(message)
		# Stuff does exist, so should we count that as a successfull run and
		# return True? That may have side effects, so just return None since
		# nothing happened - as opposed to False, which should indicate there
		# was wrongness involved.
		return None

	message = ''
	if not task or task['status'] in ('', None, 'wtg'):
		message += (
		    '<font color=yellow>The selected task has not started yet. '
		    'Please double check that you\'ve selected the '
		    'right asset and step.</font>'
		)
	elif task and task['status'] == ('omt'):
		message += (
		    '<font color=yellow>The selected task is set to Omit. '
		    'Please double check that you\'ve selected the '
		    'right asset and step.</font>'
		)

	space = ' ' * 6
	message += (
	    '<h3>{entity[code]} - {step}:</h3>'
	    'The following files and/or folders will be created:'
	    '<br><br>'
	    '<font color="white">{space}'
	    ).format(**locals())
	filenames = [x.replace('\\', '/') for x in files_create]
	message += ('<br>' + space).join(sorted(filenames))

	if widget:
		reply = QMessageBox.question(
		    widget, 'Create Files & Folders',
		    message,
		    QMessageBox.Ok | QMessageBox.Cancel,
		    QMessageBox.Ok,
		)
		reply = reply == QMessageBox.Ok
	else:
		reply = True
	# --------------------------------------------------------------------------

	if not reply:
		return

	try:
		for pth in files_create:
			if pth.endswith('.ma'):
				LOG.debug('Creating Maya file...')
				create_files.create_mayafile_from_template(
					entity['project'], entity, step, filepath=pth
				)
			else:
				# cheap temp solution - we will need to know if this is a file or folder
				LOG.debug('Create folder '+pth)
				pth.mkdir()
	except:
		# Reraise the original exception
		if widget:
			widget.setCursor(Qt.ArrowCursor)
		six.reraise(*sys.exc_info())

	LOG.debug('Open folder')
	ma_files = [f for f in files_create if f.endswith('.ma')]
	if ma_files:
		ma_files[0].selectfile()
	else:
		rootdir = sorted(files_create)[0] # type: Path
		if rootdir.isdir():
			rootdir.startfile()
		else:
			rootdir.selectfile()
	return files_create
