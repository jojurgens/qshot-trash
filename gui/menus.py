#!/usr/bin/python
# -*- coding: utf-8-*-

# knut
import os, sys
import time
from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qu
from qshot.qt import Qt
QtCore, QtGui = Qc, Qu

import qshot.qt.icons as qicons
from qshot.qt.qthelpers import makeAction
from qshot.qgrid.menus import BaseMenu
import qshot.loggers
import qshot.config as CONFIG
import qshot.config_tasks


class ViewContextMenu(BaseMenu):
	play = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export = QtCore.pyqtSignal()
	export_data = QtCore.pyqtSignal(str)
	send_mail = QtCore.pyqtSignal(unicode)
	refresh_thumbnails = QtCore.pyqtSignal(bool)
	sig_reload_data = QtCore.pyqtSignal()
	show_panel = QtCore.pyqtSignal(unicode)
	show_error = QtCore.pyqtSignal(unicode, unicode)
	switch_to = QtCore.pyqtSignal(unicode)

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def __init__(self, parent, position):
		super(ViewContextMenu, self).__init__(parent)
		self.__debug('')

		self.selected = parent.getSelected()
		self.single = len(self.selected)==1
		self.first = self.selected and self.selected[0] or {}

		if self.first: # hack
			self.data = self.first.sourcedata
			self.type = self.data['type']
		else:
			self.data = {}
			self.type = 'unknown type'
		self.setup_menu()

	#def add_column_specific_actions(self):
	#	'''Show extra menu items if it is defined for selected column'''


	def setup_menu(self):
		self.__debug('')
		if self.type == 'Render':
			return

		somethingSelected = len(self.selected)>0
		if somethingSelected and self.first.columnConfig['datatype']=='image':
			self.setup_thumbnail_actions()
			self.addSeparator()

		if self.type in ('Shot','Take'):
			self.setup_rv_actions(somethingSelected) # only if shot!

##		sourcedata = self.first.sourcedata
##		if sourcedata['projectname']=='solan' and sourcedata['type']=='Shot':
##			self.addSeparator()
##			#def bababa():
##			#	self.switch_to.emit('Take')
##			self.makeAction('Show Selected in Takes Page',
##			                lambda: self.switch_to.emit('Take'),
##		                    qicons.arrow.thin_right_12,
##		                    enabled=somethingSelected)
##			self.addSeparator()


		if somethingSelected:
			self.addSeparator()
##			if self.type in ('Sequence', 'Shot','Take'):
##				self.setup_mail_action()
##			self.addSeparator()
			#try:
			#try:
			self.setup_path_actions()
			#except:
			#	self.makeAction('Path Error', None, qicons.firebug)

		self.addSeparator()

##		if self.type=='Shot':
##			if self.first['sourcedata']['projectname']=='solan':
##				self.makeAction('Show Take Info',
##			                 lambda: self.show_panel.emit('take'),
##			                 qicons.view.thumb_and_text)
##				self.addSeparator()
##			else:
##				self.makeAction('Show Render Info',
##					             lambda: self.show_panel.emit('render'),
##					             qicons.view.thumb_and_text)
##
####		self.makeAction('Export to Csv',
####		                lambda: self.export_data.emit('csv'),
####		                qicons.filetypes.csv)
		self.makeAction('Reload Data', lambda: self.sig_reload_data.emit(), qicons.actions.refresh)


	def setup_mail_action(self):
		self.__debug('')

		def emit_sendmail(*x):
			try:
				names = ', '.join([item.row.get('name')['value'] \
								   for item in self.selected])
			except:
				names = ', '.join([item.row.get('Seq')['value'] \
								   for item in self.selected])

			# signal is received by SeqwShotBase.cmd_send_mail
			# passed on to qshot.gui.misc.MailWindow
			self.send_mail.emit(names)

		self.makeAction('Send Message', emit_sendmail,
				    qicons.actions.mail)


	def setup_rv_actions(self, somethingSelected):
		self.makeAction('Play All in Rv',
				    lambda x: self._emit_signal('play'),
				    qicons.film.play_darktheme)

		if somethingSelected:
			#if self.type == 'Shot' and self.first.columnConfig['name'] == 'takes'
			self.makeAction('Play Selected in Rv',
						lambda x: self._emit_signal('play_selected'),
						qicons.film.play_smallArrow_darktheme)


	def setup_thumbnail_actions(self, refresh=True):
		self.__debug('')
		pth = self.first.treeItemx.get('thumbnail').get('value')

		#if refresh:
		self.makeAction('Refresh Thumbnails',
				    lambda x, pth=pth: self._emit_signal('refresh_thumbnails', False), # UUUUGLY
				    qicons.filetypes.jpg)

		#if len(self.selected)==1:
		self.makeAction('Open Thumbnail Folder',
				    lambda x, pth=pth: self.open_dir(pth),
				    qicons.filetype_folder_open,
				    enabled=self.single)
		self.addSeparator()


	def setup_path_actions(self):
		self.__debug('')
		import qshot.projectpaths.projectpaths as prp
		if CONFIG.reload_scripts: reload(prp)
		reload(prp)

		d = self.first['sourcedata']
		if d['type']=='Sequence':
			self.projectpaths = prp.ProjectPaths(d['projectname'], d['name'])
			self.make_folder_action('Seq',
						            lambda x: self.open_dir(projectpaths.get('seqdir'), False))
			return

		# todo: data needs shotname, entity_type
		shotname = d.get('shotname', d.get('name'))#, d.get('name', ''))
		if not shotname:
			shotname = d.get('name') # hmm, this is a mess
		if not shotname:
			return

		self.projectpaths = prp.ProjectPaths(d['projectname'], d['seqname'], shotname)
		self.imseqpaths = prp.GetImageSequence(d['projectname'], d['seqname'], shotname)

		#if d['projectname']=='pelle2':
		self.addSeparator()
		self.setup_folder_actions()
		self.addSeparator()
		self.setup_open_imseq_action()
##		self.addSeparator()
##		self.addSeparator()
		self.setup_quicktime_actions()
		self.setup_nuke_actions()
		self.setup_maya_actions()

##		else:
##			import qshot.solan.solan_projectpaths as prp
##			projectpaths = prp.SolanProjectPaths(seqname=d['seqname'],
##						                         shotname=shotname)
##
##			compdir = projectpaths.get('compdir')
##			self.make_folder_action('Comp',
##						            lambda x: self.open_dir(compdir, False))
##
##			if d['image_sequence'] and 'comp' in d['image_sequence']: # ugly hack
##				comp_output = d['image_sequence']
##			else:
##				comp_output = projectpaths.get('image_sequence_comp').parent
##
##			self.make_folder_action('Comp output',
##						            lambda x: self.open_dir(comp_output))

	def setup_folder_actions(self):
		self.__debug('')
		folder_imseq = qicons.filetypes.folders.folder_imseq
		folder_nuke   = qicons.filetypes.folders.folder_nuke
		folder_maya   = qicons.filetypes.folders.folder_maya

##		basj = QtGui.QMenu(self)
##		basj.setTitle('Folders')
##		basj.setIcon(qicons.filetype_folder_open.getQIcon())
##		self.addAction(basj.menuAction())

		basj = self
		for name, key, icon in (
	        ('Anim', 'animdir', folder_maya),
	        ('Comp', 'compdir', folder_nuke)):
			self.make_folder_action2(basj, name, key, icon=icon)
		return

		get_latest_sucker = self.imseqpaths.get_latest_sucker
		cut_in = self.first.sourcedata['cut_in']

		# TODODODODOD: don't check disk if we don't have to?
		# nah, it just  gets too complicated
		blast_dir = get_latest_sucker(step='block', cut_in=cut_in)
		blast_dir = blast_dir and blast_dir.parent or ''

		rend_dir  = get_latest_sucker(step='light')
		rend_dir = rend_dir and rend_dir.parent or ''

		comp_dir  = get_latest_sucker(step='comp')
		comp_dir = comp_dir and comp_dir.parent or ''

##		if isinstance(comp_dir, list):
##			comp_dir = comp_dir[0]
##		comp_dir = comp_dir.parent

		for name, key, path in (
	        ('Playblast Output', 'output_anim', blast_dir),
	        ('Render Outout', 'output_render', rend_dir),
	        ('Comp Output ', 'output_comp', comp_dir)):
			#path = path or self.projectpaths.get(key)
			self.make_folder_action2(basj, name, key, path,
			                         icon=folder_imseq)

	def setup_open_imseq_action(self):
		# open action for whatever is displayed
		version = self.selected[0].sourcedata['version_latest']
		if version is not None:
			#path = version.pathXX()
			#parentdir = os.path.dirname(path)
##		if not version.exists():
##			# open nearest existing parent
##			while not os.path.exists(parentdir):
##				parentdir = os.path.dirname(parentdir)
##
##			self.make_folder_action3(self, 'Open nearest existing parent', parentdir)
##		else:
			self.make_folder_action3(self, 'Latest Render Version', version.pathXX(),
			                         icon=qicons.filetypes.folders.folder_imseq)
			self.make_folder_action3(self, 'Latest Comp Version', version.pathXX(),
			                         icon=qicons.filetypes.folders.folder_imseq)
			self.make_folder_action3(self, 'Plate Folder', version.pathXX().split('output_comp')[0]+'plate\\KUK',
			                         icon=qicons.filetypes.folders.folder_imseq)

	def make_folder_action(self, what, callback, icon=qicons.filetype_folder_open):
		return self.makeAction('%s Folder' % what,
				           callback,
				           qicons.filetype_folder_open,
				           enabled = self.single)


	def make_folder_action2(self, parent, name, key,
	                        path = '',
		                    open_parent = False,
		                    suffix = ' Folder',
		                    single_selection_only = True,
	                        missing = False,
		                    icon = qicons.filetype_folder_open):
		self.__debug('')
		if name == '':
			return parent.addSeparator()

		elif single_selection_only and not self.single:
			path = ''
			enabled = False

		elif not missing:
			path = path or self.projectpaths.get(key)
			enabled = path.exists()
		else:
			enabled = True

		return makeAction(parent, '%s Folder' % name,
		                   callback = lambda: self.open_dir(path, open_parent),
		                   icon = icon,
		                   enabled = enabled)


	def make_folder_action3(self, parent, label, path,
		                    single_selection_only = True,
		                    icon = qicons.filetype_folder_open):
		self.__debug('')
		if label == '':
			return parent.addSeparator()

		enabled = True
		if single_selection_only and not self.single:
			enabled = False

		return makeAction(parent, label,
		                   callback = lambda: self.open_dir(path),
		                   icon = icon,
		                   enabled = enabled)

	def setup_quicktime_actions(self):
		self.addSeparator()
		shotname = self.selected[0].sourcedata['code']
		path = 'N:/solan/editorial/reels/assets/%s_comp.mov'%shotname
##		makeAction(self, 'Comp movie', lambda x, pth=path: os.startfile(pth),
##				           icon=qicons.filetypes.mov, enabled=os.path.exists(path))


		self.__debug('')
		basj = QtGui.QMenu(self)
		basj.setTitle('Quicktime')
		basj.setIcon(qicons.filetypes.mov.getQIcon())
		self.addAction(basj.menuAction())
		getpath = self.projectpaths.get


		for name, key, path in (
		    ('Shot Anim movie',  'movie_shot_anim',   getpath('movie_shot',step='block')),
		    ('Shot Render movie','movie_shot_render', getpath('movie_shot',step='light')),
		    ('Shot Comp movie',  'movie_shot_comp',    path),
		    #('Reel Comp movie', 'movie_shot_comp',   'N:/solan/editorial/reels/assets/%s_comp.mov'%shotname),
			('','',''),
			('Seq Anim movie',  'movie_seq_anim',   getpath('movie_sequence',step='block')),
			('Seq Render movie','movie_seq_render', getpath('movie_sequence',step='light')),
			('Seq Comp movie ', 'movie_seq_comp',   getpath('movie_sequence',step='comp'))):
			if name == '':
				basj.addSeparator()
			else:
				makeAction(basj, name, lambda x, pth=path: os.startfile(pth),
				           icon=qicons.filetypes.mov, enabled=os.path.exists(path))

	def setup_maya_actions(self):
		self.__debug('')
		try:
			scene_name = self.first.sourcedata['scene'] + '.ma'
			anim_dir = self.projectpaths.get('animdir')# / scene_name

			if 'maya' not in sys.executable:
				basj = QtGui.QMenu(self)
				basj.setTitle('Maya')
				basj.setIcon(qicons.maya_logo.getQIcon())
				self.addAction(basj.menuAction())
			else:
				self.addSeparator()
				basj = self

			scenes = {}

			for step in ('anim', 'light'):
				scene_name = scene_name.replace('anim', step)
				scene_path = anim_dir / scene_name.replace('anim', step)
				scenes[step] = scene_path, scene_name, scene_path.exists()

			# load actions inside maya
			if 'maya' in sys.executable:
				for step in ('anim', 'light'):
					scene_path, scene_name, exists = scenes[step]
					if scene_name and self.single:
						#if 'maya' in sys.executable:
						makeAction(basj, 'Load %s' % scene_name,
							        lambda x, p=scene_path: self.open_maya_scene(p, True),
							        qicons.filetypes.ma, enabled=exists)
				self.addSeparator()

			# open in new maya
			in_new_maya = ''#(' in new Maya', '')[sys.executable=='maya']
			for step in ('anim', 'light'):
				scene_path, scene_name, exists = scenes[step]
				makeAction(basj, 'Open %s%s' % (scene_name, in_new_maya),
					        lambda x, p=scene_path: self.open_maya_scene(p, False),
					        qicons.maya_logo, enabled=exists)
		except:
			pass


	def setup_nuke_actions(self):
		self.__debug('')
		basj = QtGui.QMenu(self)
		basj.setTitle('Nuke')
		basj.setIcon(qicons.apps.nuke.getQIcon())
		self.addAction(basj.menuAction())

		makeAction(basj, 'Open Nuke file (v001)', None, qicons.apps.nuke, enabled=False)
		makeAction(basj, 'Open Shot in Template', None, qicons.apps.nuke, enabled=False)
		basj.addSeparator()
		makeAction(basj, 'Create Nuke File', None, qicons.apps.nuke, enabled=False)
		basj.addSeparator()
		makeAction(basj, 'Submit Comp v001', None, qicons.apps.qube, enabled=False)
		makeAction(basj, 'Submit Slap', None, qicons.apps.qube, enabled=False)

	def makeAction(self, *args, **kwargs):
		self.__debug('')
		return makeAction(self, *args, **kwargs)

	def open_dir(self, pth, open_parent=True):
		self.__debug('')
		self.__signal('open_dir: '+pth)
		print 'open_dir', pth
		if open_parent:
			pth = os.path.dirname(unicode(pth))

		while not os.path.exists(pth):
			self.__debug('dir not found; trying parent - '+pth)
			if pth == os.path.dirname(unicode(pth)):
				break
			pth = os.path.dirname(unicode(pth))

		if os.path.exists(pth):
			os.startfile(unicode(pth))
		else:
			# todo: qvisten specific
			if '192.168' in pth:
				self.show_error.emit('Oh darn',
				        ("Couldn't find any footage.\nYou may need permission to "
				         "access the qBackup server"))
			elif '10.0.0' in pth:
				self.show_error.emit('Oh darn',
				        ("Couldn't find any footage.\nYou may need to connect to the Askim VPN"))
			else:
				self.show_error.emit('Oh darn', 'No footage found')


	def open_maya_scene(self, scenefile, this_maya):
		self.__debug('')
		if this_maya:
			import pymel.all as p
			try:
				p.mel.svnSave()
			except:
				p.mel.eval('file -save')
			p.openFile(unicode(scenefile), f=True)
		else:
			cmd = r'"C:\Program Files\Autodesk\Maya2012\bin\maya.exe" "%s"' % scenefile
			print scenefile
			from qshot.lib.qpath import Path
			import subprocess
##			print 'start subprocess'
##			#process = subprocess.Popen(cmd)
##			print 'leave subprocess'
##			print process.communicate()
##			print 'subprocess done'
			Path().tempfile(suffix='.bat').write(cmd).startfile()

	def _emit_signal(self, what, *args):
		self.__signal('viewContextMenu emit '+what)

		if what=='refresh_thumbnails':
			self.refresh_thumbnails.emit(*args)
		elif what=='play':
			self.play.emit()
		elif what=='play_selected':
			self.play_selected.emit()

class ConfigMenu(QtGui.QMenu):
	changed = QtCore.pyqtSignal(str)
	restore_defaults = QtCore.pyqtSignal()
	changed_beta_settings = QtCore.pyqtSignal(str, bool)
	export_csv = QtCore.pyqtSignal()
	set_shotpage_version = QtCore.pyqtSignal(str)
	show_database_connections = QtCore.pyqtSignal()

	__debug = qshot.loggers.register_logger('qgui.menus.TaskMenu').debug

	def __init__(self, parent, owner, app_id):
		self.__debug('')
		QtGui.QMenu.__init__(self, parent)
		self._app_id = app_id
		self.parent = parent
		self.owner = owner

		self.add_items()

	def qsettings(self):
		self.__debug('')
		settings = QtCore.QSettings(*self._app_id)

	def get_settings(self):
		self.__debug('')
		qsettings = QtCore.QSettings(*self._app_id)

		settings = {
			'projectname': qsettings.value('projectname'),
			'page': qsettings.value('page'),
		}
		return settings


	def set_beta(self, name, value, action):
		self.__debug('')
		#settings = self.get_settings()
		#value = (not settings[name])
		print 'Set beta settings: %s = %s' % (name, value)
		#qsettings.setValue('beta_'+name, value)
		self.changed_beta_settings.emit(name, value)


	def show_logwindow(self, *x):
		self.__debug('')
		os.startfile(qicons.ROOT + '/external/logview/logview2.pyw')



	def sync_shots(self, current_sequence):
		seqname = ''
		if current_sequence:
			seqname = self.owner.current_page().seqname
		if current_sequence and not seqname:
			self.owner.show_error(u'Skjerpings, Overlie!', 'No sequence selected')
			return

		try:
			self.owner.window.setCursor(Qt.BusyCursor)
			import qshot.sql2.util.pelle_update as pelle_update
			pelle_update.main(seqname)
		except Exception as err:
			#import qlib.error_handling
			#trace = qlib.error_handling.stacktrace
			self.owner.show_stacktrace(err)
		self.owner.window.setCursor(Qt.ArrowCursor)
		self.owner.current_page().load('after_shotgun_db_sync')

		#os.system(qshot.rootdir+'/sql2/util/pelle_update.py '+seqname)


	def add_items(self):
		self.__debug('')
		MainWindow = self.parent
		settings = self.get_settings()

		tr = QtGui.QApplication.translate
		utf8 = QtGui.QApplication.UnicodeUTF8
		try:
			utf = QtCore.QString.fromUtf8
		except AttributeError:
			utf = lambda s: s

		create = QtGui.QMenu(self)
		create.setTitle('Create')
		self.addMenu(create)

		for typ in 'Project User Asset Sequence Shot Element Take Task'.split(' '):
			makeAction(create, 'Create '+typ)
		self.addSeparator()

		export = QtGui.QMenu(self)
		export.setTitle('Import/Export Data')
		self.addMenu(export)

		makeAction(export, 'Export Data...', icon=qicons.filetypes.csv)
		makeAction(export, 'Import entities from csv...', icon=qicons.filetypes.csv)
		makeAction(export, 'Import Shots from edl/xml...', icon=qicons.filetypes.csv)
		self.addSeparator()

		syncing = QtGui.QMenu(self)
		syncing.setTitle('Sync Data')
		self.addMenu(syncing)

		import qshot
		makeAction(syncing,
				'Sync with Harvest',
				lambda x: self.sync_shots(True),
				qicons.logos.harvest)
		makeAction(syncing,
				'Sync Current Shots with Shotgun',
				lambda x: self.sync_shots(True),
				qicons.shotgun.logo)
		makeAction(syncing,
				'Sync All Shots with Shotgun',
				lambda x: self.sync_shots(False),
				qicons.shotgun.logo)
		self.addSeparator()

		makeAction(self,
				'Pelle Shot Status',
				lambda x: show_pelle_status(self.parent),
				qicons.icons.info_12)
		self.addSeparator()

		self.add_debug_menu()

		self.addSeparator()



		makeAction(self,
				    'Restore Defaults',
				    lambda x: self.restore_defaults.emit(),
				    qicons.actions.undo_blue_16)

		makeAction(self,
				    'Updates',
				    lambda x: show_updates(self.parent),
				    qicons.icons.info_12)

	def add_debug_menu(self):
			submenu = QtGui.QMenu(self)
			submenu.setTitle('Debug')
			submenu.setIcon(qicons.firebug.getQIcon())
			self.addAction(submenu.menuAction())

			makeAction(submenu, 'Show Log Window',
					    self.show_logwindow,
					    qicons.ROOT + '/external/logview/atagar.com__section_devLog.png')

			makeAction(submenu, 'Use old Shot Page',
					    lambda x: self.set_shotpage_version.emit('Shot'),
					    qicons.shotgun.Shot)

			makeAction(submenu, 'Database Connections',
					    lambda x: self.show_database_connections.emit(),
					    qicons.icons.database)

##		action = makeAction(self, 'Rv Beta', None, qicons.firebug,
##				             checkable=True, checked=settings['beta_rv'])
##		action.triggered.connect(lambda x, a=action: self.set_beta('rv', x, a))

##		action = self.makeAction('ProjectPaths Beta', None, qicons.firebug,
##		                     checkable=True, checked=settings['beta_projectpaths'])
##		action.triggered.connect(lambda x, a=action: self.set_beta('projectpaths', x, a))

##		action = self.makeAction('Solan MySql Beta', None, qicons.firebug,
##		                     checkable=True, checked=settings['beta_solan_sql'])
##		action.triggered.connect(lambda x, a=action: self.set_beta('solan_sql', x, a))



##		self.action_playback_server = QtGui.QAction(MainWindow)
##		self.action_playback_server.setCheckable(True)
##		self.action_playback_server.setChecked(False)
##
##		icon1 = QtGui.QIcon()
##		icon1.addPixmap(QtGui.QPixmap(utf(qicons.ROOT + '/packages/gui/resources/fileicons/drive_network_dark.png')),
##				        QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		self.setIcon(icon1)
##		self.action_playback_server.setIcon(icon1)
##
##		self.action_playback_local = QtGui.QAction(MainWindow)
##		self.action_playback_local.setCheckable(True)
##		icon2 = QtGui.QIcon()
##		icon2.addPixmap(QtGui.QPixmap(utf(qicons.ROOT + '/gui/resources/fileicons/drive_system_dark.png')),
##				        QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		self.action_playback_local.setIcon(icon2)
##
##		self.action_playback_sync_all = QtGui.QAction(MainWindow)
##		self.action_playback_sync_all.setEnabled(True)
##		icon3 = QtGui.QIcon()
##		icon3.addPixmap(QtGui.QPixmap(utf(qicons.ROOT + '/gui/resources/icons/actions/sync.png')),
##				        QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		self.action_playback_sync_all.setIcon(icon3)
##
##		self.action_playback_sync_seq = QtGui.QAction(MainWindow)
##		self.action_playback_sync_seq.setEnabled(True)
##		self.action_playback_sync_seq.setIcon(icon3)
##
##		self.action_check_renders_all = QtGui.QAction(MainWindow)
##		icon4 = QtGui.QIcon()
##		icon4.addPixmap(QtGui.QPixmap(utf(qicons.ROOT + '/gui/resources/icons/firebug_16.png')),
##				        QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		self.action_check_renders_all.setIcon(icon4)
##
##		self.action_check_renders_seq = QtGui.QAction(MainWindow)
##		self.action_check_renders_seq.setIcon(icon4)
##
##		self.addAction(self.action_playback_server)
##		self.addAction(self.action_playback_local)
##		self.addSeparator()
##		self.addAction(self.action_check_renders_all)
##		self.addAction(self.action_check_renders_seq)
##		self.addSeparator()
##		self.addAction(self.action_playback_sync_all)
##		self.addAction(self.action_playback_sync_seq)
##		#self.menubar.addAction(self.menuAction())
##
##		self.action_playback_server.setText(tr("MainWindow", "Play Footage from Server", None, utf8))
##		self.action_playback_local.setText(tr("MainWindow", "Play Footage from Local Mirror", None, utf8))
##		self.action_playback_sync_all.setText(tr("MainWindow", "Sync All Footage to Local", None, utf8))
##		self.action_playback_sync_seq.setText(tr("MainWindow", "Sync Current Seq to Local", None, utf8))
##		self.action_check_renders_all.setText(tr("MainWindow", "Check Renders (all)", None, utf8))
##		self.action_check_renders_seq.setText(tr("MainWindow", "Check Renders (currents seq)", None, utf8))
##
##		self.action_playback_server.setDisabled(True)
##		self.action_playback_local.setDisabled(True)
##		self.action_playback_sync_all.setDisabled(True)
##		self.action_playback_sync_seq.setDisabled(True)
##		self.action_check_renders_all.setDisabled(True)
##		self.action_check_renders_seq.setDisabled(True)


def show_updates(parent):
	from qshot.gui.misc import show_updates
	show_updates(parent)

def show_pelle_status(parent):
	from qshot.gui.misc import show_pelle_status
	show_pelle_status(parent)

##	from qshot.qgrid._dependencies.window2 import Dialog
##	from qshot.lib.qpath import Path
##	import qscripts_config as qsconfig
##	changelog = Path(qsconfig.scriptdir_current, 'packages/qshot/changelog.txt')
##	text = changelog.read()
##	print changelog
##	win = Dialog(parent, title='Updates', text=text, buttons=False, width=600, height=700, font='courier')
##	win.show()