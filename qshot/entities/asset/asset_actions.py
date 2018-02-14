import sys
import qshot
from qshot import Path
import qshot.config as CONFIG
import qshot.projectpaths.assetpath2 as assetpath2
import qshot.projectpaths.commands.create_files as create_files
import qshot.projectpaths.commands.launch_files as launch_files

from qshot.qt import QtCore, QtGui, Qt
Question, Yes, No = QtGui.QMessageBox.question, QtGui.QMessageBox.Yes, QtGui.QMessageBox.No
Critical = QtGui.QMessageBox.critical
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons


def _get_asset_paths(entities, selected_task_step, default_devfile=False):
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

		path = assetpath2.ap2_assetdir_from_entity(asset, step,
		                                           default_devfile=default_devfile)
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


##def _get_what_to_create(assetdir, step, assetname, default_create=True):
##	default_files   = assetpath2.ap2_default_files(  assetdir, step, assetname, default_create=True)
##	default_folders = assetpath2.ap2_default_folders(assetdir, step, assetname, default_create=True)
##
##	# cheap hack to simpifly list
##	if default_files and (len(default_folders) == 1
##	    and all([x.startswith(default_folders[0]) for x in default_files])):
##		filesfolders = default_files
##	else:
##		filesfolders = sorted(default_folders + default_files)
##	filesfolders = map(Path, filesfolders)
##
##	create, exists = [], []
##	for f in filesfolders:
##		if f.exists():
##			exists.append(f)
##		else:
##			create.append(f)
##	return create, exists


def create_asset_step_files(widget, rows, create_rootdir=False, error_callback=None):
	"""
	Create asset step folders/files. Called from Task menu and TaskSummary menu.
	This function has been cleaned a bit, but is still kind of a mess.
	"""
##	if widget:
##		widget.setCursor(Qt.BusyCursor)
##		QtCore.QTimer.singleShot(5000, lambda: widget.setCursor(Qt.ArrowCursor))

	if len(rows)>1:
		# Just call this function multiple times to create files/folders for several entities
		for row in rows:
			create_asset_step_files(widget, [row], create_rootdir=create_rootdir,
			                        error_callback=error_callback)
		return

	if rows[0].sourcedata['entity_type']=='Task':
		from qshot.sql.model import Asset
		assetdata = Asset.find_one(Asset.id==rows[0].sourcedata['asset_id']).extract()
		task = rows[0].sourcedata # fixme: Get rid og qgrid dependency
		step = task['step']
	else:
		assetdata = rows[0].sourcedata
		task = rows[0].celldata.value # fixme: Get rid og qgrid dependency
		step = rows[0].columnConfig.step


	# Assert that asset type has been set, and that asset.path_root is valid if it has been set
	valid, message, column = _validate_create_stepfiles(assetdata, step)
	if not valid:
		try:
			item = rows[0].treeItemx
			item.cell(column).highlightCell(item.parent().model(), (200,1,1), 4000)
		except:
			pass
		Critical(widget, 'Error', message, QtGui.QMessageBox.Ok)
		return

	create_files.create_asset_step_files(widget, assetdata, step, task, create_rootdir=False)
	widget.setCursor(Qt.ArrowCursor)
##	paths = _get_asset_paths(assetdata, step)
##	rootdir = paths.values()[0][2]
##	files_create, files_exist = _get_what_to_create(rootdir, step, assetdata['code'])
##
##	# --------------------------------------------------------------------------
##	# Error warning, return
##	if not files_create and not files_exist:
##		Critical(widget, 'Error', ('Couldn\'t figure out what needs to be created. '
##		                           'Please complain to Jo', error_callback))
##		return
##
##	# All files exist, return
##	if not files_create:
##		message = '<h3>%s</h3>All default files already exist.' % assetdata['code']
##		if widget:
##			QtGui.QMessageBox.warning(widget, 'Warning', message, error_callback)
##		else:
##			print(message)
##		return
##
##	message = ''
##	if not task or task['status'] in ('',None,'wtg'):
##		message += ('<font color=yellow>The selected task has not started yet. '
##	                'Please double check that you\'ve selected the '
##	                'right asset and step.</font>')
##	elif task and task['status'] == ('omt'):
##		message += ('<font color=yellow>The selected task is set to Omit. '
##	                'Please double check that you\'ve selected the '
##	                'right asset and step.</font>')
##
##	space = 6
##	message += ('<h3>%s:</h3>The following files and/or folders will be created:'
##	            '<br><br>'
##	            '<font color="white">'+(' '*space)) % assetdata['code']
##	filenames = [x.replace('\\','/') for x in files_create]
##	message += ('<br>'+' '*space).join(sorted(filenames))
##
##	if widget:
##		reply = Question(widget, 'Create Files & Folders',  message,
##		                 QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
##		                 QtGui.QMessageBox.Ok)
##	# --------------------------------------------------------------------------
##
##	error = None
##	if not widget or reply == QtGui.QMessageBox.Ok:
##		try:
##			if widget:
##				widget.setCursor(Qt.BusyCursor)
##			_do_create_stepfiles(step, assetdata['project']['path_root'],
##			                     files_create, assetdata)
##		except Exception as err:
##			if widget:
##				import qshot.lib.debug
##				qshot.lib.debug.show_stacktrace(widget, err, 'Damnit', raise_exception=False)
##			raise type(err), err, sys.exc_info()[2]
##
####		# Hacky: pretend stuff was selected in order to refresh subtabs,
####		# in case FileBrowser is showing
####		if widget:
####			widget.setCursor(Qt.ArrowCursor)
####			widget._emit_AFTER_selectionChanged()
##
##	if error:
##		# Reraise the original exception
##		raise error.__class__, error.__class__(error), sys.exc_info()[2]


def _validate_create_stepfiles(asset, step): # migrate to asset_commands
	"""Assert that asset type has been set, and that asset.path_root is valid if it has been set"""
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

##def _do_create_stepfiles(step, projectdir, filepaths, assetdata):
##	for pth in filepaths:
##		if pth.endswith('.ma'):
##			create_files.create_mayafile(step, projectdir, pth, assetdata)
##		else:
##			# cheap temp solution - we will need to know if this is a file or folder
##			pth.mkdir()



def _taskMenu_assetCommands(parent=None):
	"""
	Asset related commands shown in top of Task summary menu.
	Called by Asset contextmenu when right clicking tasks, and by Task context menu.
	"""
	def launch_file(parent, entity, step):
		mayafile = _get_asset_paths(entities[0], step, default_devfile=True).values()[0][2]
		if not mayafile.exists():
			create_asset_step_files(parent, parent.selected)
		if mayafile.exists():
			print launch_files.launch_mayafile(entity['project'],
			                                   mayafile, execute=True)

	entities = parent.selectedEntities()
	if entities[0]['entity_type']=='Task':
		task = parent.first.sourcedata
		step = task['step']
	else:
		task = parent.first.celldata.value
		step = parent.first.columnConfig.step

	# Set file/folders command to enabled depending on whether things exist or not.
	# We'll have to see if this gets painfully slow
	# create, exists = _get_what_to_create
	files_missing, files_exists = [], []
	assetpaths = _get_asset_paths(entities, step)

	for assetname, (assetdata, step, stepdir) in  assetpaths.items():
		create, exists = create_files._get_what_to_create(stepdir, step, assetname,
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
	               lambda *x: create_asset_step_files(parent, parent.selected),
	               icon = qicons.filetypes.folder,
	               enabled = len(files_missing)>0)

# Auto create both outout folder. Disabled
##def _get_missing_output_folders(entities):
##	missing = []
##	asset_roots = _get_asset_paths(entities, '')
##	output_dirs = []
##	for assetname, (assetdata, step, asset_root) in asset_roots.items():
##		outdir = Path(asset_root, 'output')
##		if not outdir.exists():
##			missing.extend([outdir/'model', outdir/'look'])
##	return missing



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