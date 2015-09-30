import os, sys
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.icons2 as qicons2
from qshot import Path
import qshot.qt.qthelpers as qth
import qshot.projectpaths.assetpath as assetpath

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

def get_assetpath(SELF):
	"""Figure out asset path based on qgrid selection"""
	assetdirs = []

	if len(SELF.selected) > 1:
		QtGui.QMessageBox.critical(SELF, 'Please only select only one row')
		return None, None, None, None

	asset = SELF.first.sourcedata
	if asset['entity_type']=='Task':
		from qshot.sql.model import Asset
		asset = Asset.find_one(Asset.id==asset['asset_id'])
		asset = asset.extract()
		task = SELF.first.sourcedata
		step = task['step']
	else:
		task = SELF.first.celldata.value
		if 'step' in SELF.first.columnConfig:
			step = SELF.first.columnConfig.step
		else:
			step = None # when loading from none-task cells

	# -------------------------
	if step=='proxy':
		step = 'model'
	if step=='sim':
		step = 'rig'
		
	fifi = assetpath.assetdir(asset['project_id'], asset['id'], step)
	return asset, task, step, fifi


def create_assetfiles_folders(rootdir, files_create, force_svn_add=False): # move to asset_commands
	svn_add = []
	for entry in files_create:
		print entry.create()
		#if row.sourcedata['step'] != 'design':
		if force_svn_add \
		   or entry.split('.')[-1] in ('ma','mb', 'xgen','yaml', 'py'):
			svn_add.append(entry)

	if svn_add:
		#if 'XX' in __file__:
		rootdir.startfile()
		add_to_svn(svn_add)
##		else:
##			import qshot.programs.subversion as qsvn
##			svnpath = Path(qsvn.__file__).parent / 'svn.py'
##			#start "" "P:/kongsberg_ics/asset/test/testtt/model"
##			#C:\qvisten_pipeline\qshot\qshot\programs\subversion\svn.py "Qshot add" P:/kongsberg_ics/asset/test/testtt/model/dev/testtt_model.ma P:/kongsberg_ics/asset/test/testtt/model/testtt_model.mb
##			#svn = qshot.rootdir +  r"/packages/qsvn/svn.py"
##			cmd = 'start "" "%s"\n' % rootdir
##			cmd += '%s "Qshot add" %s' % (Path(qsvn.__file__).parent / 'svn.py', ' '.join(svn_add))
##
##			try:
##				clipboard = QtGui.QApplication.clipboard()
##				clipboard.setText(cmd)
##			except:
##				pass
##
##			bat = Path().tempfile(suffix='.bat').write(cmd)
##			print bat
##			print cmd
##			bat.startfile()
	else:
		rootdir.startfile()

def add_to_svn(svn_add):
	import qshot.programs.subversion.svn as svn
	client = svn.Client()
	client.add_commit(svn_add, 'Qshot')
	client.commit(svn_add, 'Qshot')
	#Path(str(shortest)).startfile()


def create_assetfiles(widget, rows, create_rootdir=False, error_callback=None):
	if widget:
		widget.setCursor(Qt.BusyCursor)
		QtGui.QApplication.processEvents()
		QtCore.QTimer.singleShot(5000, lambda: widget.setCursor(Qt.ArrowCursor))
	assetdirs = []
	if len(rows)>1:
		_show_error(widget, 'Please only select only one row')
		return

	asset = rows[0].sourcedata

	if asset['entity_type']=='Task':
		from qshot.sql.model import Asset
		asset = Asset.find_one(Asset.id==asset['asset_id'])
		asset = asset.extract()
		task = rows[0].sourcedata
		step = task['step']
	else:
		task = rows[0].celldata.value
		step = rows[0].columnConfig.step

	valid = _create_assetfiles_validate(widget, asset, step, task, rows[0].treeItemx)
	if not valid:
		return

	for row in rows:
		assetdirs.append(assetpath.assetdir(asset['project_id'],
		                                    asset['id'], step))
# dont create sculpt folder
##		if task['step']=='model':
##			folderpath = assetpath.assetdir(task['projectname'], asset['id'], 'sculpt')
##			assetdirs.append(assetpath.assetdir(task['projectname'], asset['id'], 'sculpt'))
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

	# --------------------------------------------------------------------------
	# Error warning, return
	if not files_create and not files_exist:
		_show_error(widget, ('Couldn\'t figure out what needs to be created. '
		                     'Please complain to Jo', error_callback))
		return

	# All files exist, return
	if not files_create:
		message = 'All default files already exist. Nothing to do here.'
		if widget:
			#QtGui.QMessageBox.warning(widget, 'Warning', message, QtGui.QMessageBox.Ok)
			_show_warning(widget, message, error_callback)

		else:
			raise Exception(message)
		return

	message = ''
	if task:
		if task['status'] in ('',None,'wtg'):
			message += ('<font color=yellow>The selected task has not started yet. '
				       'Please double check that you\'ve selected the '
				       'right asset and step.</font><br><br>')
		elif task['status'] == ('omt'):
			message += ('<font color=yellow>The selected task is set to Omit. '
				       'Please double check that you\'ve selected the '
				       'right asset and step.</font><br><br>')

	space = 6
	message += 'The following files and/or folders will be created:<br><br><font color="white">'+(' '*space)
	message += ('<br>'+' '*space).join(sorted(files_create))

	if widget:
		reply = QtGui.QMessageBox.question(widget,
                        'Create Files & Folders', message+'<br><br></font>Do you wanna party?',
	                    QtGui.QMessageBox.No | QtGui.QMessageBox.Yes,
                        QtGui.QMessageBox.Yes)
	# --------------------------------------------------------------------------

	#reply = QtGui.QMessageBox.Yes
	error = None
	if not widget or reply == QtGui.QMessageBox.Yes:
##		shortest = min(files_create, key=len)
##		if '.ma' in shortest or '.mb' in shortest or 'xgen'shortest.isfile():
##			shortest = shortest.widget
		#if '.ma' in shortest or '.mb' in shortest or '.xgen' in shortest or '.py' in shortsshortest.isfile():

		try:
			if widget:
				widget.setCursor(Qt.BusyCursor)
			create_assetfiles_folders(assetdirs[0], files_create)
		except Exception as error:
			if widget:
				from qshot.gui.misc import show_stacktrace
				show_stacktrace(widget, error, 'Damnit')

		# Hacky: pretend stuff was selected in order to refresh subtabs,
		# in case FileBrowser is showing
		if widget:
			widget.setCursor(Qt.ArrowCursor)
			widget._emit_AFTER_selectionChanged()

	if error:
		# Something - most likely adding to Subversion - went wrong.
		# Reraise the original exception so we can see it in the error logging system
		raise error.__class__, error.__class__(error), sys.exc_info()[2] # raise original Exception

DONT_CREATE_IF_NO_TASK = False
def _create_assetfiles_validate(parent, asset, step, task, item): # migrate to asset_commands

	if not task and DONT_CREATE_IF_NO_TASK:
		_show_error(parent, "Some of the selected assets don't have tasks "
		            "on the selected step. Can't continue.")
		return False

	if not asset['type']:
		if not asset['path_root']:
			_show_error(parent, ("Asset type has not been set. "
			                     "Can't figure out path to asset folder."))
			return False
	elif 'subasset' in asset['type'].lower():
		_show_error(parent, "The selected assets is a SubAssets. "
		     "These do not have their own files; they are simply part of the "
		     "main asset. Please only select real assets")

		return False

	if asset['path_root']:
		illegal = [x for x in asset['path_root']\
		           if x in ('<','>','"','|','?','*')]
		if illegal:
			item.cell('path_root').highlightCell(parent.model(), (200,1,1), 4000)
			_show_error(parent, "The Root Folder that has been defined in Qshot for\n"
			           "this  asset contains one of the following illegal characters:\n"
			           "< > : \" | ? *\n\n"
			           "Please correct the Root Folder path, then try again.")
			return False

	#step = task['step']
	if step == 'setdress':
		_show_error(parent, "The SetDress step has not been implemented. Can't continue.")
		return False

	if step == 'proxy':
		_show_error(parent, "The Proxy step is simply the first "
		            "part of the model workflow, so there are no separate proxy files. "
		            "Create files on the Model step if they don't exist. "
		            "Please deselect all Proxy tasks before continuing")
		return False

	if step == 'sim':
		_show_error(parent, "The Sim step does not have it's own files and folders. "
		           "Create files on the Rig step if they don't exist. "
		           "Please deselect all Sim tasks before continuing")
		return False

	if step == 'setdress':
		_show_error(parent, "The SetDress step has not been implemented. "
		           "Please deselect all SetDress tasks before continuing")
		return False

	return True




def _explorerInsideMaya_open_Command(self, fnames):
	from qshot import Path

	if fnames[0].endswith('.mb'):
		from qshot.qt import QtGui
		question = QtGui.QMessageBox.question(self,
                        'Load Maya File' + ['','2323d'][CONFIG.LOCATE],
				        'Maya MB files should never be altered. Do you want to reference it into the current scene instead?',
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



def taskmenu_asset_commands__doThatShit(self, operation):
	"""Called by assetmenu.taskmenu_asset_commands"""
	from qshot.qt import QtGui

	asset, task, step, asspath = get_assetpath(self)
	print 'explorer_loadCommand_fromEntityPage', operation

	if operation == 'open':
		masterfile = asspath.master
		if not masterfile.exists():
			QtGui.QMessageBox.critical(self.parent(),
			                'Error' + ['',' d231'][CONFIG.LOCATE],
			                "The default master file - %s - could not be found"%masterfile,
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

	elif operation == 'open_folder':
		if Path(asspath, 'dev').exists():
			Path(asspath, 'dev').startfile()
		elif asspath.exists():
			asspath.startfile()
		else:
			QtGui.QMessageBox.critical(self.parent(),
			                           'Error' + ['',' 22op'][CONFIG.LOCATE],
			                           'No folder found',
			                           QtGui.QMessageBox.Ok)


	elif operation == 'open_rootdir':
		if asspath.exists():
			asspath.startfile()
		else:
			reply = QtGui.QMessageBox.question(self.parent(),
			            'Error' + ['',' tw72'][CONFIG.LOCATE],
			            'No folder found. \nDo you want to create %s now?' % asspath,
			            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			            QtGui.QMessageBox.No)
			if reply==QtGui.QMessageBox.Yes:
				create_assetfiles_folders(asspath, [asspath], force_svn_add=True)



def explorer_load(operation, files):
	print "explorer_load('%s', %s)" % (operation, files)
	for path in [files[0]]:
		path = Path(path)
		if path.filetype == 'image':
			import apps.maya.tools.texPlate as texPlate
			reload(texPlate)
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
					       '"{path}"').format(**locals())
			else:
				import qshot.programs.maya.scene as scene
				save = scene.savePrompt()
				if save==0:
					return
				command = ('file -f '
				           '-options "{options}" '
				           '-typ "{fileType}" '
				           '-o "{path}"').format(**locals())

			p.mel.eval(command)
			print '-' * 80
			print 'Qshot referenced %s' % path
			print command
			print '-' * 80




def _show_error(parent, text, callback=None):
	QtGui.QMessageBox.critical(parent, 'Error', text, QtGui.QMessageBox.Ok)

def _show_warning(parent, text, callback=None):
	QtGui.QMessageBox.warning(parent, 'Error', text, QtGui.QMessageBox.Ok)