import sys
import qshot
from qshot import Path
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.QtGui import QMessageBox as qtmsg
from qshot.projectpaths import assetpath2
import create_files

def create_asset_step_files(widget, assetdata, step, task=None, create_rootdir=False):
	"""
	Create asset step folders/files. Called from Task menu and TaskSummary menu.
	This function has been cleaned a bit, but is still kind of a mess.
	"""
	# TODO: Make it work without gui
	# FIXME: Validation is done by asset_actions. Fix later
	widget.setCursor(Qt.BusyCursor)
	QtCore.QTimer.singleShot(5000, lambda: widget.setCursor(Qt.ArrowCursor))

	rootdir = assetpath2.ap2_assetdir_from_entity(assetdata) #, step, default_devfile=False)
	files_create, files_exist = _get_what_to_create(rootdir, step, assetdata['code'])

	# --------------------------------------------------------------------------
	# Error warning, return
	if not files_create and not files_exist:
		Critical(widget, 'Error', ('Couldn\'t figure out what needs to be created. '
		                           'Please complain to Jo', qtmsg.Ok))
		return

	# All files exist, return
	if not files_create:
		message = '<h3>%s</h3>All default files already exist.' % assetdata['code']
		if widget:
			qtmsg.warning(widget, 'Warning', message, qtmsg.Ok)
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
		return

	ma_files = [f for f in files_create if f.endswith('.ma')]
	if ma_files:
		ma_files[0].selectfile()
	else:
		Path(rootdir).startfile()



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