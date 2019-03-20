# The open/create files & folders functionality is a total mess that has
# been written over a period of 4 or 5 years. We're moving all the code
# into a couple of modules, then we'll clean it all up in time for Qshot 4

import sys
import qshot
from qshot import Path, api
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.QtGui import QMessageBox as qtmsg
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
from qshot.sql.model import Asset
from qshot.projectpaths import assetpath2

import bloody_mess as mess
import create_files
import launch_files

def taskMenu_assetCommands(parent):
	"""
	Asset related commands shown in top of Task summary menu.
	Called by Asset contextmenu when right clicking tasks, and by Task context menu.
	"""
	def launch_file(parent, entity, step):
		mayafile = mess.get_asset_paths(entities[0], step,
		                           default_devfile=True).values()[0][2]
		if not mayafile.exists():
			create_asset_step_files(parent, parent.selected)
		if mayafile.exists():
			launch_files.launch_mayafile(entity['project'],
			                             mayafile, execute=True)

	entities = parent.selectedEntities()
	if entities[0]['entity_type']=='Task':
		task = entities[0]
		step = task['step']
	else:
		view = parent.parent()
		underMouse = view.cellUnderMouse()
		cellData = underMouse['cellData']
		#task = underMouse['cellData']
		step = underMouse['columnConfig'].step

	# Set file/folders command to enabled depending on whether things exist or not.
	# We'll have to see if this gets painfully slow
	files_missing, files_exists = [], []
	assetpaths = mess.get_asset_paths(entities, step)

	for assetname, (assetdata, step, stepdir) in  assetpaths.items():
		create, exists = mess.get_what_files_to_create(stepdir, step, assetname,
		                                     default_create=True)
		files_missing.extend(create)
		files_exists.extend(exists)

	if step not in ('design', 'texture', 'setdress', 'sculpt'):
		qth.makeAction(parent,
		               'Open %s Dev File' % step.capitalize(),
		               lambda: launch_file(parent, entities[0], step),
		               icon = qicons.apps.maya)
	qth.makeAction(parent,
	               'Open %s Folder' % step.capitalize(),
	               lambda *x: parent.signal_command.emit('open_dir_2018',
	                                                     {'selected_task_step': step}),
	               icon = qicons.filetypes.folder,
	               enabled = len(files_exists)>0) # Will be wrongness if texture exists and not model, when right clicking model

	qth.makeAction(parent,
	               'Create Files && Folders',
	               lambda *x: batch_create_asset_step_files(parent, parent.selected),
	               icon = qicons.filetypes.folder,
	               enabled = len(files_missing)>0)


def batch_create_asset_step_files(widget, rows, create_rootdir=False, error_callback=None):
	"""
	Create asset step folders/files for multiple assets/tasks.
	Called from Task menu and TaskSummary menu.
	"""
	if len(rows)>1:
		# Just call this function multiple times to create files/folders for several entities
		for row in rows:
			create_asset_step_files(widget, [row], create_rootdir=create_rootdir,
			                        error_callback=error_callback)
		return

	if rows[0].sourcedata['entity_type']=='Task':
		assetdata = api.find_one('Asset', id=rows[0].sourcedata['asset_id'],
		                         map_entity=False)
		task = rows[0].sourcedata
		step = task['step']
	else:
		assetdata = rows[0].sourcedata
		step = rows[0].kolumnConfig.step
		task = [t for t in assetdata[qshot.RELX+'tasks'] if t['step']==step]
		if not task:
			QtGui.QMessageBox.critical(widget, 'Error', "Task doesn't exist",
			                           QtGui.QMessageBox.Ok)
			return
		task = task[0]

	# Assert that asset type has been set, and that asset.path_root is valid if it has been set
	valid, message, column = mess.validate_create_stepfiles(assetdata, step)
	if not valid:
		try:
			item = rows[0].treeItemx
			item.cell(column).highlightCell(item.parent().model(), (200,1,1), 4000)
		except:
			pass
		QtGui.QMessageBox.critical(widget, 'Error', message, QtGui.QMessageBox.Ok)
		return

	result = create_asset_step_files(widget, assetdata, step, task, create_rootdir=False)
	widget.setCursor(Qt.ArrowCursor)
	return result


def create_asset_step_files(widget, assetdata, step, task=None,
                            create_rootdir=False, debug=None):
	"""
	Create asset step folders/files for a *single* asset/task.

	Returns ``True`` if files/folders were created; ``False`` if something
	was wrong, and ``None`` if there was nothing to do, like the files
	already existed.
	"""
	if widget is None:
		#if 'maya' in sys.executable:
		#	from qshot.qt import mayaWindow
		#	widget = mayaWindow()
		#else:
		widget = [x for x in QtGui.QApplication.topLevelWidgets() if isinstance(x, QtGui.QMainWindow)]
		widget = widget[0] # Maybe be smarter about this, but hey

	widget.setCursor(Qt.BusyCursor)
	QtCore.QTimer.singleShot(5000, lambda: widget.setCursor(Qt.ArrowCursor))

	rootdir = assetpath2.ap2_assetdir_from_entity(assetdata) #, step, default_devfile=False)
	files_create, files_exist = mess.get_what_files_to_create(rootdir, step, assetdata['code'])

	# --------------------------------------------------------------------------
	# Error warning, return
	if not files_create and not files_exist:
		Critical(widget, 'Error', ('Couldn\'t figure out what needs to be created. '
		                           'Please complain to Jo', qtmsg.Ok))
		return False

	# All files exist, return
	if not files_create:
		message = '<h3>%s</h3>All default files already exist.' % assetdata['code']
		if widget:
			qtmsg.warning(widget, 'Warning', message, qtmsg.Ok)
		else:
			print(message)
		# Stuff does exist, so should we count that as a successfull run and
		# return True? That may have side effects, so just return None since
		# nothing happened - as opposed to False, which should indicate there
		# was wrongness involved.
		return None

	message = ''
	if not task or task['status'] in ('',None,'wtg'):
		message += ('<font color=yellow>The selected task has not started yet. '
		            'Please double check that you\'ve selected the '
		            'right asset and step.</font>')
	elif task and task['status'] == ('omt'):
		message += ('<font color=yellow>The selected task is set to Omit. '
		            'Please double check that you\'ve selected the '
		            'right asset and step.</font>')

	space = 6
	message += ('<h3>%s:</h3>The following files and/or folders will be created:'
	            '<br><br>'
	            '<font color="white">'+(' '*space)) % assetdata['code']
	filenames = [x.replace('\\','/') for x in files_create]
	message += ('<br>'+' '*space).join(sorted(filenames))

	if widget:
		reply = qtmsg.question(widget, 'Create Files & Folders',  message,
		                       qtmsg.Ok | qtmsg.Cancel, qtmsg.Ok)
	# --------------------------------------------------------------------------

	error = None
	if not widget or reply == qtmsg.Ok:
		try:
			for pth in files_create:
				if pth.endswith('.ma'):
					create_files.create_mayafile(assetdata, step, pth)
				else:
					# cheap temp solution - we will need to know if this is a file or folder
					pth.mkdir()
		except Exception as err:
			if widget:
				import qshot.lib.debug
				qshot.lib.debug.show_stacktrace(widget, err, 'Damnit', raise_exception=False)

			# Reraise the original exception
			widget.setCursor(Qt.ArrowCursor)
			raise type(err), err, sys.exc_info()[2]
	elif reply==qtmsg.Cancel:
		return None

	ma_files = [f for f in files_create if f.endswith('.ma')]
	if ma_files:
		ma_files[0].selectfile()
	else:
		Path(rootdir).startfile()