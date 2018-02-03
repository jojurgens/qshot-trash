import sys
import qshot
from qshot import Path
import qshot.config as CONFIG
import qshot.projectpaths.assetpath as assetpath

from qshot.qt import QtCore, QtGui, Qt
Question, Yes, No = QtGui.QMessageBox.question, QtGui.QMessageBox.Yes, QtGui.QMessageBox.No
Critical = QtGui.QMessageBox.critical
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons


def _get_asset_paths(entities, selected_task_step):
	paths = {}
	if not isinstance(entities, (list,tuple)):
		entities = [entities]
	for entity in entities:
		if entity['entity_type']=='Task':
			import qshot.api.db as db
			asset = db.execute('SELECT code from Asset WHERE id=%i' % entity['asset_id'])
			asset = asset[0]
			asset['id'] = entity['asset_id']
			step = entity['step']
		else:
			step = selected_task_step
			asset = entity
		# -------------------------
		if step=='proxy':
			step = 'model'
		if step=='sim':
			step = 'rig'

		path = assetpath.assetdir(entity['project_id'], asset['id'], step)
		paths[asset['code']] = [asset, step, path]
	return paths


def open_asset_folders(entities, widget=None, selected_task_step=None): # @open_dir_2018
	paths = _get_asset_paths(entities, selected_task_step)

	if len(paths)>10 and widget is not None:
		reply = Question(widget, 'That\'s a lot',
		                 'Are you sure you want to open %i folders?' % len(paths),
		                 Yes | No, Yes)
		if reply == No:
			return

	missing = []
	exists = []
	for asset, step, pth in paths.values():
		pth = Path(pth)
		if not pth.exists():
			missing.append((asset, step, pth))
		else:
			exists.append(pth)

	for pth in sorted(set(exists)):
		pth.startfile()

	if missing:
		message = {
		    'missing_str': '\n'.join([miss[2] for miss in missing]),
		    'message':     ('Some folders could not be found:'
		                    if exists else 'No folder found:'),
		    's':           ['','s'][len(missing)>1],
		    'it_them':     ['it','them'][len(missing)>1]}
		message_str = ('{message}:\n{missing_str}\n\n'
		               'Do you want to create {it_them} now?').format(**message)
		#if len(missing) == 1:
		reply = Question(widget, 'Error' + ['',' tw72'][CONFIG.LOCATE],  message_str,
		                 Yes | No, Yes)

		if reply==Yes:
			for f in missing:
				f[2].mkdir()
				f[2].startfile()


def _get_what_to_create(assetdirs):
	if isinstance(assetdirs, basestring):
		assetdirs = [assetdirs]
	files_create, files_exist = [], []

	for ass in assetdirs:
		for f in (ass.default_files() + ass.default_dirs()):
			if f.exists():
				files_exist.append(f)
			else:
				files_create.append(f)
	return files_create, files_exist


def create_asset_step_files(widget, rows, create_rootdir=False, error_callback=None):
	"""
	Create asset step folders/files. Called from Task menu and TaskSummary menu.
	This function has been cleaned a bit, but is still kind of a mess."""
	if widget:
		widget.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(5000, lambda: widget.setCursor(Qt.ArrowCursor))

	if len(rows)>1:
		#Critical(widget, 'Error', 'Please only select only one row')
		for row in rows:
			create_asset_step_files(widget, [row], create_rootdir=create_rootdir,
			                        error_callback=error_callback)
		return

	assetdata = rows[0].sourcedata

	if assetdata['entity_type']=='Task':
		from qshot.sql.model import Asset
		assetdata = Asset.find_one(Asset.id==assetdata['asset_id']).extract()
		task = rows[0].sourcedata
		step = task['step']
	else:
		task = rows[0].celldata.value
		step = rows[0].columnConfig.step

	valid, message, column = _validate_create_stepfiles(assetdata, step)
	if not valid:
		try:
			item = rows[0].treeItemx
			item.cell(column).highlightCell(item.parent().model(), (200,1,1), 4000)
		except:
			pass
		Critical(widget, 'Error', message, QtGui.QMessageBox.Ok)
		return

##	try:
##		step_rootdir = assetpath.assetdir(assetdata['project_id'],
##		                                  assetdata['id'], step)
##	except Exception as err:
##		qshot.lib.debug.show_stacktrace(widget, err)
	paths = _get_asset_paths(assetdata, step)
	rootdir = paths.values()[0][2]
	files_create, files_exist = _get_what_to_create(rootdir)

	# --------------------------------------------------------------------------
	# Error warning, return
	if not files_create and not files_exist:
		Critical(widget, 'Error', ('Couldn\'t figure out what needs to be created. '
		                           'Please complain to Jo', error_callback))
		return

	# All files exist, return
	if not files_create:
		message = '<h3>%s</h3>All default files already exist.' % assetdata['code']
		if widget:
			QtGui.QMessageBox.warning(widget, 'Warning', message, error_callback)
		else:
			print(message)
		return

	message = ''
	if task:
		if task['status'] in ('',None,'wtg'):
			message += ('<font color=yellow>The selected task has not started yet. '
			            'Please double check that you\'ve selected the '
			            'right asset and step.</font>')
		elif task['status'] == ('omt'):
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
		reply = Question(widget, 'Create Files & Folders',  message,
		                 QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
		                 QtGui.QMessageBox.Ok)
	# --------------------------------------------------------------------------

	error = None
	if not widget or reply == QtGui.QMessageBox.Ok:
		try:
			if widget:
				widget.setCursor(Qt.BusyCursor)
			#if assetdata['project']['code'] in  ('kuktoppen','qshot_test_project','pipple'):
			_do_create_stepfiles(step, assetdata['project']['path_root'],
			                     files_create, assetdata)
			#else:
			#	create_asset_step_files_folders(step_rootdir, files_create)
		except Exception as err:
			if widget:
				import qshot.lib.debug
				qshot.lib.debug.show_stacktrace(widget, err, 'Damnit', raise_exception=False)
			raise type(err), err, sys.exc_info()[2]

##		# Hacky: pretend stuff was selected in order to refresh subtabs,
##		# in case FileBrowser is showing
##		if widget:
##			widget.setCursor(Qt.ArrowCursor)
##			widget._emit_AFTER_selectionChanged()

	if error:
		# Reraise the original exception
		raise error.__class__, error.__class__(error), sys.exc_info()[2]


def _validate_create_stepfiles(asset, step): # migrate to asset_commands
##	if not task and DONT_CREATE_IF_NO_TASK: message = ("Some of the selected assets don't have tasks on the selected step.")
	if not asset['type'] and not asset['path_root']:
		message = ("Asset type has not been set. "
		           "Can't figure out path to asset folder.")
		return False, message, 'type'

	if asset['path_root']:
		illegal = ([x for x in asset['path_root'] if x in list('<>"|?*')]
		           or ':' in asset['path_root'][2:])

		if illegal :
			message = ("The Root Folder that has been defined in Qshot for\n"
			           "this asset contains one of the following illegal characters:\n"
			           "< > : \" | ? : *\n\n"
			           "Please correct the Root Folder path, then try again.")
			return False, message, 'path_root'
	return True, '', ''

def _do_create_stepfiles(step, projectdir, filepaths, assetdata):
	import qshot.projectpaths.create_files as cr
	for pth in filepaths:
		if pth.endswith('.ma'):
			cr.create_mayafile(step, projectdir, pth, assetdata)
		else:
			pth.create()



def _taskMenu_assetCommands(parent=None):
	"""Asset related commands shown in top of Task summary menu"""
	# TODO: This menu is defined in several places
	entities = parent.selectedEntities()
	if entities[0]['entity_type']=='Task':
		task = parent.first.sourcedata
		step = task['step']
	else:
		task = parent.first.celldata.value
		step = parent.first.columnConfig.step

##	if step not in ('design', 'texture', 'setdress'):
##		qth.makeAction(parent,
##                   'Open %s dev file FUCK WHORE' % step.capitalize(),
##                   lambda *x: assact.taskMenu_assetCommands__doThatShit(parent, 'open'),
##                   icon = qicons.apps.maya)


	# Set file/folders command to enabled depending on whether things exist or not.
	# We'll have to see if this gets painfully slow
	assetpaths = _get_asset_paths(parent.selectedEntities(), step)
	files_exist = [x[2].exists() for x in assetpaths.values()]
	qth.makeAction(parent,
	               'Open %s Folder' % step.capitalize(),
	               lambda *x: parent.signal_command.emit('open_dir_2018',
	                                                     {'selected_task_step': step}),
	               icon = qicons.filetypes.folder,
	               enabled = any(files_exist))

	qth.makeAction(parent,
	               'Create Files && Folders',
	               lambda *x: create_asset_step_files(parent, parent.selected),
	               icon = qicons.filetypes.folder,
	               enabled = not all(files_exist))



# TaskSummary commands - Show a warning and abort when trying to create folders
# on steps that have no tasks
##	if assact.DONT_CREATE_IF_NO_TASK and (not task or not task.get('asset_id')):
##		def no_task_warning(*x):
##			from qshot.qt import QtGui
##			QtGui.QMessageBox.critical(self,
##			                        'No task' + ['',' f232'][CONFIG.LOCATE],
##			                        "Please create the task first",
##			                        QtGui.QMessageBox.Ok)
##		qth.makeAction(parent_menu, 'Open %s Folder' % step.capitalize(),
##		               no_task_warning, icon = qicons.filetypes.folder)
##
##		qth.makeAction(parent_menu, 'Create Files && Folders',
##		               no_task_warning, icon = qicons.filetypes.folder)
##		return

# TaskSummary commands - Commands to run inside Maya. Deprecated
##		if is_maya:
##			qth.makeAction(parent_menu,
##				       'Create Reference',
##				       lambda *x: assact.taskMenu_assetCommands__doThatShit(self, 'reference'),
##				       icon = qicons.filetypes.mb)
##			qth.makeAction(parent_menu,
##				       'Open master in new Maya',
##				       lambda *x: assact.taskMenu_assetCommands__doThatShit(self, 'launch'),
##				       icon = qicons.apps.maya)
##			self.addSeparator()



# old knutsen stuff

##	elif 'subasset' in asset['type'].lower(): # knutsen only
##		Critical(parent, 'Error', "The selected assets is a SubAssets. "
##		     "These do not have their own files; they are simply part of the "
##		     "main asset. Please only select real assets")
##
##		return False

##	if step == 'setdress':
##		message = "The SetDress step has not been implemented."
##		return False, message, 'task:setdress'
##
##	if step == 'proxy':
##		message = ("The Proxy step is simply the first "
##		           "part of the model workflow, so there are no separate proxy files. "
##		           "Create files on the Model step if they don't exist.")
##		return False, message, 'task:proxy'
##
##	if step == 'sim':
##		message = ("The Sim step does not have it's own files and folders. "
##		           "Create files on the Rig step if they don't exist.")
##		return False, message, 'task:sim'

