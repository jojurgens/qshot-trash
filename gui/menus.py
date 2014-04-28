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
import qshot.qgrid.menus
import qshot.loggers
import qshot.config as CONFIG
import qshot.config_tasks




class ViewContextMenu(qshot.qgrid.menus.BaseMenu):
	signal__reload_data = QtCore.pyqtSignal()
	show_error = QtCore.pyqtSignal(unicode, unicode) #$  decrepating; replace with signal_show_message
	
	signal_show_message = QtCore.pyqtSignal(str, str, str)
	
	signal_refresh_thumbnails = QtCore.pyqtSignal()
	signal_set_dirty = QtCore.pyqtSignal(dict)

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	#signal__reload_data
	def __init__(self, parent, *args, **kwargs):
		super(ViewContextMenu, self).__init__(parent)
		self.DICT = self.__dict__

		self.selected = parent.getSelected()
		self.single = len(self.selected)==1
		self.first = self.selected and self.selected[0] or {}
		self.something_selected = len(self.selected)>0

		if self.first: # hack
			self.data = self.first.sourcedata
			self.entity_type = self.data['entity_type']
		else:
			self.data = {}
			self.entity_type = ''

		#self.setup_menu()
		#self.addSeparator()

		self.add_items_first()
		self.add_items()
		self.add_items_last()

	def add_items_first(self):
		if not self.first:
			return
		if self.first.columnConfig['datatype']=='image':
			self.setup_thumbnail_actions()
			self.addSeparator()


	def add_items(self):
		pass


	def add_items_last(self):
		url = self.first.sourcedata.get('url')

		if url:
			self.makeAction('Load Web Page',
			                lambda x, url=url: self.load_url(url),
			                qicons.icons.publish)

			self
		self.makeAction('Reload Data',
		                lambda: self.signal__reload_data.emit(),
		                qicons.actions.refresh)

	def load_url(self, url):
		import webbrowser
		webbrowser.open_new_tab(url)


##class ViewContextMenu(EntityMenu):

##	def __init__(self, parent, position):
##		super(ViewContextMenu, self).__init__(parent)
##		self.__debug('')
##
##		self.selected = parent.getSelected()
##		self.single = len(self.selected)==1
##		self.first = self.selected and self.selected[0] or {}
##
##		if self.first: # hack
##			self.data = self.first.sourcedata
##			self.type = self.data['entity_type']
##		else:
##			self.data = {}
##			self.type = 'unknown type'
##		self.setup_menu()


##	def setup_menu(self):
##		self.__debug('')
##		if self.entity_type == 'Render':
##			return
##
##		self.something_selected = len(self.selected)>0
##		if self.first and self.first.columnConfig['datatype']=='image':
##			self.setup_thumbnail_actions()
##			self.addSeparator()
##
####		if self.entity_type in ('Shot','Take'):
####			self.setup_rv_actions() # only if shot!
##
####		if self.something_selected:
####			self.addSeparator()
######			if self.entity_type in ('Sequence', 'Shot','Take'):
######				self.setup_mail_action()
####			self.setup_path_actions()
##
####		self.addSeparator()
####		self.makeAction('Reload Data', lambda: self.signal__reload_data.emit(), qicons.actions.refresh)
##
##
####	def setup_mail_action(self):
####		self.__debug('')
####
####		def emit_sendmail(*x):
####			try:
####				names = ', '.join([item.row.get('name')['value'] \
####								   for item in self.selected])
####			except:
####				names = ', '.join([item.row.get('Seq')['value'] \
####								   for item in self.selected])
####
####			# signal is received by SeqwShotBase.cmd_send_mail
####			# passed on to qshot.gui.misc.MailWindow
####			self.send_mail.emit(names)
####
####		self.makeAction('Send Message', emit_sendmail,
####				    qicons.actions.mail)


	def setup_rv_actions(self):
		self.makeAction('Play All in Rv',
				    lambda x: self._emit_signal('play'),
				    qicons.film.play_darktheme)

		if self.something_selected:
			#if self.entity_type == 'Shot' and self.first.columnConfig['name'] == 'takes'
			self.makeAction('Play Selected in Rv',
						lambda x: self._emit_signal('play_selected'),
						qicons.film.play_smallArrow_darktheme)


	def setup_thumbnail_actions(self, refresh=True):
		self.__debug('')
		pth = self.first.treeItemx.get('thumbnail').get('value')

		#if refresh:
		if self.entity_type=='Shot':
			self.makeAction('Use as Sequence Thumbnail',
				        lambda x, kuk=self.first: self.use_as_seqthumb(kuk),
				        qicons.filetypes.jpg,
				        enabled=self.single)

		self.makeAction('Refresh Thumbnails',
		                lambda x: self.signal_refresh_thumbnails.emit(),
		                qicons.filetypes.jpg,
		                enabled=True)
		self.addSeparator()


	def use_as_seqthumb(self, treeItem):
		# MOVE THIS DAMN SHIT SOMEWEHERE!
		self.setCursor(Qt.BusyCursor)
		data = treeItem.sourcedata
		seq_id, thumb = data['sequence_id'], data['path_thumbnail']

		import qshot.sql.model as m
		seq = m.Sequence.find_one(m.Sequence.id==data['sequence_id'])
		seq.path_thumbnail = data['path_thumbnail']
		seq.session.commit()
##		import qshot.sql.helpers as sqh
##		query = ('UPDATE sequence SET path_thumbnail="{path_thumbnail}" '
##		         'WHERE id={sequence_id}').format(**treeItem.sourcedata)
#		sqh.execute(query)
		self.signal_set_dirty.emit({'page_type': 'Sequence',
		                            'projectname': data['projectname']})
		self.setCursor(Qt.ArrowCursor)


##	def setup_path_actions(self):
##		self.__debug('')
##		import qshot.projectpaths.projectpaths as prp
##		if CONFIG.reload_scripts: reload(prp)
##		reload(prp)
##
##		d = self.first['sourcedata']
##		if d['entity_type']=='Sequence':
##			self.projectpaths = prp.ProjectPaths(d['projectname'], d['name'])
##			self.make_folder_action('Seq',
##						            lambda x: self.open_dir(projectpaths.get('seqdir'), False))
##			return
##
####		# SHOT! todo: data needs shotname, entity_type
####		shotname = d['code']
####		if not shotname:
####			shotname = d.get('name') # hmm, this is a mess
####		if not shotname:
####			return
##
##		self.projectpaths = prp.ProjectPaths(
##		    d['projectname'], d['seqname'], d['code'])
##		self.imseqpaths = prp.GetImageSequence(
##		    d['projectname'], d['seqname'], d['code'])
##
##		#if d['projectname']=='pelle2':
##		self.addSeparator()
##		self.setup_folder_actions()
##		self.addSeparator()
##		self.setup_open_imseq_action()
##		self.setup_quicktime_actions()
##		self.setup_nuke_actions()
##		self.setup_maya_actions()
##
##
##	def setup_folder_actions(self):
##		self.__debug('')
##		folder_imseq = qicons.filetypes.folders.folder_imseq
##		folder_nuke   = qicons.filetypes.folders.folder_nuke
##		folder_maya   = qicons.filetypes.folders.folder_maya
##
####		basj = QtGui.QMenu(self)
####		basj.setTitle('Folders')
####		basj.setIcon(qicons.filetype_folder_open.getQIcon())
####		self.addAction(basj.menuAction())
##
##		basj = self
##		for name, key, icon in (
##	        ('Anim', 'animdir', folder_maya),
##	        ('Comp', 'compdir', folder_nuke)):
##			self.make_folder_action2(basj, name, key, icon=icon)
##		return
##
##		get_latest_sucker = self.imseqpaths.get_latest_sucker
##		cut_in = self.first.sourcedata['cut_in']
##
##		# TODODODODOD: don't check disk if we don't have to?
##		# nah, it just  gets too complicated
##		blast_dir = get_latest_sucker(step='block', cut_in=cut_in)
##		blast_dir = blast_dir and blast_dir.parent or ''
##
##		rend_dir  = get_latest_sucker(step='light')
##		rend_dir = rend_dir and rend_dir.parent or ''
##
##		comp_dir  = get_latest_sucker(step='comp')
##		comp_dir = comp_dir and comp_dir.parent or ''
##
####		if isinstance(comp_dir, list):
####			comp_dir = comp_dir[0]
####		comp_dir = comp_dir.parent
##
##		for name, key, path in (
##	        ('Playblast Output', 'output_anim', blast_dir),
##	        ('Render Outout', 'output_render', rend_dir),
##	        ('Comp Output ', 'output_comp', comp_dir)):
##			#path = path or self.projectpaths.get(key)
##			self.make_folder_action2(basj, name, key, path,
##			                         icon=folder_imseq)
##
##	def setup_open_imseq_action(self):
##		# open action for whatever is displayed
##		version = self.selected[0].sourcedata['version_latest']
##		if version is not None:
##
####			self.make_folder_action3(self, 'Latest Render Version', version['path_full'],
####			                         icon=qicons.filetypes.folders.folder_imseq)
##			self.make_folder_action3(self, 'Latest Comp Version', version['path_full'],
##			                         icon=qicons.filetypes.folders.folder_imseq)
####			self.make_folder_action3(self, 'Plate Folder', version.pathXX().split('output_comp')[0]+'plate\\KUK',
####			                         icon=qicons.filetypes.folders.folder_imseq)

#"""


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
		                  callback = lambda: self.open_dir(path),
		                  icon = icon,
		                  enabled = enabled)


	def make_folder_action3(self, parent, label, path,
		                    single_selection_only = True,
		                    icon = qicons.filetype_folder_open,
	                        enabled=True):
		self.__debug('')
		if label == '':
			return parent.addSeparator()

		if single_selection_only and not self.single:
			enabled = False

		action = makeAction(parent, label,
		                  callback = lambda: self.open_dir(path),
		                  icon = icon,
		                  enabled = enabled)
		action.setStatusTip(unicode(path))
		return action


	def makeAction(self, *args, **kwargs):
		self.__debug('')
		return makeAction(self, *args, **kwargs)

	def open_dir(self, pth):
		self.__debug('')
		self.__signal('open_dir: '+pth)
		print 'open_dir', pth
		#if open_parent:
		#	pth = os.path.dirname(unicode(pth))

		while not os.path.exists(pth):
			self.__debug('dir not found; trying parent - '+pth)
			if pth == os.path.dirname(unicode(pth)):
				break
			pth = os.path.dirname(unicode(pth))

		if os.path.exists(pth):
			os.startfile(unicode(pth))
		else:
##			# todo: qvisten specific
##			if '192.168' in pth:
##				self.show_error.emit('Oh darn',
##				        ("Couldn't find any footage.\nYou may need permission to "
##				         "access the qBackup server"))
##			elif '10.0.0' in pth:
##				self.show_error.emit('Oh darn',
##				        ("Couldn't find any footage.\nYou may need to connect to the Askim VPN"))
##			else:
			self.show_error.emit('Oh darn', 'File/folder not found')


##	def open_maya_scene(self, scenefile, this_maya):
##		self.__debug('')
##		if this_maya:
##			import pymel.all as p
##			try:
##				p.mel.svnSave()
##			except:
##				p.mel.eval('file -save')
##			p.openFile(unicode(scenefile), f=True)
##		else:
##			cmd = r'"C:\Program Files\Autodesk\Maya2012\bin\maya.exe" "%s"' % scenefile
##			print scenefile
##			from qshot.lib.qpath import Path
##			import subprocess
####			print 'start subprocess'
####			#process = subprocess.Popen(cmd)
####			print 'leave subprocess'
####			print process.communicate()
####			print 'subprocess done'
##			Path().tempfile(suffix='.bat').write(cmd).startfile()
##
##	def _emit_signal(self, what, *args):
##		self.__signal('viewContextMenu emit '+what)
##
##		if what=='refresh_thumbnails':
##			self.refresh_thumbnails.emit(*args)
##		elif what=='play':
##			self.play.emit()
##		elif what=='play_selected':
##			self.play_selected.emit()



class ConfigMenu(QtGui.QMenu):
	#changed = QtCore.pyqtSignal(str)
	signal_restore_defaults = QtCore.pyqtSignal()
	#changed_beta_settings = QtCore.pyqtSignal(str, bool)
	#export_csv = QtCore.pyqtSignal()
	#set_shotpage_version = QtCore.pyqtSignal(str)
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


	def show_logwindow(self, *x):
		self.__debug('')
		os.startfile(qicons.ROOT + '/external/logview/logview2.pyw')


	def add_items(self):
		self.__debug('')
		MainWindow = self.parent
		settings = self.get_settings()

##		tr = QtGui.QApplication.translate
##		utf8 = QtGui.QApplication.UnicodeUTF8
##		try:
##			utf = QtCore.QString.fromUtf8
##		except AttributeError:
##			utf = lambda s: s


		apps = QtGui.QMenu(self)
		apps.setTitle('Apps')
		self.addMenu(apps)

		makeAction(apps, 'MovieDrop',
		           lambda: os.startfile(r'"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_0\qshot\apps\export_movie\gui.pyw"'),
		           icon=qicons.icons.monkey128)

		makeAction(apps, 'Import XML',
		           lambda: os.startfile(r'S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_0\qshot\apps\qcut\cutlist_gui.py'),
		           icon=qicons.filetypes.xml)



		create = QtGui.QMenu(self)
		create.setTitle('Create')
		self.addMenu(create)

		for typ in 'Project User Asset Sequence Shot Element Take Task'.split(' '):
			makeAction(create, 'Create '+typ, enabled=False)
		self.addSeparator()

		export = QtGui.QMenu(self)
		export.setTitle('Import/Export Data')
		self.addMenu(export)

		makeAction(export, 'Export Data...', icon=qicons.filetypes.csv)
		makeAction(export, 'Import entities from csv...', icon=qicons.filetypes.csv)
		makeAction(export, 'Import Shots from edl/xml...', icon=qicons.filetypes.csv)
		self.addSeparator()

		self.add_debug_menu()

		self.addSeparator()

		makeAction(self,
				    'Restore Defaults',
				    lambda x: self._emit_restore_defaults(),
				    qicons.actions.undo_blue_16)

##		makeAction(self,
##				    'Updates',
##				    lambda x: show_updates(self.parent),
##				    qicons.icons.info_12)
	def _emit_restore_defaults(self):
		self.__debug('')
		self.signal_restore_defaults.emit()


	def add_debug_menu(self):
		submenu = QtGui.QMenu(self)
		submenu.setTitle('Debug')
		submenu.setIcon(qicons.firebug.getQIcon())
		self.addAction(submenu.menuAction())

		makeAction(submenu, 'Show Log Window',
	                self.show_logwindow,
	                qicons.ROOT + '/external/logview/atagar.com__section_devLog.png')
		
		makeAction(submenu, 'Database Connections',
	                lambda x: self.show_database_connections.emit(),
	                qicons.icons.database)


##def show_updates(parent):
##	from qshot.gui.misc import show_updates
##	show_updates(parent)
##
##def show_pelle_status(parent):
##	from qshot.gui.misc import show_pelle_status
##	show_pelle_status(parent)