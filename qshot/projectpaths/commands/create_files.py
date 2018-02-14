import qshot
from qshot import Path
import qshot.projectpaths.assetpath2 as assetpath2

##MAYA_ASSET_STARTFILE = '{projectdir}/.config/default_files/asset_startfile.ma'
##MAYA_ASSET_STARTFILE_QSHOT_DEFAULT = ''

def maya_asset_startfile(*x):
	return 'N:/kutoppen/.config/default_files/asset_startfile.ma'

def create_mayafile(step, projectdir, filepath, assetdata=None):
	#startfile = MAYA_ASSET_STARTFILE.format(projectdir=projectdir)
	# temp hack
	startfile = maya_asset_startfile(step, projectdir, filepath, assetdata)

	# Read file and split content at first 'createNode statement, so we can insert some metadata
	header, content = Path(startfile).read().split('\ncreateNode',1)

	# Add fileInfo
	if assetdata:
		header += """\n
// qshot custom data
fileInfo "metadata_version" "1";
fileInfo "executed_first_load" "0";
fileInfo "created_with" "qshot {qshot_version}";
fileInfo "step" "{step}";
fileInfo "projectname" "{projectname}";
fileInfo "project_id" "{project_id}";
fileInfo "entity_type" "Asset";
fileInfo "entity_code" "{assetname}";
fileInfo "entity_id" "{asset_id}";\n
// end of qshot custom data\n""".format(qshot_version = qshot.__detailed_version__,
		                                projectname = assetdata['project']['code'],
		                                project_id = assetdata['project']['id'],
		                                assetname = assetdata['code'],
		                                asset_id = assetdata['id'],
		                                step = step, )
	else:
		header += """
// qshot custom data
fileInfo "qshot_version" "{qshot_version}";
fileInfo "entity_type" "Asset";
fileInfo "step" "{step}";\n
// end of qshot custom data\n""".format(qshot_version = qshot.__detailed_version__,
		                            step = step, )

	content = 'createNode'+content

	Path(filepath).write(header + content)
	Path(filepath).parent.startfile()


def context_create_mayafile(context, filepath):
	create_mayafile(context.step, context.project_root, filepath, context.entity)

##if __name__=='__main__':
##	ASSETDATA = {'code': u'thing2',
##		         'entity_type': 'Asset',
##		         'path_meta': {'ref_exists': None, 'root_exists': False},
##		         'path_ref': u'thing2.mb',
##		         'path_root': u'S:/pipeline/test_projects/qshot_test_project/asset/animal/thing2',
##		         'project': {'code': u'qshot_test_project',
##		                     'id': 943,
##		                     'name': u"The Girl who Ate Hitler's Brain",
##		                     'path_root': u'S:/pipeline/test_projects/qshot_test_project',
##		                     'technique': u'3d',},
##		         'project_id': 943,
##		         'projectname': u'qshot_test_project',
##		         'type': u'Prop',}
##
##	create_mayafile('model', 'S:/pipeline/test_projects/qshot_test_project',
##	                'S:/pipeline/test_projects/qshot_test_project/asset/animal/thing2/model/dev/thing2_model.ma',
##	                ASSETDATA)


def create_asset_step_files(widget, assetdata, step, task=None, create_rootdir=False):
	"""
	Create asset step folders/files. Called from Task menu and TaskSummary menu.
	This function has been cleaned a bit, but is still kind of a mess.
	"""
	# TODO: Make it work without gui
	from qshot.qt import QtCore, QtGui, Qt
	Question, Yes, No = QtGui.QMessageBox.question, QtGui.QMessageBox.Yes, QtGui.QMessageBox.No
	widget.setCursor(Qt.BusyCursor)
	QtCore.QTimer.singleShot(5000, lambda: widget.setCursor(Qt.ArrowCursor))

##	if len(assets)>1:
##		# Just call this function multiple times to create files/folders for several assets
##		for row in assets:
##			create_asset_step_files(widget, [row], create_rootdir=create_rootdir)
##		return

##	if rows[0].sourcedata['entity_type']=='Task':
##		from qshot.sql.model import Asset
##		assetdata = Asset.find_one(Asset.id==rows[0].sourcedata['asset_id']).extract()
##		task = rows[0].sourcedata # fixme: Get rid og qgrid dependency
##		step = task['step']
##	else:
##		assetdata = rows[0].sourcedata
##		task = rows[0].celldata.value # fixme: Get rid og qgrid dependency
##		step = rows[0].columnConfig.step

# validation is done by asset_actions. Fix later
##	# Assert that asset type has been set, and that asset.path_root is valid if it has been set
##	valid, message, column = _validate_create_stepfiles(assetdata, step)
##	if not valid:
####		try:
####			item = rows[0].treeItemx
####			item.cell(column).highlightCell(item.parent().model(), (200,1,1), 4000)
####		except:
####			pass
##		Critical(widget, 'Error', message, QtGui.QMessageBox.Ok)
##		return

	#paths = _get_asset_paths(assetdata, step)
	#rootdir = paths.values()[0][2]

	rootdir = assetpath2.ap2_assetdir_from_entity(assetdata) #, step, default_devfile=False)
	files_create, files_exist = _get_what_to_create(rootdir, step, assetdata['code'])

	# --------------------------------------------------------------------------
	# Error warning, return
	if not files_create and not files_exist:
		Critical(widget, 'Error', ('Couldn\'t figure out what needs to be created. '
		                           'Please complain to Jo', Ok))
		return

	# All files exist, return
	if not files_create:
		message = '<h3>%s</h3>All default files already exist.' % assetdata['code']
		if widget:
			QtGui.QMessageBox.warning(widget, 'Warning', message, Ok)
		else:
			print(message)
		return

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
		reply = Question(widget, 'Create Files & Folders',  message,
		                 QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
		                 QtGui.QMessageBox.Ok)
	# --------------------------------------------------------------------------

	error = None
	if not widget or reply == QtGui.QMessageBox.Ok:
		try:
			#if widget:
			#	widget.setCursor(Qt.BusyCursor)

			for pth in files_create:
				if pth.endswith('.ma'):
					create_mayafile(step, assetdata['project']['path_root'],
					                pth, assetdata)
				else:
					# cheap temp solution - we will need to know if this is a file or folder
					pth.mkdir()

			#_do_create_stepfiles(step, assetdata['project']['path_root'],
			#                     files_create, assetdata)
		except Exception as err:
			if widget:
				import qshot.lib.debug
				qshot.lib.debug.show_stacktrace(widget, err, 'Damnit', raise_exception=False)
			# Reraise the original exception
			widget.setCursor(Qt.ArrowCursor)
			raise type(err), err, sys.exc_info()[2]

##		# Hacky: pretend stuff was selected in order to refresh subtabs,
##		# in case FileBrowser is showing
##		if widget:
##			widget.setCursor(Qt.ArrowCursor)
##			widget._emit_AFTER_selectionChanged()

def _get_what_to_create(assetdir, step, assetname, default_create=True):
	default_files   = assetpath2.ap2_default_files(  assetdir, step, assetname, default_create=True)
	default_folders = assetpath2.ap2_default_folders(assetdir, step, assetname, default_create=True)

	# cheap hack to simpifly list
	if (default_files and step!='design'
	    and (len(default_folders) == 1
	         and all([x.startswith(default_folders[0]) for x in default_files]))):
		filesfolders = default_files
	else:
		filesfolders = sorted(default_folders + default_files)
	filesfolders = map(Path, filesfolders)

	create, exists = [], []
	for f in filesfolders:
		if f.exists():
			exists.append(f)
		else:
			create.append(f)
	return create, exists