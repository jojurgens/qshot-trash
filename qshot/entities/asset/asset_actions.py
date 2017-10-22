import os, sys
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.icons2 as qicons2
from qshot import Path
import qshot.qt.qthelpers as qth
import qshot.projectpaths.assetpath as assetpath
import qshot.lib.debug

"""
from PySide import QtGui
menu = QtGui.QMenu()
menu.setTitle('aadsds')
menu.addAction('Reference')
menu.addAction('Open')
menu.addAction('Import')
menu.exec_(QtGui.QCursor.pos())
"""
from qshot.qt import QtGui

"""
	elif operation == 'open_rootdir':
		if asspath.exists():
			asspath.startfile()
		else:
			reply = QtGui.QMessageBox.question(self.parent(),
			            'Error' + ['',' tw72'][CONFIG.LOCATE],
			            'No folder found. Do you want to create %s now?' % asspath,
			            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			            QtGui.QMessageBox.No)
			if reply==QtGui.QMessageBox.Yes:
				create_assetfiles_folders(asspath, [asspath], force_svn_add=True)
"""

def getAssetPath2(self):
	raise qshot.FUCK_THIS_SHIT('this method is outdated') # make it work with _getTaskFromSelection
	paths = {}
	for row in self.selectedRows():
		asset, task, step = _getTaskFromSelection([row])
		entity = row.sourcedata
		if entity['entity_type']=='Task':
			import qshot.api.db as db
			asset = db.execute('SELECT code from Asset WHERE id=%i' % entity['asset_id'])
			asset['id'] = entity['asset_id']
			step = entity['step']
		else:
			asset = entity
			if 'step' in row.columnConfig:
				step = row.columnConfig.step
			else:
				step = None # when called from none-task cells

		# -------------------------
		if step=='proxy':
			step = 'model'
		if step=='sim':
			step = 'rig'

		path = assetpath.assetdir(entity['project_id'],
		                          asset['id'], step)
		paths[asset['code']] = [asset, step, path]
	return paths


def get_assetpath(SELF, selectedRows=None):
	"""Figure out asset path based on qgrid selection"""
	assetdirs = []
	selectedRows = selectedRows or SELF.selected

	if len(selectedRows) > 1:
		QtGui.QMessageBox.critical(SELF, 'Error',
	                           'Please select only one row',
	                           QtGui.QMessageBox.Ok, )
		return None, None, None, None

	asset, task, step = _getTaskFromSelection(selectedRows)
	asspath = assetpath.assetdir(asset['project_id'], asset['id'], step)
	return asset, task, step, asspath

def _getTaskFromSelection(selectedRows):
	asset = selectedRows[0].sourcedata
	if asset['entity_type']=='Task':
		from qshot.sql.model import Asset
		asset = Asset.find_one(Asset.id==asset['asset_id'])
		asset = asset.extract()
		task = selectedRows[0].sourcedata
		step = task['step']
	else:
		item = selectedRows[0]['treeItemx']
		columnConfig = selectedRows[0]['kolumnConfig']
		task = item.itemGet2019(columnConfig.code, 'value')
		step = columnConfig.get('step', None)
		if not step:
			step# when loading from none-task cells

	# -------------------------
	if step=='proxy':
		step = 'model'
	if step=='sim':
		step = 'rig'
	return asset, task, step

def openAssetFolders(self, paths=None):
	# refactor of get_assetpath that supports more than one asset at the same time
	paths = getAssetPath2(self)

	if len(paths)>10:
		reply = QtGui.QMessageBox.question(self.parent(),
			            'That\'s a lot',
			            'Are you sure you want to open %i folders?' % len(paths),
			            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			            QtGui.QMessageBox.Yes)
		if reply == QtGui.QMessageBox.No:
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
		    'message':     ('Some folders could not be found:' if exists\
		                    else 'No folder found:'),
		    's':           ['','s'][len(missing)>1],
		    'it_them':     ['it','them'][len(missing)>1]}
		message_str = ('{message}:\n{missing_str}\n\n'
		           'Do you want to create {it_them} now?').format(**message)
		#if len(missing) == 1:
		reply = QtGui.QMessageBox.question(self,
	                'Error' + ['',' tw72'][CONFIG.LOCATE],  message_str,
	                QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
	                QtGui.QMessageBox.Yes)

		if reply==QtGui.QMessageBox.Yes:
			for f in missing:
				f[2].mkdir()
				f[2].startfile()


def create_assetfiles_folders(rootdir, files_create, force_svn_add=False): # move to asset_commands
	for entry in files_create:
		print entry.create()
	rootdir.startfile()
##		#if row.sourcedata['step'] != 'design':
##		if force_svn_add \
##		   or entry.split('.')[-1] in ('ma','mb', 'xgen','yaml', 'py'):
##			svn_add.append(entry)

##	if svn_add:
##		#if 'XX' in __file__:
##		rootdir.startfile()
##		try:
##			revision = add_to_svn(svn_add)
##		except ImportError as err:
##			raise ImportError, ('Failed to load Subversion extension. '
##			                    'Please add and commit manually'), sys.exc_info()[2]
##		except Exception as err:
##			raise type(err), ('Adding files to Subversion failed. '
##			                  'Please add and commit manually'), sys.exc_info()[2]
##
####		else:
####			import qshot.programs.subversion as qsvn
####			svnpath = Path(qsvn.__file__).parent / 'svn.py'
####			#start "" "P:/kongsberg_ics/asset/test/testtt/model"
####			#C:\qvisten_pipeline\qshot\qshot\programs\subversion\svn.py "Qshot add" P:/kongsberg_ics/asset/test/testtt/model/dev/testtt_model.ma P:/kongsberg_ics/asset/test/testtt/model/testtt_model.mb
####			#svn = qshot.ROOT +  r"/packages/qsvn/svn.py"
####			cmd = 'start "" "%s"\n' % rootdir
####			cmd += '%s "Qshot add" %s' % (Path(qsvn.__file__).parent / 'svn.py', ' '.join(svn_add))
####
####			try:
####				clipboard = QtGui.QApplication.clipboard()
####				clipboard.setText(cmd)
####			except:
####				pass
####
####			bat = Path().tempfile(suffix='.bat').write(cmd)
####			print bat
####			print cmd
####			bat.startfile()
##	else:
##		rootdir.startfile()



##def add_to_svn(svn_add):
##	import qshot.programs.subversion.svn as svn
##	client = svn.Client()
##	client.add_commit(svn_add, 'Qshot')
##	return client.commit(svn_add, 'Qshot')


def create_assetfiles(widget, rows, create_rootdir=False, error_callback=None):
	if widget:
		widget.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(5000, lambda: widget.setCursor(Qt.ArrowCursor))

	if len(rows)>1:
		#_show_error(widget, 'Please only select only one row')
		for row in rows:
			create_assetfiles(widget, [row], create_rootdir=create_rootdir,
			                  error_callback=error_callback)
		return

	assetdata, task, step = _getTaskFromSelection(rows)

	valid, message, column = _create_assetfiles_validate(assetdata, step)
	if not valid:
		# getRowCell is deprecated, and highlightCell doesnt work. So there you have it
##		try:
##			item = rows[0].treeItemx
##			#item.getRowCell(column).highlightCell(item.parent().model(), (200,1,1), 4000)
##		except:
##			pass
		QtGui.QMessageBox.critical(widget, 'Error', message,
		                           QtGui.QMessageBox.Ok)
		return

	try:
		rootdir = assetpath.assetdir(assetdata['project_id'],
		                             assetdata['id'], step)
	except Exception as err:
		qshot.lib.debug.show_stacktrace(widget, err)

	files_create, files_exist = _get_what_to_create(rootdir)

	# --------------------------------------------------------------------------
	# Error warning, return
	if not files_create and not files_exist:
		_show_error(widget, ('Couldn\'t figure out what needs to be created. '
		                     'Please complain to Jo', error_callback))
		return

	# All files exist, return
	if not files_create:
		message = '<h3>%s</h3>All default files already exist.' % assetdata['code']
		if widget:
			_show_warning(widget, message, error_callback)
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
	message += ('<br>'+' '*space).join(sorted(files_create))

	if widget:
		reply = QtGui.QMessageBox.question(widget,
                        'Create Files & Folders',  message,
	                    QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
                        QtGui.QMessageBox.Ok)
	# --------------------------------------------------------------------------

	error = None
	if not widget or reply == QtGui.QMessageBox.Ok:
		try:
			if widget:
				widget.setCursor(Qt.BusyCursor)
			create_assetfiles_folders(rootdir, files_create)
		except Exception as err:
			if widget:
				qshot.lib.debug.show_stacktrace(widget, err, 'Damnit', raise_exception=False)
			raise type(err), err, sys.exc_info()[2]

		# Hacky: pretend stuff was selected in order to refresh subtabs,
		# in case FileBrowser is showing
		if widget:
			widget.setCursor(Qt.ArrowCursor)
			widget._emitSelectionChange('after', caller='create_assetfiles')

	if error:
		# Something - most likely adding to Subversion - went wrong.
		# Reraise the original exception
		raise error.__class__, error.__class__(error), sys.exc_info()[2]

def _get_what_to_create(assetdirs):
	if isinstance(assetdirs, basestring):
		assetdirs = [assetdirs]
	files_create = []
	files_exist = []
	files_create = []
	files_exist = []
	for ass in assetdirs:
		all_files_dirs = ass.default_files() + ass.default_dirs()
		for f in all_files_dirs:
			if f.exists():
				files_exist.append(f)
			else:
				files_create.append(f)
	return files_create, files_exist


DONT_CREATE_IF_NO_TASK = False
def _create_assetfiles_validate(asset, step): # migrate to asset_commands

##	if not task and DONT_CREATE_IF_NO_TASK:
##		message = ("Some of the selected assets don't have tasks on the selected step.")
##		return 0, message, ''

	if not asset['type'] and not asset['path_root']:
			message = ("Asset type has not been set. "
			           "Can't figure out path to asset folder.")
			return False, message, 'type'

##	elif 'subasset' in asset['type'].lower(): # knutsen only
##		_show_error(parent, "The selected assets is a SubAssets. "
##		     "These do not have their own files; they are simply part of the "
##		     "main asset. Please only select real assets")
##
##		return False

	if asset['path_root']:
		illegal = [x for x in asset['path_root']
		           if x in list('<>"|?*')]\
		    or ':' in asset['path_root'][2:]

		if illegal :
			message = ("The Root Folder that has been defined in Qshot for\n"
			           "this asset contains one of the following illegal characters:\n"
			           "< > : \" | ? : *\n\n"
			           "Please correct the Root Folder path, then try again.")
			return False, message, 'path_root'

	#step = task['step']
	if step == 'setdress':
		message = "The SetDress step has not been implemented."
		return False, message, 'task:setdress'

	if step == 'proxy':
		message = ("The Proxy step is simply the first "
				   "part of the model workflow, so there are no separate proxy files. "
				   "Create files on the Model step if they don't exist.")
		return False, message, 'task:proxy'

	if step == 'sim':
		message = ("The Sim step does not have it's own files and folders. "
		           "Create files on the Rig step if they don't exist.")
		return False, message, 'task:sim'

	return True, '', ''




def _explorerInsideMaya_open_Command(self, fnames):
	from qshot import Path

	if fnames[0].endswith('.mb'):
		from qshot.qt import QtGui
		question = QtGui.QMessageBox.question(self,
                        'Load Maya File' + ['','2323d'][CONFIG.LOCATE],
				        'Maya MB files should never be altered.\nDo you want to reference it into the current scene instead?',
		                QtGui.QMessageBox.No | QtGui.QMessageBox.Yes,
		                QtGui.QMessageBox.Yes)
		if question==QtGui.QMessageBox.Yes:
			explorer_load('reference', fnames)
		else:
			print 'Suit yourself'
			explorer_load('open', fnames)
		return True

	elif fnames[0].endswith('.ma'):
		explorer_load('open', fnames)
		return True

	elif Path(fnames[0]).filetype == 'image':
		explorer_load('texPlane', fnames)
		return True



def taskmenu_asset_commands__doThatShit(self, operation, selectedRows=None):
	"""Called by assetmenu.taskmenu_asset_commands"""
	if operation == 'open_rootdir':
		openAssetFolders(self)
		return
	if operation == 'open_folder':
		for row in self.selected:
			taskmenu_asset_commands__doThatShit(self, 'open_single_folder', [row])
		return

	from qshot.qt import QtGui

	asset, task, step, asspath = get_assetpath(self, selectedRows)
	if (asset, task, step, asspath) == (None,None,None,None):
		return
	print 'explorer_loadCommand_fromEntityPage', operation

	if operation == 'open':
		masterfile = asspath.master
		if not isinstance(masterfile, basestring):
			print masterfile # https://rollbar.com/Svinehuset/Qshot/items/1855/
		if not masterfile.exists():
			QtGui.QMessageBox.critical(self.parent(),
			                'Error' + ['',' d231'][CONFIG.LOCATE],
			                "The default dev file - %s - could not be found"%masterfile,
			        QtGui.QMessageBox.Ok)
		else:

##			QtGui.QMessageBox.information(self.parent(), 'Fuck Yeah',
##			                              masterfile,
##			                              QtGui.QMessageBox.Ok)

			if 'maya' in sys.executable.lower():
				explorer_load('open', [masterfile])
			else:
				explorer_load('launch', [masterfile])

	elif operation == 'reference':
		publishfile = asspath.published
		if not publishfile.exists():
			QtGui.QMessageBox.critical(self.parent(), 'Error',
			            "The default published file - %s - could not be found",
			            QtGui.QMessageBox.Ok)
		else:
##			QtGui.QMessageBox.information(self.parent(),
##			                              'Fuck Yeah', publishfile,
##			                              QtGui.QMessageBox.Ok)
			explorer_load('reference', [publishfile])

	elif operation == 'open_single_folder':
		if Path(asspath, 'dev').exists():
			Path(asspath, 'dev').startfile()
		elif asspath.exists():
			asspath.startfile()
		else:
			QtGui.QMessageBox.critical(self.parent(),
			                           'Error' + ['',' 22op'][CONFIG.LOCATE],
			                           'No folder found:\n%s' % asspath,
			                           QtGui.QMessageBox.Ok)






def explorer_load(operation, files):
	print "explorer_load('%s', %s)" % (operation, files)
	for path in [files[0]]: # load image unto poly plane - only when inside Maya
		path = Path(path)
		pathstr = unicode(path).replace('\\','/')
		if path.filetype == 'image':
			import apps.maya.tools.texPlate as texPlate
			texPlate.create(str(path))
			texPlate.TexPlate()

		elif operation=='launch':
			os.startfile(path)

		else:
			fileType = path.ext.lower()[1:]
			fileType = ('mayaBinary','mayaAscii')[fileType=='ma']
			loadReferenceDepth = 'all'
			mergeNamespacesOnClash = 'false'
			namespace = path.stem
			options = "v=0"

			if operation == 'reference':
				command = ('file -r -type "{fileType}" -gl '
					       '-loadReferenceDepth "{loadReferenceDepth}" '
					       '-mergeNamespacesOnClash false '
					       '-namespace "{namespace}" '
					       '-options "{options}" '
					       '"{pathstr}"').format(**locals())

			elif operation=='import':
				import pymel.core as pc
				pc.importFile(str(filepath),
					          namespace=namespace,
					          ignoreVersion=True)

			else:
				import qshot.programs.maya.scene as scene
				save = scene.savePrompt()
				if save==0:
					return
				command = ('file -f '
				           '-options "{options}" '
				           '-typ "{fileType}" '
				           '-o "{pathstr}"').format(**locals())
			import pymel.all as p
			p.mel.eval(command)
			print '-' * 80
			print 'Qshot referenced %s' % path
			print command
			print '-' * 80




def _show_error(parent, text, callback=None):
	QtGui.QMessageBox.critical(parent, 'Error', text, QtGui.QMessageBox.Ok)

def _show_warning(parent, text, callback=None):
	QtGui.QMessageBox.warning(parent, 'Warning', text, QtGui.QMessageBox.Ok)