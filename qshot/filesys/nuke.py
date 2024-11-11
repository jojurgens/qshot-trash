from __future__ import print_function, division
import os
import qshot
from qshot import loggers
LOG = loggers.getLogger(__name__)

def create_nuke_files(what, data, paths, **args):
	from qshot import Path, LoggedInUser
	signature = ''
	shotname = data.get('shotname', data['code'])
	template = ''
	if what == 'comp':
		template = paths['nuke_comp_template']
		target = paths['comp_dir'] / shotname+'_comp_v001_%s.nk' % signature
	elif what=='cleanup':
		template = paths['nuke_cleanup_template']
		target = paths['comp_dir'] / shotname+'_cleanup_v001_%s.nk' % signature
	elif what=='geotrack':
		compdir = Path(paths['comp_dir'])
		if compdir.exists():
			cleanup = compdir.files(shotname+'_cleanup_v*.nk')
			if cleanup:
				template = cleanup[-1]
		if not template:
			template = paths['nuke_geotrack_template']
		target = paths['comp_dir'] / shotname+'_geotrack_v001_%s.nk' % signature

	LOG.info('Create ' + target)

	template.copy(target)
	target.touch()
	return target


def _open_commands(what, filepath, nuke_version=9, nukeX=False, assist=False, beta=False,
				   projectname='', **swallow):
	if what in ('startfile'):
		launch_nukefile(filepath, nuke_version, nukeX, assist, beta=beta, projectname=projectname)
	elif what=='open_compdir':
		open_dir(filepath['comp_dir'])
	elif what=='open_comp_outdir':
		open_dir(filepath['output_comp_root'])
	elif what=='open_platedir':
		open_dir(filepath['plate_dir'].parent.parent)
	elif what=='open_takedir':
		open_dir(filepath['scene_dir'])
	else:
		raise ArithmeticError(what)


def launch_nukefile(filepath, nuke_version=9, nukeX=False, assist=False, beta=False,
					projectname='no_project', **swallow):
	LOG.info('Launch ' + filepath)
	try:
		from qshot.qt import QtGui, QtCore, Qt
		# this no workie
		mainWindow = [x for x in QtGui.QApplication.topLevelWidgets()
		              if isinstance(x, QtGui.QMainWindow)]
		if mainWindow:
			mainWindow[0].setCursor(Qt.BusyCursor)
			QtCore.QTimer.singleShot(3000,
			                         lambda: mainWindow[0].setCursor(Qt.ArrowCursor))
	except AttributeError:
		pass # probably not running in gui in the first place

	import subprocess
	what = 'nuke'
	if nukeX:
		what = 'nukex'
	elif assist:
		what = 'nukeassist'

	cmd = 'qstart {what} {projectname} -file "{filepath}" --NUKE_VERSION {nuke_version}'.format(**locals())
	if nuke_version.startswith('15'):
		cmd += ' -studio dev'
	print(cmd)
	subprocess.Popen(cmd, shell=True)


def open_dir(path):
	LOG.info('Open ' + path)
	if not path.exists():
		from qshot.qt import QtGui
		reply = QtGui.QMessageBox.question(
			parent(),
			'Folder Missing',
			'The folder %s could does not exist. Do you want to create it?'%path,
			QtGui.QMessageBox.Yes | QtGui.QMessageBox.No, QtGui.QMessageBox.No)
		if reply==QtGui.QMessageBox.Yes:
			path.mkdir()
		else:
			return
	path.startfile()