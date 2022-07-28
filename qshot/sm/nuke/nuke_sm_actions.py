from __future__ import print_function
from __future__ import division
import six
import sys

import qshot
import _qshot_bootstrap
from qshot.qt import QtGui,QtCore,Qt
import qshot.qt.qthelpers as qth
import qshot.sm.takepaths as take_paths
import qshot.icons2 as qicons
from qshot import Path


class NukeActions(QtCore.QObject):
	# Nuke Version, NukeX, Nuke Assist -  (9, False,True)
	_nukeVersions = [(9,False, False), (9,True,False), (9,False,True),
	                '',
	                (10,False, False), (10,True,False), (10,False,True),
	                '',
	                (11,False, False), (11,True,False), (11,False,True)]

	def __init__(self, parent, parent_menu_entity_type, lazy=False):
		super(NukeActions, self).__init__(parent)
		self.menu = parent
		self.shot = None
		self.comp_files = None
		self.cleanup_files = None
		self.parent_menu_entity_type = parent_menu_entity_type
		self.DICT = self.__dict__
		self.ERRORS = []

	def build(self):
		if not getattr(self, 'paths', None):
			qth.makeAction(self.menu, 'Nuke Menu Error f0321', enabled=False)
			self.ERRORS.append('missing self.paths')
			return

		if _qshot_bootstrap._IS_NUKE:
			self.nukeCommands()
		self._createOrLaunchCompActions()
		self._createOrLaunchCleanupActions()
		self._createOrLaunchGeotrackActions()
		self._folderActions()

	def nukeCommands(self):
		qth.makeAction(self.menu, "Load Footage",
	                   lambda *x: self.load_footage(),
	                   icon = qicons.logos.nuke8)
		qth.makeAction(self.menu, "Open Template",
	                   lambda *x: self.open_template('comp'),
	                   icon = qicons.logos.nuke8)
		self.menu.addSeparator()


	@qshot.catch_errors
	def refresh(self, entity):
		if entity['entity_type']=='Cut': # CutPage hack 38292
			entity = entity['shot']
		if entity['entity_type'] == 'Shot':
			self.shot = dict((str(k),v) for k,v in entity.items())
		else:
			import qshot.sql.model as m
			table = m.TABLES[entity['entity_type']]
			if entity['entity_type'] in ('Note', 'Take'):
				entity = table.find_one(table.id==entity['id'], joinedload=['shots'])
				self.shot = entity.shots[0].extract()
			else:
				entity = table.find_one(table.id==entity['id'], joinedload=['shot'])
				self.shot = entity.shot.extract()

		self.comp_files, self.cleanup_files, self.geotrack_files = [], [], []
		try:
			self.paths = take_paths.get_paths(**self.shot)
		except Exception as err:
			self.paths = None
			self.comp_dir_exists = False
			qth.makeAction(self.menu,
			               "Error 38382: "+repr(err), enabled=False)
			return

		self.comp_files, self.cleanup_files = [], []
		self.comp_dir_exists = self.paths['comp_dir'].exists()

		if self.comp_dir_exists: # 2016-02-15 - fix stupid old Solan hack - from now on comp files MUST be named comp
			self.comp_files     = self.paths['comp_dir'].files('*_comp*.nk')
			self.geotrack_files = self.paths['comp_dir'].files('*_geotrack*.nk')
			self.cleanup_files  = self.paths['comp_dir'].files('*_cleanup*.nk')

	def _createOrLaunchCompActions(self):
		label = 'Launch Nuke Comp'
		icon = qicons.logos.nuke8
		if not self.comp_files:
			icon = qicons.apps.nuke_new
			label = 'Create/Launch Nuke Comp'
		nukeMenu = QtGui.QMenu(self.menu)
		nukeMenu.setTitle(label)
		nukeMenu.setIcon(icon.QIcon)
		self.menu.addMenu(nukeMenu)

		self._makePathAction(nukeMenu, 'comp', icon,
		                     self.comp_files, self._nukeVersions)

	def _createOrLaunchGeotrackActions(self):
		label = 'Launch Nuke Geotrack'
		icon = qicons.logos.nuke8
		if not self.geotrack_files:
			icon = qicons.apps.nuke_new
			label = 'Create/Launch Nuke Geotrack'
		nukeMenu = QtGui.QMenu(self.menu)
		nukeMenu.setTitle(label)
		nukeMenu.setIcon(icon.QIcon)
		self.menu.addMenu(nukeMenu)

		self._makePathAction(nukeMenu, 'geotrack', icon,
		                     self.geotrack_files, self._nukeVersions)


	def _createOrLaunchCleanupActions(self):
		label = 'Launch Nuke Cleanup'
		icon = qicons.apps.nuke_green
		if not self.cleanup_files:
			icon = qicons.apps.nuke_green_new
			label = 'Create/Launch Nuke Cleanup'
		nukeMenu = QtGui.QMenu(self.menu)
		nukeMenu.setTitle(label)
		nukeMenu.setIcon(icon.QIcon)
		self.menu.addMenu(nukeMenu)

		self._makePathAction(nukeMenu, 'cleanup', icon,
		                     self.cleanup_files, self._nukeVersions)

	def __createResubmitActions(self):
		resubmit_menu = QtGui.QMenu(self.menu)
		if resubmit_menu:
			resubmit_menu.setTitle('Resubmit Comp Renders')
			self.menu.addMenu(resubmit_menu)
			# FIXME 7663 crappy signal_command
			for create_new_version, batch in ([True, True], [True, False], ('',''),
			                                  [False, True], [False, False]):
				if create_new_version=='':
					resubmit_menu.addSeparator()
				else:
					label = '%s (%s)' % (['reuse version', 'new version'][create_new_version],
					                     ['gui','batch'][batch])
					args = {'entities': self.menu.selectedEntities(),
					        'batch': batch,
					        'create_new_version': create_new_version}
					callback =  lambda x, args=args: \
					    self.menu.signal_command.emit('resubmit_comp_render', args)

					qth.makeAction(resubmit_menu, "Resubmit Comp Render - " + label,
					               callback, icon = qicons.apps.qube,
					               enabled = batch)

	def _folderActions(self):
		if not self.paths:
			return
		menu = self.menu
		menu.addSeparator()
		qth.makeAction(menu, "Open Comp Folder",
	                   lambda *x: _open_commands('open_compdir', self.paths),
	                   icon = qicons.folders.folder_nuke,
	                   enabled = self.comp_dir_exists)
		qth.makeAction(menu, "Open Comp Output",
	                   lambda *x: _open_commands('open_comp_outdir', self.paths),
	                   icon = qicons.folders.folder_imseq,
	                   enabled = self.paths['output_comp_root'].exists())
		qth.makeAction(menu, "Open Plate Folder",
	                   lambda *x: _open_commands('open_platedir', self.paths),
	                   icon = qicons.folders.folder_imseq,
	                   enabled = self.paths['plate_dir'].parent.parent.exists())

		if self.parent_menu_entity_type=='Task':
			scene_dir_exists = True
			if 'smunit' not in self.paths['scene_dir']:
				scene_dir_exists = self.paths['scene_dir'].exists()
			qth.makeAction(menu, "Open Take Folder",
		                   lambda *x: _open_commands('open_takedir', self.paths),
		                   icon = qicons.apps.dragon_framefolder_16,
		                   enabled = scene_dir_exists)


	def _makePathAction(self, parentMenu, step, icon, files, nuke_versions):
		for v in nuke_versions:
			if not v:
				parentMenu.addSeparator()
			else:
				args = {'step': step,
				        'widget': parentMenu,
				        'nuke_version': v[0],
				        'nukeXstr': ['','X'][v[1]],
				        'nukeX': v[1],
				        'paths': self.paths,
				        'files': files,
				        'filepath': files[-1] if files else [],
				        'assist': v[2]}
				if args['assist']:
					label = 'Nuke {nuke_version} Assist'.format(**args)
				else:
					label = 'Nuke{nukeXstr} {nuke_version}'.format(**args)
				if not files:
					qth.makeAction(parentMenu, label,
						lambda x, args=args, m=parentMenu: self._createAndLaunch(m, **args),
						icon = icon)
				else:
					args['files'] = files[-1]
					qth.makeAction(parentMenu, label,
						lambda x, args=args: _open_commands('startfile', **args),
						icon = icon)

		qth.makeAction(parentMenu, 'Copy File path',
	        lambda *x: self.copyFolderPath(files),
	        icon = qicons.actions.paste.QIcon)


	def _createAndLaunch(self, parentMenu, step, **args):
##		reply = QtGui.QMessageBox.question(parentMenu,
##	                            'File does not exist',
##	                            'Do you want to create the Nuke file now?',
##	                            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##	                            QtGui.QMessageBox.No)
##		if reply==QtGui.QMessageBox.No:
##			return
		try:
			nukefile = create_nuke_files(step, self.shot, **args)
		except Exception as err:
			QtGui.QMessageBox.critical(parentMenu, 'Error', repr(err),
			                           QtGui.QMessageBox.Ok)
			six.reraise(*sys.exc_info())

		launch_nukefile(nukefile, nuke_version=args['nuke_version'],
		                nukeX=args['nukeX'], assist=args['assist'])

	def copyFolderPath(self, files):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(files[-1])


	def load_footage(self):
		import qshot.sm.nuke.load_takes_comp as load
		load.main(self.shot['projectname'], self.shot['code'], force=True)

	def open_template(self, what='comp'):
		import nuke
		nuke.scriptOpen(r"G:\hakkebakke\footage\templates\hakkebakke_comp_template_v001.nk")




def create_nuke_files(what, data, paths, **args):
	from qshot import Path, LoggedInUser
	signature = LoggedInUser.signature or ''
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
	template.copy(target)
	target.touch()
	return target


def _open_commands(what, filepath, nuke_version=9, nukeX=False, assist=False, **swallow):
	if what in ('startfile'):
		launch_nukefile(filepath, nuke_version, nukeX, assist)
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


def launch_nukefile(filepath, nuke_version=9, nukeX=False, assist=False, **swallow):
	try:
		# this no workie
		mainWindow = [x for x in QtGui.QApplication.instance().topLevelWidgets()
		              if isinstance(x, QtGui.QMainWindow)]
		if mainWindow:
			mainWindow[0].setCursor(Qt.BusyCursor)
			#QtGui.QApplication.processEvents()
			QtCore.QTimer.singleShot(3000,
			                         lambda: mainWindow[0].setCursor(Qt.ArrowCursor))
	except AttributeError:
		pass # probably not running in gui in the first place

	import subprocess

	nukeX = 'X' if (nukeX or assist) else ''
	if assist:
		nuke_version = '%s Assist' % nuke_version
	what = 'Nuke%s %s' % (nukeX, nuke_version)
	if what.endswith('11'):
		# Cheap hack to preserve backwards compatibility on Solan3
		what += ' (Old qscripts)'
	batfile = launcher_config.PROGRAMS['nuke'][what]['execute']

	cmd = r'%s "%s"' % (batfile, filepath)
	print(cmd)
	subprocess.Popen(cmd)


def open_dir(path):
	if not path.exists():
		reply = QtGui.QMessageBox.question(parent(),
	                        'Folder Missing',
	                        'The folder %s could does not exist. Do you want to create it?'%path,
	                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
	                        QtGui.QMessageBox.No)
		if reply==QtGui.QMessageBox.Yes:
			path.mkdir()
		else:
			return
	path.startfile()


def buildMenu(parent, shot, subMenu=False):
	if subMenu:
		nukeMenu = QtGui.QMenu(menu)
		nukeMenu.setTitle('Comp')
		nukeMenu.setIcon(qicons2.logos.nuke8.QIcon)
		menu.addMenu(nukeMenu)
	else:
		nukeMenu = parent
	nukeMenu._nukeActions = NukeActions(nukeMenu, 'Shot')
	if not nukeMenu._nukeActions.ERRORS:
		nukeMenu._nukeActions.refresh(shot)
		nukeMenu._nukeActions.build()
