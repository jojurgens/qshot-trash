# -*- coding: utf-8-*-

import os, sys, time
from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qu
from qshot.qt import Qt
QtCore, QtGui = Qc, Qu

import qshot
import qshot.qt.icons as qicons
import qshot.icons2 as qicons2
from qshot.qt.qthelpers import makeAction
import qshot.qgrid.menus
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.config_tasks
from qshot import Path

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)


class ViewContextMenu(QtGui.QMenu):
	signal_play = QtCore.pyqtSignal()
	signal_play_selected = QtCore.pyqtSignal()
	signal__reload_data = QtCore.pyqtSignal()
	signal_command = QtCore.pyqtSignal(str, dict)

	signal_set_task_value = QtCore.pyqtSignal(list, str, str, object)
	signal_set_task_multiple_values = QtCore.pyqtSignal(list, str, dict)
	show_error = QtCore.pyqtSignal(unicode, unicode) #$  decrepating; replace with signal_show_message

	signal_show_message = QtCore.pyqtSignal(str, str, str)

	signal_refresh_thumbnails = QtCore.pyqtSignal(str)
	signal_thumbnail_command = QtCore.pyqtSignal(str)
	signal_set_dirty = QtCore.pyqtSignal(dict)

	__debug = register_logger(_LOGNAME+'.ViewContextMenu').debug
	__signal = register_logger(_LOGNAME+'.ViewContextMenu.signals').warn

	#signal__reload_data
	def __init__(self, parent, mouseClickPosition=None, *args, **kwargs):
		tm = time.time()
		self.__debug('start showing menu')
		self._mouseClickPosition = parent.mapToGlobal(mouseClickPosition)
		self._mouseClickGlobalPosition = parent.mapToGlobal(mouseClickPosition)
		super(ViewContextMenu, self).__init__(parent)

##		widget = QtGui.QWidget(self)
##		lay = QtGui.QVBoxLayout(widget)
##		lay1 = QtGui.

##		qle=QtGui.QLineEdit()
##		wac=QtGui.QWidgetAction(self)
##		wac.setDefaultWidget(qle)
##		self.addAction(wac)

##		qle2=QtGui.QPushButton('analKjelke')
##		qle2.setMinimumWidth(222)
##		qle2.setMinimumHeight(222)
##		wac2=QtGui.QWidgetAction(self)
##		wac2.setDefaultWidget(qle2)
##		self.addAction(wac2)


		# THIS BELONGS TO BASEMENU BUT WE WANT TO RELOAD SO CLASSY HACKSHIT
		#super(BaseMenu, self).__init__(parent)
		palette = QtGui.QPalette()

		# get current palette's background color
		try:
			bg = self.palette().background().color()
			brush = QtGui.QBrush(QtGui.QColor(bg.red(),bg.green(),bg.blue()))
			brush.setStyle(Qt.SolidPattern)
			palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
			self.setPalette(palette)
		except Exception as err:
			print 'pyside error',393931, err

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

		def open_version_folder(*x):
			# whats this doing here? Appearantly, this is called from Version menu.
			# Same command in shotmemnu calls something else
			for s in self.selected:
				data = self.first.sourcedata
				#if data['entity_type'] == 'Version':
				path = Path(data['path_root'], data['path_base']).parent
				#else:
				# what the hell is this good for
				#path = self.first.sourcedata['parent']
				if path and path.exists():
					path.startfile()
		if self.first.sourcedata['entity_type']=='Version':
			self.makeAction('Open Version Folder', open_version_folder,
			                qicons.folder_open)

		self.add_items_first()
		self.add_items()
		self.add_items_last()

		self.__debug('start showing menu')

	def add_items_first(self):
		if not self.first:
			return

		data = self.first.sourcedata
		if data['entity_type'] == 'Task'\
		   and data['link_type']=='Asset':
			import qshot.entities.task.page.task_menu as task_menu
			task_menu.file_operations_menu(self)

		if self.first.columnConfig['datatype'] == 'filmstrip':
			self.setup_thumbnail_actions()
			self.addSeparator()

		if data['entity_type'] in ('Shot', 'Version')\
		   or (data['entity_type'] == 'Task' \
		       and data['link_type']=='Shot'):
			self.setup_rv_actions()
			self.addSeparator()

	def add_items(self):
		data = self.first.sourcedata
		if data['entity_type'] == 'Asset':
			import qshot.programs.maya.maya_overrides as maya_overrides
			maya_overrides.none_task_file_operations(self)


	def add_items_last(self):
		if self.first.sourcedata['entity_type'] in CONFIG2.pages['has_retire']:
			entity_type = self.first.sourcedata['entity_type']
			self.makeAction("Delete "+entity_type, self.retire, qicons2.actions.kill)

		if isinstance(self.parent(), QtGui.QListView):
			if self.entity_type=='Task':
				import qshot.entities.task.page.task_menu as task_menu

				class TaskMenuInAnotherMenu_boom_boom(task_menu._TaskSummaryMenu_base):
					def __init__(self, DADDY):
						self.IN_BOX = True
						self.selected = DADDY.selected
						self.first = DADDY.first
						self.link_type = DADDY.data['link_type']
						self.step = DADDY.data['step']
						self.projectname = DADDY.data['projectname']

						self.setup_menu(parent_menu=DADDY)

				TASK_MENU = TaskMenuInAnotherMenu_boom_boom(self)
				self.addSeparator()
##			elif self.entity_type in ('Asset', 'Shot'):
##				self.makeAction('HAS TASK SHITFUCK')
##				self.addSeparator()

		url = self.first.sourcedata.get('url')

		if url:
			self.makeAction('Load Web Page',
			                lambda x, url=url: self.load_url(url),
			                qicons.icons.publish)
		self.makeAction('Show History',
		                self.SHOW_HISTORY_FUCK_YEAH)

		if CONFIG.debug['show_menu_labels']:
			self.makeAction('m-6328')

	def load_url(self, url):
		import webbrowser
		webbrowser.open_new_tab(url)



	def retire(self, *x):
		entity_type = self.first.sourcedata['entity_type']
		import qshot.api.retire as retire
		reload(retire)
		reply = QtGui.QMessageBox.warning(self,
		                'Delete '+entity_type,
		                 retire.retire_message(entity_type, self.first.sourcedata['code']),
		                 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                 QtGui.QMessageBox.No)
		if reply==QtGui.QMessageBox.Yes:
			message2 = 'Are you really absolutely goddamn sure?'
			if self.first.sourcedata['entity_type']=='Sequence':
				message2 += ("\n\nDoing this will DELETE ALL SHOTS that are linked to this "
				             "sequence, and all tasks, notes and versions that are linked "
				             "to those shots.")
			reply = QtGui.QMessageBox.warning(self,
				            'You will be punished if you fuck up!',
				             'Are you really absolutely goddamn sure?',
				             QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				             QtGui.QMessageBox.No)
			if reply==QtGui.QMessageBox.Yes:
				retire.retire(entity_type, self.first.sourcedata)
				self.signal__reload_data.emit()

		if reply==QtGui.QMessageBox.Yes:
			print 'FOCK YWAH'

	def SHOW_HISTORY_FUCK_YEAH(self):
		import qshot.gui.misc as misc
		misc.SHOW_HISTORY_FUCK_YEAH(
			    self.first.sourcedata['entity_type'],
			    self.first.sourcedata['id'])


	def setup_rv_actions(self):
		if self.something_selected:
			#if self.entity_type == 'Shot' and self.first.columnConfig['name'] == 'takes'
			self.makeAction('Play Selected in Rv',
						lambda x: self._emit_signal('signal_play_selected', self.signal_play_selected),
						qicons.film.play_smallArrow_darktheme)
		self.makeAction('Play All in Rv',
				    lambda x: self._emit_signal('signal_play', self.signal_play),
				    qicons.film.play_darktheme)


	def setup_thumbnail_actions(self, refresh=True, submenu=True):
		self.__debug('')
		def open_thumbnail_parent():
			thumbnail = self.first.sourcedata['thumbnail']

			if thumbnail == 'deferred':
				print 'thumbnail still deferred'
				import datetime # *may* need it for thummbnail eval
				thumbnail = eval(self.first.sourcedata['_thumbnail'])

			#pth = self.first.sourcedata['thumbnail']
			if thumbnail:
				pth = thumbnail.get('thumbnail_path')
				if pth:
					pth = os.path.dirname(pth)
				if not pth:
					# this is sent all the way up to mainWindow, which took forever, and it
					# completely pointless, since grid already has a similar method
					self.signal_command.emit('popupMessage',
					                         {'message': 'This entity has no thumbnail',
					                          'timeout': 1000,
					                          'point': self._mouseClickPosition})

				elif not os.path.exists(pth):
					self.signal_command.emit('popupMessage',
					                         {'message': 'Could not find thumbnail folder',
					                          'timeout': 1000,
					                          'point': self._mouseClickPosition})
				else:
					os.startfile(pth)
		#	self.first.treeItemx.get('thumbnail').get('value')['thumbnail_path']

		#if refresh:
		if submenu:
			submenu = QtGui.QMenu(self)
			submenu.setTitle('Thumbnails')
			self.addMenu(submenu)
		else:
			submenu = self

		if self.entity_type=='Shot':
			makeAction(submenu, 'Use as Sequence Thumbnail',
				        lambda x, kuk=self.first: self.use_as_seqthumb(kuk),
				        qicons.gui.jpg,
				        enabled=self.single)
			self.addSeparator()

		makeAction(submenu, 'Refresh Thumbnail',
		                lambda x: self.signal_refresh_thumbnails.emit(None),
				        qicons.gui.thumbnail_refresh,
		                enabled=True)

		makeAction(submenu, 'Clear Thumbnail',
		                lambda x: self.signal_thumbnail_command.emit('clear'),
		                qicons2.actions.kill,
		                enabled=True)

		makeAction(submenu, 'Open Thumbnail Folder',
	                    open_thumbnail_parent,
	                    qicons.folder_open,
	                    enabled=True)


		self.addSeparator()

		makeAction(submenu, 'Thumbnail: Fit All',
		                lambda x: self.signal_refresh_thumbnails.emit('longest'),
				        qicons.gui.thumbnail_fit_square,
		                enabled=1)

		makeAction(submenu, 'Thumbnail: Fit Width',
		                lambda x: self.signal_refresh_thumbnails.emit('width'),
				        qicons.gui.thumbnail_fit_width,
		                enabled=1)

		makeAction(submenu, 'Thumbnail: Fit Height',
		                lambda x: self.signal_refresh_thumbnails.emit('height'),
				        qicons.gui.thumbnail_fit_height,
		                enabled=1)

		makeAction(submenu, 'Screengrab to Thumbnail',
		           lambda x: self.signal_command.emit('thumbnail_screengrab', self.first.sourcedata),
		           r"C:\qvisten_pipeline\qshot-dev\qshot\qt\tank\resources\camera.png")
		self.addSeparator()


	def use_as_seqthumb(self, treeItem):
		# MOVE THIS DAMN SHIT SOMEWEHERE!
		self.setCursor(Qt.BusyCursor)
		data = treeItem.sourcedata
		#seq_id, thumb = data['sequence_id'], data['thumbnail'].copy()
		#del(thumb['


		import qshot.sql.model as m
		shot = m.Shot.find_one(m.Shot.id==data['id'])
		seq = m.Sequence.find_one(m.Sequence.id==data['sequence_id'])
		seq._thumbnail = shot._thumbnail
		#seq.path_thumbnail = data['path_thumbnail']
		seq.session.commit()
##		import qshot.sql.helpers as sqh
##		query = ('UPDATE sequence SET path_thumbnail="{path_thumbnail}" '
##		         'WHERE id={sequence_id}').format(**treeItem.sourcedata)
#		sqh.execute(query)
		self.signal_set_dirty.emit({'page_type': 'Sequence',
		                            'projectname': data['projectname']})
		self.setCursor(Qt.ArrowCursor)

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

	def _emit_signal(self, what, signal, *args):
		self.__signal('GridContextMenu emit '+what)
		signal.emit(*args)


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
##			prinxt scenefile
##			from qshot.lib.qpath import Path
##			import subprocess
####			prinxt 'start subprocess'
####			#process = subprocess.Popen(cmd)
####			prinxt 'leave subprocess'
####			prinxt process.communicate()
####			prinxt 'subprocess done'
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





##	def setup_path_actions(self):
##		self.__debug('')
##		import qshot.projectpaths.projectpaths as prp
##		reloax(prp)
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


##def show_updates(parent):
##	from qshot.gui.misc import show_updates
##	show_updates(parent)
##
##def show_pelle_status(parent):
##	from qshot.gui.misc import show_pelle_status
##	show_pelle_status(parent)




