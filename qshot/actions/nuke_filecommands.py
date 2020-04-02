import qshot
from qshot.qt import QtGui,QtCore,Qt
import qshot.qt.qthelpers as qth
import qshot.programs.dragon.paths as take_paths
import qshot.icons2 as qicons
from qshot import Path

try:
	import qshot.apps.qtray.launcher_config as launcher_config
except:
	import sys
	sys.path.insert(0, r'C:\qvisten_pipeline\qshot\packages\qtray\qtray')
	import launcher_config
	sys.path.pop(0)


# TODO: Merge SM and 3d nuke menus
# FIXME: Really not sure where exactly to put this and what to call it
# TODO: Separate Qt stuff and general functionality

class NukeActions(QtCore.QObject):
	signal_command = QtCore.pyqtSignal(str, object)
	# dbconfig
	_nukeVersions_sm = [#(9,False, False), (9,True,False), (9,False,True),
	                    #'',
	                    #(10,False, False), (10,True,False), (10,False,True),
	                    #'',
	                    (11,False, False), (11,True,False), (11,False,True)]

	_nukeVersions = [
	                (11,False, False), (11,True,False), (11,False,True),
	                #'',
	                #(10,False, False), (10,True,False), (10,False,True),
	                ]
	_nukeVersions_11 = [
	                (11,False, False), (11,True,False), (11,False,True)
	                ]

	def __init__(self, parent, parent_menu_entity_type, lazy=False):
		super(NukeActions, self).__init__(parent)
		self.menu = parent
		self.first_shot = None
		self.shots = None
		self.comp_files = None
		self.cleanup_files = None
		self.stopMotion = None
		self.parent_menu_entity_type = parent_menu_entity_type
		self.DICT = self.__dict__

	@qshot.catch_errors
	def refresh(self, entities):
		entity = entities[0]
		self.stopMotion = entity['project']['technique'] == 'Stop Motion'
		if entity['entity_type']=='Cut': # CutPage hack 38292
			entity = entity['shot']
		if entity['entity_type'] == 'Shot':
			# Refactoring this to work with all selected shots, not just first one
			self.first_shot = dict((str(k),v) for k,v in entity.items())
			self.shots = []
			for s in entities:
				self.shots.append(dict((str(k),v) for k,v in s.items()))
		else:
			import qshot.sql.model as m
			table = m.TABLES[entity['entity_type']]
			if entity['entity_type'] in ('Note', 'Take'):
				entity = table.find_one(table.id==entity['id'], joinedload=['shots'])
				self.first_shot = entity.shots[0].extract()
			else:
				entity = table.find_one(table.id==entity['id'], joinedload=['shot'])
				self.first_shot = entity.shot.extract()

		self.comp_files, self.cleanup_files, self.geotrack_files = [], [], []

		import qshot.projectpaths.projectpaths as prp
		paths = prp.ProjectPaths(project=self.first_shot['project'],
	                             seqname=self.first_shot['seqname'],
	                             shotname=self.first_shot['code'])
		self.paths = {'comp_dir': paths['compdir'],
	                  'output_comp_root': paths.get('output_comp')}
		#except Exception as err:
		#	self.paths = None
		#	self.comp_dir_exists = False
		#	qth.makeAction(self.menu,
		#	               "Error 38382: "+repr(err), enabled=False)
		#	return

		self.comp_files, self.cleanup_files = [], []
		self.comp_dir_exists = self.paths['comp_dir'].exists()

		if self.comp_dir_exists: # 2016-02-15 - fix stupid old Solan hack - from now on comp files MUST be named comp
			self.comp_files     = self.paths['comp_dir'].files('*_comp*.nk')
			self.geotrack_files = self.paths['comp_dir'].files('*_geotrack*.nk')
			self.cleanup_files  = self.paths['comp_dir'].files('*_cleanup*.nk')

	def build(self):
		if self.stopMotion:
			self._sm_createOrLaunchCompActions()
			self._sm_createOrLaunchCleanupActions()
			self._sm_createOrLaunchGeotrackActions()
		else:
			self._createOrLaunchCompActions()
		self.menu.addSeparator()
		self._createQubeSubmitActions()
		self.menu.addSeparator()
		self._folderActions()
		self.menu.addSeparator()
		qth.makeAction(self.menu, 'Copy Folder Path',
		               lambda: self.copyFolderPath([self.paths['comp_dir']]),
		               icon=qicons.actions.paste.QIcon)


	def nukeVersions(self):
		# dbconfig
		if self.stopMotion:
			return self._nukeVersions_sm
		elif self.first_shot['projectname'] == 'kutoppen':
			return self._nukeVersions_11
		else:
			return self._nukeVersions


	def _createOrLaunchCompActions(self):
		icon = qicons.logos.nuke8
		self._makeNukeAction(self.menu, 'comp', icon,
		                     self.comp_files, self.nukeVersions())
		self.menu.addSeparator()
		##self._makeNukeAction(self.menu, 'comp', icon,
		##                     self.comp_files, self.nukeVersions(),
		##                     beta = True)


	def _sm_createOrLaunchCompActions(self):
		label = 'Launch Nuke Comp'
		icon = qicons.logos.nuke8
		if not self.comp_files:
			icon = qicons.apps.nuke_new
			label = 'Create/Launch Nuke Comp'
		nukeMenu = QtGui.QMenu(self.menu)
		nukeMenu.setTitle(label)
		nukeMenu.setIcon(icon.QIcon)
		self.menu.addMenu(nukeMenu)

		self._makeNukeAction(nukeMenu, 'comp', icon,
		                     self.comp_files, self.nukeVersions())

	def _sm_createOrLaunchGeotrackActions(self):
		label = 'Launch Nuke Geotrack'
		icon = qicons.logos.nuke8
		if not self.geotrack_files:
			icon = qicons.apps.nuke_new
			label = 'Create/Launch Nuke Geotrack'
		nukeMenu = QtGui.QMenu(self.menu)
		nukeMenu.setTitle(label)
		nukeMenu.setIcon(icon.QIcon)
		self.menu.addMenu(nukeMenu)

		self._makeNukeAction(nukeMenu, 'geotrack', icon,
		                     self.geotrack_files, self.nukeVersions())


	def _sm_createOrLaunchCleanupActions(self):
		label = 'Launch Nuke Cleanup'
		icon = qicons.apps.nuke_green
		if not self.cleanup_files:
			icon = qicons.apps.nuke_green_new
			label = 'Create/Launch Nuke Cleanup'
		nukeMenu = QtGui.QMenu(self.menu)
		nukeMenu.setTitle(label)
		nukeMenu.setIcon(icon.QIcon)
		self.menu.addMenu(nukeMenu)

		self._makeNukeAction(nukeMenu, 'cleanup', icon,
		                     self.cleanup_files, self._nukeVersions_sm)


	def _createQubeSubmitActions(self):
		app = qshot.core.get_app_from_parent(self.parent())
		qth.makeAction(self.menu, "Submit Slap Comp",
		               lambda: submit_slapcomp_render(self.parent(), self.shots),
		               icon=qicons.qshot.slap)
		qth.makeAction(self.menu, "Resubmit Comp Render",
	                   lambda: resubmit_comp_render(self.parent(), self.shots),
	                   icon=qicons.apps.qube)
# submenu w multiple options
##	def _createQubeSubmitActions(self):
##		resubmit_menu = QtGui.QMenu(self.menu)
##		if resubmit_menu:
##			resubmit_menu.setTitle('Resubmit Comp Renders')
##			self.menu.addMenu(resubmit_menu)
##			# FIXME 7663 crappy signal_command
##			##for create_new_version, batch in ([True, True], [True, False], ('',''),
##			##                                  [False, True], [False, False]):
##			for create_new_version, batch in ([True, True], [False, True]):
##				if create_new_version=='':
##					resubmit_menu.addSeparator()
##				else:
##					label = '%s (%s)' % (['reuse version', 'new version'][create_new_version],
##					                     ['gui','batch'][batch])
##					oldNewVersion = 'New Version' if create_new_version else 'Overwite'
##					args = {'entities': [self.shot],
##					        'batch': batch,
##					        'create_new_version': create_new_version}
##					callback =  lambda x, args=args: \
##					    self.signal_command.emit('resubmit_comp_render', args)
##
##					qth.makeAction(resubmit_menu, "Resubmit Comp Render (%s)" % oldNewVersion,
##					               callback, icon = qicons.apps.qube,
##					               enabled = batch)

	def _folderActions(self):
		if not self.paths:
			return
		menu = self.menu
		qth.makeAction(menu, "Open Comp Folder",
	                   lambda *x: _open_commands('open_compdir', self.paths),
	                   icon = qicons.folders.folder_nuke,
	                   enabled = self.comp_dir_exists)
		qth.makeAction(menu, "Open Comp Output",
	                   lambda *x: _open_commands('open_comp_outdir', self.paths),
	                   icon = qicons.folders.folder_imseq,
	                   enabled = self.paths['output_comp_root'].exists())
		if self.stopMotion:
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


	def _makeNukeAction(self, parentMenu, step, icon, files, nuke_versions, beta=False):
		# if beta is True, launches with arg 'NukeX 11-beta'. This must be enabled in LaundherConfig
		# We'll keep it for a while in case we need it.
		for v in nuke_versions:
			if not v:
				parentMenu.addSeparator()
			else:
				if v[0] >= 11:
					icon = qicons.logos.nuke7.QIcon # yellow icon
				else:
					icon = qicons.logos.nuke8.QIcon # red icon
				args = {'step': step,
				        'widget': parentMenu,
				        'nuke_version': v[0],
				        'nukeXstr': ['','X'][v[1]],
				        'nukeX': v[1],
				        'paths': self.paths,
				        'files': files,
				        'filepath': files[-1] if files else [],
				        'assist': v[2],
						'projectname': self.first_shot['projectname']
				        #'beta': beta
				}
				if args['assist']:
					label = 'Nuke {nuke_version} Assist'.format(**args)
				else:
					label = 'Nuke{nukeXstr} {nuke_version}'.format(**args)
				if beta:
					label += ' (QNuke Beta)'
##				qth.makeAction(parentMenu, self.paths['comp_dir'])
				label = 'Open in ' + label
				if not files and self.stopMotion:
					# Create nuke file, then launch it. Stop Motion only
					qth.makeAction(parentMenu, label,
						lambda x, args=args, m=parentMenu: self._createAndLaunch(m, **args),
						icon = icon)
				else:
					if not files:
						qth.makeAction(parentMenu, label,
						               icon=icon, enabled=False)
					else:
						args['files'] = files[-1]
						qth.makeAction(parentMenu, label,
						               lambda x, args=args: _open_commands('startfile', **args),
						               icon = icon)

	def _createAndLaunch(self, parentMenu, step, **args):
##		reply = QtGui.QMessageBox.question(parentMenu,
##	                            'File does not exist',
##	                            'Do you want to create the Nuke file now?',
##	                            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##	                            QtGui.QMessageBox.No)
##		if reply==QtGui.QMessageBox.No:
##			return
		nukefile = create_nuke_files(step, self.first_shot, **args)
		launch_nukefile(nukefile, nuke_version=args['nuke_version'],
		                nukeX=args['nukeX'], assist=args['assist'])

	def copyFolderPath(self, files):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(files[-1])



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
	what = 'nuke'
	if nukeX:
		what = 'nukex'
	elif assist:
		what = 'nukeassist'

	env_script = r'S:\pipeline\qscripts\studio\studio-qshotdeploy\studio\environment\environment.py'
	cmd = 'python {env_script} {what} {projectname} -file "{filepath}"'.format(**locals())
	print cmd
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


def buildNukeMenu(parentMenu, shots, subMenu=False, stopMotion=False):
	if subMenu:
		nukeMenu = QtGui.QMenu(parentMenu)
		nukeMenu.setTitle('Nuke')
		nukeMenu.setIcon(qicons.logos.nuke7.QIcon)
		parentMenu.addMenu(nukeMenu)
	else:
		nukeMenu = parent
	nukeMenu._nukeActions = NukeActions(nukeMenu, 'Shot')
	nukeMenu._nukeActions.refresh(shots)
	nukeMenu._nukeActions.build()
	return nukeMenu


"""
			if qshot.EXECUTABLE == 'nuke':
				self.addSeparator()
				qth.makeAction(menu, "Load Footage",
					           lambda *x: load_footage(self),
					           icon = qicons.logos.nuke8)
				qth.makeAction(menu, "Open Template",
					           lambda *x: open_template('comp'),
					           icon = qicons.logos.nuke8)

	def load_footage(self):
		data = self.firstEntity()
		import qshot.sm.nuke.load_takes_comp as load
		load.main(data['projectname'], data['code'])

	def open_template(self, what='comp'):
		import nuke
		nuke.scriptOpen(r"G:\hakkebakke\footage\templates\hakkebakke_comp_template_v001.nk")
"""

# Dont bother signalling all the way up to app with this.
# Need a more sensible way of doing this anyway
def submit_slapcomp_render(parent, entities):
	import qshot.entities.shot.page.shot_actions as actions
	actions.submit_slapcomp(parent, entities=entities)

def resubmit_comp_render(app, entities):
	app = qshot.core.get_app_from_parent(parent)
	import qshot.programs.nuke.resubmit_comp_render as resubmit
	resubmit.resubmit_comp_render(app, entities)