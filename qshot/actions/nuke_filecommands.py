from __future__ import print_function
import os
import qshot
from qshot.qt import QtGui,QtCore,Qt
import qshot.qt.qthelpers as qth
import qshot.sm.takepaths as take_paths
import qshot.icons2 as qicons
from qshot import Path
import qshot.projectpaths.projectpaths as prp


# TODO: Merge SM and 3d nuke menus
# FIXME: Really not sure where exactly to put this and what to call it
# TODO: Separate Qt stuff and general functionality
# Deleted various old SM stuff (pre-Kardemommeby) ea6876d91bb85d7f19ba24d77ee58c76b6d0a06b

class NukeActions(QtCore.QObject):
	signal_command = QtCore.pyqtSignal(str, object)
	# dbconfig
	nukeVersions = [
		('12.1v1', False, False), ('12.1v1', True, False), ('12.1v1', False, True),
		#('13.2v3',   False, False), ('13.2v3',   True, False), ('13.2v3',   False, True)
	]

	def __init__(self, parent, parent_menu_entity_type, lazy=False):
		super(NukeActions, self).__init__(parent)
		self.menu = parent
		self.first_shot = None
		self.shots = None
		self.comp_files = None
		self.cleanup_files = None
		self.parent_menu_entity_type = parent_menu_entity_type
		self.DICT = self.__dict__

	def refresh(self, entities):
		try:
			self._doRefresh(entities)
		except Exception as err:
			qth.makeAction(self, repr(err))
			qshot.report_exception()

	def _doRefresh(self, entities):
		entity = entities[0]
		project = entity['project']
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

		paths = prp.ProjectPaths(project=self.first_shot['project'],
										 seqname=self.first_shot['seqname'],
										 shotname=self.first_shot['code'])
		self.paths = {
			'comp_dir': paths['compdir'],
			'output_comp_root': paths.get('output_comp')}

		self.comp_files, self.cleanup_files = [], []
		self.comp_dir_exists = self.paths['comp_dir'].exists()

		if self.comp_dir_exists: # 2016-02-15 - fix stupid old Solan hack - from now on comp files MUST be named comp
			self.comp_files     = self.paths['comp_dir'].files('*_comp*.nk')

	def build(self):
		self._createOrLaunchCompActions()
		self.menu.addSeparator()
		if self.first_shot['project']['code']=='kardemommeby':
			qth.makeAction(self.menu, 'Submit Slap Comp',
						   self.submitSlapComp,
						   icon=qicons.qshot.slap.QIcon)
		self.menu.addSeparator()
		self._folderActions()
		self.menu.addSeparator()
		qth.makeAction(self.menu, 'Copy Folder Path',
		               lambda: self.copyFolderPath([self.paths['comp_dir']]),
		               icon=qicons.actions.paste.QIcon)

	def _createOrLaunchCompActions(self):
		icon = qicons.logos.nuke8
		self._makeNukeAction(self.menu, 'comp', icon,
		                     self.comp_files, self.nukeVersions)
		self.menu.addSeparator()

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
		                     self.comp_files, self.nukeVersions)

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

		#enableMkdir = True
		#if self.comp_dir_exists and len(self.sele)
		qth.makeAction(menu, 'Create Comp Folders',
							self.createNukeFolders,
							icon = qicons.folders.folder_open_add)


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
				}
				if args['assist']:
					label = 'Nuke {nuke_version} Assist'.format(**args)
				else:
					label = 'Nuke{nukeXstr} {nuke_version}'.format(**args)

				label = 'Open in ' + label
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

	def createNukeFolders(self):
		created, existing = [], []
		for s in self.shots:
			prpaths = prp.ProjectPaths(project=s['project'],
												seqname=s['seqname'],
												shotname=s['code'])
			compdir = prpaths['compdir']
			if compdir.exists():
				existing.append(compdir)
			else:
				compdir.mkdir()
				created.append(compdir)

		if created and existing:
			msg = 'Created {count_created} folder{s1} - {count_existing} already exist{s2}'
		elif created:
			msg = 'Created {count_created} folder{s1}'
		else:
			msg = 'All folders already exist'

		count_created = len(created)
		count_existing = len(existing)
		s1 = '' if created==1 else 's'
		s2 = '' if existing==1 else 's'
		if created:
			created[0].startfile()

		app = qshot.get_app(self)
 		app.show_info(msg.format(**locals()))

	def copyFolderPath(self, files):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(files[-1])

	def submitSlapComp(self):
		import qshot.actions.run_script as acrun
		acrun.submit_slapcomp(self.first_shot['projectname'],
							  [s['code'] for s in self.shots])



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
	print(cmd)
	subprocess.Popen(cmd, shell=True)


def open_dir(path):
	if not path.exists():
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


def buildNukeMenu(parentMenu, shots, subMenu=False):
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