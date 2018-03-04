# -*- coding: utf-8-*-

import os, sys, time
from functools import partial
import warnings
from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qu
from qshot.qt import Qt
QtCore, QtGui = Qc, Qu

import qshot
import qshot.config_tasks as config_tasks
import qshot.lib.helpers as h
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.help as qhelp
import qshot.qt.qthelpers as qth
from qshot.qt.qthelpers import makeAction
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
from qshot import Path

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)


class ViewContextMenu(QtGui.QMenu):
	signal_play = QtCore.pyqtSignal()
	signal_play_selected = QtCore.pyqtSignal()
	signal__reload_data = QtCore.pyqtSignal()
	signal_command = QtCore.pyqtSignal(str, object)

	signal_set_task_value = QtCore.pyqtSignal(dict)
	signal_set_task_multiple_values = QtCore.pyqtSignal(dict)

	appCommand = QtCore.pyqtSignal(str, dict)
	"""A signal that is passed all the way up to the App and executed there"""

	signal_thumbnail_command = QtCore.pyqtSignal(str)
	#signal_set_dirty = QtCore.pyqtSignal(dict)

	__debug = register_logger(_LOGNAME+'.ViewContextMenu').debug

	#signal__reload_data
	def __init__(self, parent, APPX):# mouseClickPosition=None, *args, **kwargs):
		tm = time.time()
		self.__debug('menu init start')
		self.DICT = self.__dict__

		# This is rebuilt every time it's shown, so don't connect to App
		##qshot.core.connect_to_app2(self, APPX, self.__class__.__name__, persistent=False)
		self.APP_HACK = APPX

		self._mouseClickPosition = QtGui.QCursor.pos()
		#self._mouseClickGlobalPosition = parent.mapToGlobal(mouseClickPosition)
		super(ViewContextMenu, self).__init__(parent)

		self.hovered.connect(self.showActionToolTip)
		# Remove darkened background on disabled menu items
		dontDarkenDisabled(self)

		self.selected = parent.getSelected()
		self.selectedItems = parent.getSelectedItems()
		self.single = len(self.selected)==1
		self.first = self.selected and self.selected[0] or {}
		self.firstItem = self.selectedItems and self.selectedItems[0] or None
		self.something_selected = len(self.selected)>0

		if self.first: # hack
			self.data = self.first.sourcedata
			self.entity_type = self.data['entity_type']
		else:
			self.data = {}
			self.entity_type = ''


		self.add_items_first()
		self.add_items()
		self.add_items_last()
##		self.add_view_menus()

		self.__debug('menu init done: %s s' % round(time.time()-tm, 3))

	def _debug_info(self):
		"""Extracts some basic info about the menu. This is added to RollBar error reports."""
		data = {}
		try:
			f = self.first.sourcedata
			data['ERRLOG: first selected entity'] = (f.get('projectname'), f.get('code'),
			                                        f.get('id'), f.get('entity_type'))
			window = self.parent().topLevelWidget()
			page = window.current_page()
			data['ERRLOG: page'] = page
		except:
			pass
		return data
	info = _debug_info


	def emit_save(self, code, value, first_only=False, after_save_NEW_callback=None):
		if first_only:
			entities = [(self.first.sourcedata['entity_type'],
			             self.first.sourcedata['id'])]
		else:
			entities = [(e.sourcedata['entity_type'],
			             e.sourcedata['id'])\
			            for e in self.selected]
		self.signal_command.emit('save_multiple_sep2014',
		                         {'entities': entities,
		                          'key': code,
		                          'after_save_NEW_callback': after_save_NEW_callback,
		                          'value': value})

	def add_items_first(self):
		self.__debug('')
		if not self.first:
			return
		conf = self.first.kolumnConfig

		# test passing appCommand signals to app
		for level in ('info', 'warn', 'error'):
			self.makeAction('Show %s Message' % level.capitalize(),
			                partial(self.showAppMessage, level, '',level))

		if 'ListView' in str(self.parent()):
			if self.first.sourcedata['entity_type'] in ('Asset', 'User', 'Shot', 'Take'):
				self.makeAction('Edit Tags...', # show tag edit gui
				                lambda *x: self.show_multi_edit_gui('tags', 'tagstr'),
				                icon = qicons.qshot.Tag)
		elif conf.datatype == 'bool' and conf.editable:
			import qshot.ui.icons_gui.gui_qrc
			self.makeAction('Check',# % conf.nicename,
		                    lambda *x: self.emit_save(conf.code, True),
		                    icon = QtGui.QIcon(':/icons/checkBox/checked.png'))
			self.makeAction('Uncheck',# % conf.nicename,
		                    lambda *x: self.emit_save(conf.code, False),
		                    icon=QtGui.QIcon(':/icons/checkBox/unchecked.png'))

		elif len(self.selected)>1:
			if conf.datatype in ('str','int','float') and conf.editable and conf.multiEdit:
				self.makeAction('Edit %s...' % conf.nicename, # show_multi_edit_gui
				                lambda *x: self.show_multi_edit_gui(),
				                icon=qicons.actions.pencil_outline)
			elif conf.datatype in ('tags') and conf.editable and conf.multiEdit:
				self.makeAction('Edit %s...' % conf.nicename, # show tag edit gui
				                lambda *x: self.show_multi_edit_gui('tags'),
				                icon=qicons.actions.pencil_outline)
		else:
			# Add menuItem with column title
			if conf.code!='thumbnail':
				self.makeAction(conf.nicename, enabled=False)
		self.addSeparator()

		data = self.first.sourcedata
		if (data['entity_type'] == 'Task'\
		    and all([x.sourcedata['link_type']=='Asset' for x in self.selected])):
			import qshot.entities.asset.asset_actions as asset_actions
			asset_actions._taskMenu_assetCommands(self)

		def versiontext():
			if 'version_latest' in data.keys():
				return 'Version: %s - (%s old)' \
				       % (data['version_latest']['code'], data['version_latest']['_html_summary_data']['age'])

		thumbnailSubmenu = CONFIG2.thumbnails_always_submenu\
		    and not QtGui.QApplication.keyboardModifiers() & Qt.ControlModifier
		if self.first.kolumnConfig['datatype'] == 'filmstrip':
##			try:
##				self.addAction(versiontext())
##				self.addSeparator()
##			except:
##				pass
			self._addThumbnailMenu()
			self.addSeparator()
		elif 'ListView' in str(self.parent()):
##			try:
##				self.addAction(versiontext())
##				self.addSeparator()
##			except:
##				pass
			self._addThumbnailMenu()
			self.addSeparator()

		if CONFIG.MENU_SHOW_RV_ACTIONS\
			and (data['entity_type'] in ('Shot', 'Version')\
		         or (data['entity_type'] == 'Task' \
		             and data['link_type']=='Shot')):
			self.setup_rv_actions()
			self.addSeparator()

##		self.makeAction("Copy Link",
##	                    self.load_siblings,
##	                    icon = qicons.icons.link)

		self._addCopyMenu()
		self._addSelectionMenu()

	def _addCopyMenu(self):
		self.copyMenu = CopyMenu(self, {'page_type': 'Shot'})
		self.copyMenu.signal_copyUrl.connect(
	        lambda: self.signal_command.emit('copyLink',
		                                     {'entities': self.selectedEntities(),
		                                      'secretArgument':2309309}))
##		self.addAction(self.copyMenu._copyLinkAction)
		self.addMenu(self.copyMenu)
		self.copyMenu.setTitle('Copy')
		self.copyMenu.setIcon(qicons.actions.paste.getQIcon())

	def _addSelectionMenu(self):
		if self.parent_page().daddy.page_type not in ('Note','User','Sequence', qshot.constants.GALLERY, 'Movie', 'Candidate')\
	        and not self.parent_is_subtab():
			self.selectionMenu = SelectionMenu(self, {'page_type': 'Shot'})
			if CONFIG.MENU_TOP_LEVEL_SELECTION_ACTIONS:
				self.addAction(self.selectionMenu.actions['showSelectedOnly'])
				self.addAction(self.selectionMenu.actions['hideSelected'])
				self.selectionMenu.removeAction(self.selectionMenu.actions['showSelectedOnly'])
				self.selectionMenu.removeAction(self.selectionMenu.actions['hideSelected'])
			self.addMenu(self.selectionMenu)
			self.selectionMenu.setTitle('Selection')
			self.selectionMenu.setIcon(qicons.actions.select_row.getQIcon())

	def add_items(self):
		pass

	def add_items_last(self):
		self.__debug('')

		if self.entity_type in ('Project', 'User', 'Asset', 'Shot', 'Sequence',
		                        'Note', 'Task', 'Version'):
			self.exportMenu = ExportMenuController(self, self.APP_HACK, self.entity_type, 'contextMenu')
			self.exportMenu.signal_command.connect(
			    lambda *x: self.signal_command.emit(*x))
			self.addMenu(self.exportMenu.menu)

		entity_type = self.first.sourcedata['entity_type']
		pageConfig = self.APP_HACK.page().config_page  # hack, deep coupling
		if pageConfig['has_retire'] and pageConfig['has_editMenu']:
			self.addSeparator()
			self.makeAction("Delete "+entity_type,
			                self.retire,
			                qicons.actions.kill,
			                tooltip = qhelp.delete_entity)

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

		url = self.first.sourcedata.get('url', '')

		if url:
			self.makeAction('Load Web Page',
			                lambda x, url=url: self.load_url(url),
			                qicons.icons.publish)
		self.addSeparator()
		self.makeAction('Show History',
		                self.SHOW_HISTORY_FUCK_YEAH,
		                actionName='show_row_history')

		columnName = self.first.kolumnConfig.nicename
		self.makeAction('Show History (%s)' % columnName,
		                self.SHOW_HISTORY_FUCK_YEAH_column,
		                actionName='show_column_history')

		if CONFIG.debug['show_menu_labels']:
			self.makeAction('m-6328')

	def parent_page(self):
		# hacky
		return self.parent().CONTROLLER.parent()

	def parent_is_subtab(self):
		page = self.parent_page()
		return page.config_page['is_subtab']

	def showAppMessage(self, level, title, message):
		self.appCommand.emit('showAppMessage', {'level': level,
		                                        'message': level})

	def load_url(self, url):
		self.__debug('')
		import webbrowser
		webbrowser.open_new_tab(url)

	def show_multi_edit_gui(self, dataType='', columnName=''):
		self.__debug('')
		import qshot.gui.tagEditor2 as tagEditor2
		if dataType=='tags':
			tagEditor2.showTagDialog(self, self.selectedEntities(),
			                         columnName or self.first.kolumnConfig.code,
			                         'show_multi_edit_gui')
		else:
			import qshot.scratch
			qshot.scratch.show_multi_edit_gui(self)


	def _delete_or_purge(self, operation):
		self.__debug('')
		import qshot.api.retire as retire

		slected = self.selectedEntities()
		entity_type = slected[0]['entity_type']

		message = retire.retire_message(entity_type,
		                        [x['code'] for x in slected],
		                        operation)
		title =  '<h1>Danger!</h1>'
		if len(self.selected)==1:
			title += '<b>This is your only warning:</b><br>'
		reply = QtGui.QMessageBox.warning(self,
		                'Delete '+entity_type,
		                 title+'<br>'+message,
		                 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                 QtGui.QMessageBox.Yes)

		if reply==QtGui.QMessageBox.Yes:
			if len(self.selected)>1:
				message2 = (('Are you really absolutely sure that<br>'
				            'you want to %s <b><font size=5>%i</font></b> items?')\
				            % (operation, len(self.selected)))

				if self.first.sourcedata['entity_type']=='Sequence':
					message2 += ("\n\nDoing this will DELETE ALL SHOTS that are linked to this "
						         "sequence, and all tasks, notes and versions that are linked "
						         "to those shots.")
				reply = QtGui.QMessageBox.warning(self,
					            'Careful, young Skywalker',
					             message2,
					             QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
					             QtGui.QMessageBox.Yes)

			if reply==QtGui.QMessageBox.Yes:
				if operation=='delete':
					retire.retire(entity_type, slected)
				else:
					retire.purge_shots(slected)
				self.signal__reload_data.emit()


	def retire(self, *x):
		self._delete_or_purge('delete')

	def purge(self, *x):
		self._delete_or_purge('purge')

	def SHOW_HISTORY_FUCK_YEAH(self):
		self.__debug('')
		import qshot.gui.misc as misc
		misc.SHOW_HISTORY_FUCK_YEAH(
		    self.parent().topLevelWidget(),
		    self.first.sourcedata['entity_type'],
		    self.first.sourcedata['id'])

	def SHOW_HISTORY_FUCK_YEAH_column(self):
		self.__debug('')
		import qshot.gui.misc as misc
		misc.SHOW_HISTORY_FUCK_YEAH(
		    self.parent().topLevelWidget(),
		    self.first.sourcedata['entity_type'],
		    self.first.sourcedata['id'],
		    column =  self.first.kolumnConfig.code)


	def setup_rv_actions(self):
		self.__debug('')
		if not CONFIG.MENU_SHOW_RV_COMMANDS:
			return
		if self.something_selected:
			#if self.entity_type == 'Shot' and self.first.kolumnConfig['name'] == 'takes'
			self.makeAction('Play Selected in Rv',
						lambda x: self._emit_signal('signal_play_selected', self.signal_play_selected),
						qicons.film.play_smallArrow_darktheme)
		self.makeAction('Play All in Rv',
				    lambda x: self._emit_signal('signal_play', self.signal_play),
				    qicons.film.play_darktheme)


	def _addThumbnailMenu(self, refresh=True):
		self.__debug('')
		self.thumbnailMenu = ThumbnailMenu(self)
		self.thumbnailMenu.setTitle('Thumbnails')
		self.thumbnailMenu.signal_command.connect(self.signal_command)

		#subMenu = CONFIG2.thumbnails_always_submenu\
		#    and not QtGui.QApplication.keyboardModifiers() & Qt.ControlModifier

		self.addMenu(self.thumbnailMenu)





##	def make_folder_action2(self, parent, name, key,
##	                        path = '',
##		                    open_parent = False,
##		                    suffix = ' Folder',
##		                    single_selection_only = True,
##	                        missing = False,
##		                    icon = qicons.filetype_folder_open):
##		self.__debug('')
##		if name == '':
##			return parent.addSeparator()
##
##		elif single_selection_only and not self.single:
##			path = ''
##			enabled = False
##
##		elif not missing:
##			path = path or self.projectpaths.get(key)
##			enabled = path.exists()
##		else:
##			enabled = True
##
##		return makeAction(parent, '%s Folder' % name,
##		                  callback = lambda: self.open_dir(path),
##		                  icon = icon,
##		                  enabled = enabled)





	def makeAction(self, *args, **kwargs):
		self.__debug('')
		return makeAction(self, *args, **kwargs)


	def _emit_signal(self, what, signal, *args):
		self.__debug('emit '+what)
		signal.emit(*args)

	def selectedEntities(self):
		return [x.sourcedata for x in self.parent().getSelected()]

	def selectedRows(self):
		return self.selected



	def entities(self):
		# 3.0
		# items = parent.getItems()
		# return [x.sourcedata for x in items]
		return self.parent().CONTROLLER.sourceData()
##		# this cocksucker doesnt work when things are grouped
##		v = self.parent()
##		entities = [x._sourceData_ for x in v.getItems()]
##		print '\n'.join([e['code'] for e in entities])
##		return entities


	def firstEntity(self):
		if self.first:
			return self.first.sourcedata
		return {}

	def showActionToolTip(self, action):
		tip = action.toolTip()
		if tip and tip != action.text():
			desktop = QtGui.QApplication.desktop()
			geometry = desktop.screenGeometry(self)

			pos = QtGui.QCursor.pos()
			menuGlobalPos = action.parent().mapToGlobal(QtCore.QPoint(0, 0))

			actionGeo = action.parent().actionGeometry(action)
			actionGeo = action.parent().mapToGlobal(QtCore.QPoint(actionGeo.x(), actionGeo.y()))

			availableSpace = geometry.width() - (menuGlobalPos.x() + self.width())
			tipFont = QtGui.QToolTip.font()
			metrics = QtGui.QFontMetrics(tipFont)
			textWidth = sorted([metrics.width(x) for x in tip.split('\n')])[-1]
			if availableSpace < textWidth:
				##print 'Not enough space for tooltip:', availableSpace, textWidth
				pos = QtCore.QPoint(actionGeo.x() - textWidth - 10, actionGeo.y() - 20)
			else:
				##print 'Got space:', availableSpace
				pos = QtCore.QPoint(actionGeo.x()+self.rect().width(), actionGeo.y() - 20)
			##	# not enough space to the right of the menu
			##	pos = QtCore.QPoint(actionGeo.x()+self.rect().width(), actionGeo.y() - 20)
			##pos = QtCore.QPoint(actionGeo.x()+self.rect().width(), actionGeo.y() - 20)

			if tip != action.text() and tip+'...' != action.text():
				QtGui.QToolTip.showText(pos, tip,
			                            action.parent(),
			                            action.parent().actionGeometry(action))

def dontDarkenDisabled(self):
	"""Remove darkened background on disabled menu items"""
	palette = QtGui.QPalette()
	try:
		bg = self.palette().background().color()
		brush = QtGui.QBrush(QtGui.QColor(bg.red(),bg.green(),bg.blue()))
		brush.setStyle(Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		self.setPalette(palette)
	except Exception as err:
		print 'pyside error',393931, err


class ThumbnailMenu(QtGui.QMenu):
	def __init__(self, parent):
		super(ThumbnailMenu, self).__init__(parent)
		DADDY = parent

		# this was extracted from main menu class, so still using some
		# functionality from parent, cause I'm lazy
		entity_type = parent.entity_type
		first = parent.first
		signal_command  = parent.signal_command
		signal_thumbnail_command = parent.signal_thumbnail_command
		signal_refresh_thumbnails = parent.signal_refresh_thumbnails
		single = parent.single


		if entity_type=='Shot':
			makeAction(self, 'Use as Sequence Thumbnail',
				        lambda x: self.use_as_seqthumb(first),
				        qicons.gui.jpg,
				        enabled = single)
			self.addSeparator()

		if entity_type=='Sequence':
			def refresh_seqthumbs(*x):
				py = qshot.ROOT + '/sql/_maintenance/sequence_thumbnails.py'
				os.startfile(py)

			makeAction(self, 'Refresh All Sequence Thumbnails',
			           refresh_seqthumbs,
			           qicons.gui.thumbnail_refresh,
			           enabled=True)
		else:
			makeAction(self, 'Refresh Thumbnail',
			           lambda x: signal_refresh_thumbnails.emit(None),
			           qicons.gui.thumbnail_refresh,
			           enabled=True)

		makeAction(self, 'Clear Thumbnail',
		           lambda x: signal_thumbnail_command.emit('clear_thumbnail'),
		           qicons.actions.kill,
		           enabled=True)

		if entity_type == 'Version':
			makeAction(self, 'Clear Filmstrip',
			           lambda x: signal_thumbnail_command.emit('clear_filmstrip'),
			           qicons.actions.kill,
			           enabled=True)

		makeAction(self, 'Open Thumbnail Folder',
		           lambda *x: self.open_thumbnail_parent('thumbnail_path'),
		           qicons.folder_open,
		           enabled=True)

		makeAction(self, 'Open Source Folder',
		           lambda *x: self.open_thumbnail_parent('thumbnail_source'),
		           qicons.folder_open,
		           enabled=True)

		self.addSeparator()

		makeAction(self, 'Thumbnail: Fit All',
		           lambda x: signal_refresh_thumbnails.emit('longest'),
		           qicons.gui.thumbnail_fit_square,
		           enabled=1)

		makeAction(self, 'Thumbnail: Fit Width',
		           lambda x: signal_refresh_thumbnails.emit('width'),
		           qicons.gui.thumbnail_fit_width,
		           enabled=1)

		makeAction(self, 'Thumbnail: Fit Height',
		           lambda x: signal_refresh_thumbnails.emit('height'),
		           qicons.gui.thumbnail_fit_height,
		           enabled=1)
		self.addSeparator()

		makeAction(self, 'Screengrab to Thumbnail',
		           lambda x: signal_command.emit('thumbnail_screengrab', first.sourcedata),
		           r"C:\qvisten_pipeline\qshot-dev\qshot\qt\tank\resources\camera.png")


##		if self.entity_type == 'Version':
##			makeAction(submenu, u'Rotate -90°',
##			           lambda x: self.signal_thumbnail_command.emit('rotate_minus_90'),
##			           qicons.gui.thumbnail_refresh, enabled=True)
##			makeAction(submenu, u'Rotate +90°',
##			           lambda x: self.signal_thumbnail_command.emit('rotate_plus_90'),
##			           qicons.gui.thumbnail_refresh, enabled=True)
##			makeAction(submenu, u'Rotate 180°',
##			           lambda x: self.signal_thumbnail_command.emit('rotate_180'),
##			           qicons.gui.thumbnail_refresh, enabled=True)

	def open_thumbnail_parent(self, what):
		if 'thumbnail' not in self.DADDY.first.sourcedata:
			import datetime
			print 'thumbnail what the fuck'
			self.DADDY.first.sourcedata['thumbnail'] = eval(self.DADDY.first.sourcedata['_thumbnail'])
		thumbnail = self.DADDY.first.sourcedata['thumbnail']

		if thumbnail == 'deferred':
			print 'thumbnail still deferred'
			import datetime
			thumbnail = eval(self.DADDY.first.sourcedata['_thumbnail'])

		#pth = self.first.sourcedata['thumbnail']
		if thumbnail:
			pth = thumbnail.get(what)
			if pth:
				pth = os.path.dirname(pth)
			if not pth:
				# this is sent all the way up to mainWindow, which took forever, and it
				# completely pointless, since grid already has a similar method
				self.DADDY.signal_command.emit('popupMessage',
			                             {'message': 'This entity has no thumbnail',
			                              'timeout': 1000,
			                              'point': self.DADDY._mouseClickPosition})

			elif not os.path.exists(pth):
				self.DADDY.signal_command.emit('popupMessage',
			                             {'message': 'Could not find thumbnail folder',
			                              'timeout': 1000,
			                              'point': self.DADDY._mouseClickPosition})
			else:
				os.startfile(pth)



	def use_as_seqthumb(self, treeItem):
		self.__debug('')
		# MOVE THIS DAMN SHIT SOMEWEHERE!
		self.setCursor(Qt.BusyCursor)
		data = treeItem.sourcedata
		#seq_id, thumb = data['sequence_id'], data['thumbnail'].copy()
		#del(thumb[


		import qshot.sql.model as m
		shot = m.Shot.find_one(m.Shot.id==data['id'])
		seq = m.Sequence.find_one(m.Sequence.id==data['sequence_id'])
		import qshot.reader_new as read3
		latest_version = read3.add_master_version_to_shot([shot])
		seq._thumbnail = latest_version.values()[0]['_thumbnail']
		seq.session.commit()

		self.signal_command.emit('setDirtyPage',
		                         {'page_type': 'Sequence',
		                          'projectname': data['projectname']})
		self.setCursor(Qt.ArrowCursor)



		# 3.0
		# items = parent.getItems()
		# return [x.sourcedata for x in items]
	def firstEntity(self):
		if self.first:
			return self.first.soucedata
		return {}






class ThumbnailMenu(QtGui.QMenu):
	__debug = register_logger(_LOGNAME+'.ThumbnailMenu').debug
	signal_command = QtCore.Signal(str, dict)

	def __init__(self, parent):
		super(ThumbnailMenu, self).__init__(parent)
		self._mouseClickPosition = QtGui.QCursor.pos()
		self.DICT = self.__dict__
		self.DADDY = parent
		subMenu = self
		self._actions = {}

		# this was extracted from main menu class, so still using some
		# functionality from DADDY, cause I'm lazy
		self.entity_type = self.DADDY.entity_type
		self.first = self.DADDY.first

		if self.entity_type=='Shot':
			makeAction(self, 'Use as Sequence Thumbnail',
				        lambda x, kuk=self.first: self.use_as_seqthumb(kuk),
				        qicons.gui.jpg,
				        enabled=self.DADDY.single)
			self.addSeparator()

		if self.entity_type=='Sequence':
			def refresh_seqthumbs(*x):
				py = qshot.ROOT + '\thumbnail\maintenance\sequence_thumbnails.py'
				os.startfile(py)

			self._actions['refresh_all_sequence_thumbnails'] = \
			    makeAction(self, 'Refresh All Sequence Thumbnails',
			               refresh_seqthumbs,
			               qicons.gui.thumbnail_refresh,
			               enabled=True)
		else:
			self._actions['refresh_thumbnail'] = \
			    makeAction(self, 'Refresh Thumbnail',
			           lambda x: self.DADDY.signal_thumbnail_command.emit('refresh'),
			           qicons.gui.thumbnail_refresh,
			           enabled=True)

##			if self.entity_type in ('Shot','Version','Take'):
##				self._actions['refresh_filmstrip_only'] = \
##			    makeAction(self, 'Refresh FilmStrip Only',
##				           lambda x: DADDY.signal_thumbnail_command.emit('refresh_filmstrip_only'),
##				           qicons.gui.thumbnail_refresh,
##				           enabled=True)

		makeAction(self, 'Clear Thumbnail',
		           lambda x: DADDY.signal_thumbnail_command.emit('clear_thumbnail'),
		           qicons.actions.kill,
		           enabled=True)

##		if self.entity_type == 'Version':
##			makeAction(self, 'Clear Filmstrip',
##			           lambda x: DADDY.signal_thumbnail_command.emit('clear_filmstrip'),
##			           qicons.actions.kill,
##			           enabled=True)
		self.addSeparator()

		makeAction(self, 'Open Thumbnail Folder',
		           lambda: self.open_thumbnail_parent('thumbnail'),
		           qicons.folder_open,
		           enabled=True)

		makeAction(self, 'Open Thumbnail Source Folder',
		           lambda: self.open_thumbnail_parent('origin'),
		           qicons.folder_open,
		           enabled=True)

		makeAction(self, 'Open Thumbnail Cache Folder',
		           lambda: self.open_thumbnail_parent('source'),
		           qicons.folder_open,
		           enabled=True)


		self.addSeparator()
		if self.entity_type not in ('Shot','Sequence','Version','Take','Movie'):
			makeAction(self, 'Thumbnail: Crop',
			           lambda x: DADDY.signal_thumbnail_command.emit('crop'),
			           qicons.actions.crop_darkbg,
			           enabled=1)

			makeAction(self, 'Thumbnail: Fit All',
			           lambda x: DADDY.signal_thumbnail_command.emit('longest'),
			           qicons.gui.thumbnail_fit_square,
			           enabled=1)

			makeAction(self, 'Thumbnail: Fit Width',
				            lambda x: DADDY.signal_thumbnail_command.emit('width'),
				            qicons.gui.thumbnail_fit_width,
				            enabled=1)

			makeAction(self, 'Thumbnail: Fit Height',
				            lambda x: DADDY.signal_thumbnail_command.emit('height'),
				            qicons.gui.thumbnail_fit_height,
				            enabled=1)
			self.addSeparator()

			makeAction(self, 'Screengrab to Thumbnail',
				       lambda x: DADDY.signal_command.emit('thumbnail_screengrab', {}),
			           icon = qicons.film.camera_negative.QIcon,)

			makeAction(self, 'Paste Image as Thumbnail',
				       lambda x: DADDY.signal_command.emit('pasteImage', {}),
			           icon = ima.icon2('fa.paste'))
			self.addSeparator()

##		if self.entity_type == 'Version':
##			makeAction(self, u'Rotate -90°',
##			           lambda x: self.signal_thumbnail_command.emit('rotate_minus_90'),
##			           qicons.gui.thumbnail_refresh, enabled=True)
##			makeAction(self, u'Rotate +90°',
##			           lambda x: self.signal_thumbnail_command.emit('rotate_plus_90'),
##			           qicons.gui.thumbnail_refresh, enabled=True)
##			makeAction(self, u'Rotate 180°',
##			           lambda x: self.signal_thumbnail_command.emit('rotate_180'),
##			           qicons.gui.thumbnail_refresh, enabled=True)

	def open_thumbnail_parent(self, what):
		self.__debug('')
		import datetime # *may* need it for thummbnail eval
		# hack 2016-03-10
		data = self.first.sourcedata
		if 'thumbnail' in data:
			thumbnail = data['thumbnail']
		elif '_thumbnail' in data:
			thumbnail = eval(data['_thumbnail'])
		elif 'context_data' in data: # QLoad
			thumbnail = data['context_data']['entity'].thumbnail
		elif 'version_latest' in data:
			if 'thumbnail' in data['version_latest']:
				thumbnail = data['version_latest']['thumbnail']
			else:
				import datetime
				thumbnail = data['version_latest']['thumbnail'] \
					= qshot._extract_thumbnail(data['version_latest'])

		DADDY = self.parent()

		if thumbnail == 'deferred':
			if self.entity_type=='Shot' and not hasattr(data,'_thumbnail'):
				warnings.warn('Shots do not have _thumbnail')
				return
			else:
				warnings.warn('thumbnail still deferred')
			thumbnail = qshot._extract_thumbnail(self.first.sourcedata)

		if thumbnail:
			if what == 'origin':
				pth = thumbnail.get('thumbnail_origin')
			elif what == 'source':
				pth = thumbnail.get('thumbnail_source')
			else:
				pth = thumbnail.get('thumbnail_path')
			if pth:
				pth = os.path.dirname(pth)

			if not pth or not os.path.exists(pth):
				DADDY.signal_command.emit('showPopupThing',
				                          {'message': 'Could not find folder',
				                           'timeout': 1000,
				                           'point': self._mouseClickPosition})
			else:
				os.startfile(pth)

			"""3.0 deprecated?
			if not pth:
				# this is sent all the way up to mainWindow, which took forever, and it
				# completely pointless, since grid already has a similar method
				DADDY.signal_command.emit('popupMessage',
				                          {'message': 'This entity has no thumbnail',
				                           'timeout': 1000,
				                           'point': self._mouseClickPosition})

			elif not os.path.exists(pth):
				DADDY.signal_command.emit('popupMessage',
				                          {'message': 'Could not find thumbnail folder',
				                           'timeout': 1000,
				                           'point': self._mouseClickPosition})
			else:
				os.startfile(pth)
			"""


	def use_as_seqthumb(self, treeItem):
		self.__debug('')
		# MOVE THIS DAMN SHIT SOMEWEHERE!
		self.setCursor(Qt.BusyCursor)
		data = treeItem.sourcedata
		#seq_id, thumb = data['sequence_id'], data['thumbnail'].copy()
		#del(thumb[
		import qshot.sql.model as m
		shot = m.Shot.find_one(m.Shot.id==data['id'])
		seq = m.Sequence.find_one(m.Sequence.id==data['sequence_id'])
		import qshot.reader2
		latest_version = qshot.reader2.add_master_version_to_shot([shot])
		seq._thumbnail = latest_version.values()[0]['_thumbnail']
		seq.session.commit()
		self.signal_command.emit('set_dirty', {'page_type': 'Sequence',
		                                       'projectname': data['projectname'],
		                                       'signal_to_gui': 'NOT IMPLEMENTED'})
		self.setCursor(Qt.ArrowCursor)



class SelectionMenu(QtGui.QMenu):
	def __init__(self, parent, config_page):
		super(SelectionMenu, self).__init__(parent)
		self.config_page = config_page
		self.page_type = self.parent().first['sourcedata']['entity_type']

		self.actions = {
		    'showSelectedOnly': makeAction(self, 'Show Selected Only (Control+Backspace)',
		                                   lambda: self.parentPage().daddy.hide_rows(selected=False),
		                                   qicons.actions.select_row_plus.getQIcon()),
		    'hideSelected': makeAction(self, 'Hide Selected (Alt+Backspace)',
		                                   lambda: self.parentPage().daddy.hide_rows(selected=True),
		                                   qicons.actions.select_row_x.getQIcon())}
		self.addSeparator()
		self.actions['selectAll'] = makeAction(self, 'Select All', self.selectAll)
		self.actions['selectOpposite'] = makeAction(self, 'Select Opposite', self.selectOpposite)
##		self.addSeparator()
##		makeAction(self, 'Save Selection')
##		makeAction(self, 'Restore Selection')
##
##		men = QtGui.QMenu(self)
##		men.setTitle('Saved Selections...')
##		self.addMenu(men)

	def parentPage(self):
		# hacky
		return self.parent().parent().CONTROLLER.parent()

	def getData(self):
		if self.useSelectedRows:
			return [x.sourcedata for x in self.parent().selected]
		else:
			return [it._sourceData_ for it in self.parent().parent().getItems()]

##	def showSelectedOnly(self, *x):
##		shot_ids =  [s.sourcedata['id'] for s in self.parent().selected]
##		sidebar = self.parentPage().daddy.sidebar
##		sidebar.custom_search_checkbox.setVisible(True)
##		sidebar.custom_search_checkbox.setText('Show Selected Only')
##		sidebar.custom_search.setVisible(False)
##		sidebar.custom_search.setText('id:%s' % ','.join(map(str,shot_ids)))
##		sidebar.custom_search.show()
##		sidebar.custom_search_checkbox.setChecked(True)
##		sidebar.accordion_widget.setEnabled(False)
##		sidebar._emit_filters_changed()

	def selectAll(self, *x):
		# 3.0:
		views = self.parent().parent().CONTROLLER.viewManager
		views.selectAll()
		# 2.7:
		##c = self.parent().parent().CONTROLLER
		##c.viewManager.selectAll()


	def selectOpposite(self, *x):
		views = self.parent().parent().CONTROLLER.viewManager
		slected = views.getSelectedIndexes()
		indexes = [x for x in views.getIndexes() if x not in slected]
		views.selectRows(indexes)

##	def hideSelected(self, *x):
##		self.parentPage().daddy.hide_rows(selected=True)


class CopyMenu(QtGui.QMenu):
	useSelectedRows = True
	signal_copyUrl = QtCore.Signal()
	def __init__(self, parent, config_page):
		super(CopyMenu, self).__init__(parent)
		self.config_page = config_page
		self.page_type = self.parent().first['sourcedata']['entity_type']
		view = self.parent().parent()

		if self.page_type in ('Shot','Asset') and CONFIG.debug2.copy_paste:
			self._copyLinkAction = makeAction(self, "Copy Qshot Link  (control+C)",
			                                  lambda x: self.signal_copyUrl.emit(),
			                                  icon = qicons.icons.link)
		else:
			self._copyLinkAction = None

##		self._copyRvLinkAction = makeAction(self, "Copy Rv Link  (control+R)",
##		                                  lambda x: self.signal_copyUrl.emit(),
##		                                  icon = qicons.icons.link)
		#ac.setShortcut('Ctrl+L')
		self.addSeparator()

		makeAction(self, 'Copy %s Names' % self.page_type,
		           lambda *x: self.copyNames())
		makeAction(self, 'Copy %s Names (comma separated)' % self.page_type,
		           lambda *x: self.copyNames(True))
		if self.page_type in ('Version','Take','Movie'):
			makeAction(self, 'Copy Shot Names',
				       lambda *x: self.copyNames2('shotname'))
			makeAction(self, 'Copy Shot Names (comma separated)',
				       lambda *x: self.copyNames2('shotname', True))
		self.addSeparator()
		makeAction(self, 'Copy Column Data',
		           lambda *x: view.CONTROLLER.copyData(view, setClipboard=True))
##		makeAction(self, 'Copy All Columns',
##		           lambda *x: self._copyColumns(visibleOnly=False))
		self.addSeparator()

		# tasks
		if self.page_type in ('Shot','Sequence','Asset'):
			makeAction(self, 'Copy Task Info',
				       lambda *x: self.copyTaskInfo(self.page_type))
		# paths
		if self.page_type=='Shot':
			makeAction(self, 'Copy Latest Version Paths',
				       lambda *x: self.copyPaths('Shot'))

		if self.page_type in ('Asset','Version','Take'):# 'Sequence', 'Version', 'Project', 'Take'):
			makeAction(self, 'Copy Paths',
				       lambda *x: self.copyPaths(self.page_type))

		makeAction(self, 'Copy Thumbnails',
	               lambda *x: self.copyThumbnails())

		# tech stuff
		self.addSeparator()
		makeAction(self, 'Copy SQL Command',
		           self.copySqlCommand)
		makeAction(self, 'Copy Names to Python List',
		           lambda *x: self.copyPython('code'))
		makeAction(self, 'Copy Ids to Python List',
		           lambda *x: self.copyPython('id'))
		self.addSeparator()

		self.copyOptions = {}
		a1 = makeAction(self, 'Use Selected Rows',
		                lambda *x: self.setUseSelectedRows(True),
		                checkable=True, checked=self.useSelectedRows)
		a2 = makeAction(self, 'Use All Rows',
		                lambda *x: self.setUseSelectedRows(False),
		                checkable=True,
		                checked=not self.useSelectedRows,
		                enabled = False)

		self.copyOptions = QtGui.QActionGroup(self)
		self.copyOptions.setExclusive(True)
		self.copyOptions.addAction(a1)
		self.copyOptions.addAction(a2)

	def setClipBoard(self, text):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(text)

	def setUseSelectedRows(self, state):
		self.__class__.useSelectedRows = state

	def getData(self):
		if self.useSelectedRows:
			return [x.sourcedata for x in self.parent().selected]
		else:
			return [it._sourceData_ for it in self.parent().parent().getItems()]

	def copyNames(self, comma_separated=False):
		codes = [x['code'] for x in self.getData()]
		try:
			# get rid of u'unicode indicators'
			codes = map(str, codes)
		except:
			# guess this has unicode - so keep it as is
			pass

		if x['entity_type'] == 'Cut':
			for i,c in enumerate(codes):
				codes[i] = c.split('- ')[1]
		if comma_separated:
			self.setClipBoard(', '.join(codes))
		else:
			self.setClipBoard('\n'.join(codes))
		#self.showPopupMessage(' You can now paste the names wherever. ')

	def copyNames2(self, key, comma_separated=False):
		codes = [x[key] for x in self.getData()]
		try:
			# get rid of u'unicode indicators'
			codes = map(str, codes)
		except:
			# guess this has unicode - so keep it as is
			pass
		codes = h.list_unique(codes)
		if comma_separated:
			self.setClipBoard(', '.join(codes))
		else:
			self.setClipBoard('\n'.join(codes))
		#self.showPopupMessage(' You can now paste the names wherever. ')

	def copySqlCommand(self, *x):
		ids = [x['id'] for x in self.getData()]
		if len(ids)==1:
			where = 'id=%i' % ids[0]
		else:
			where = 'id IN (%s)' % ', '.join(map(str, ids))

		statement = 'SELECT * FROM %s WHERE %s ORDER BY code' % (self.page_type, where)
		print statement
		self.setClipBoard(statement)
		#self.showPopupMessage(' Copied Sql command - paste it wherever. ')

	def copyPython(self, key):
		values = [x[key] for x in self.getData()]
		if all([isinstance(x, long) for x in values]):
			values = map(int, values)
		self.setClipBoard(str(values))

	def copyPaths(self, what):
		paths = []
		if what=='Shot':
			for shot in self.getData():
				path = shot.get('version_latest',{}).get('path_proxy')
				if path:
					paths.append(path.replace('/','\\'))
		elif what=='Asset':
			for ass in self.getData():
				if ass['path_root'] and ass['path_ref']:
					path = (ass['path_root'] +'/'+ ass['path_ref']).replace('/','\\')
					paths.append(path)
		elif what=='Version':
			paths = []
			from qshot.projectpaths.version_path import get_path
			for version in self.getData():
				path = get_path(version, fullres=True) % version['source_in']
				paths.append(path)

		if paths:
			self.setClipBoard('\n'.join(paths))
		else:
			QtGui.QMessageBox.information(self,
			                              'Fuck No', 'Blaaaarrgghhmmppfft',
			                              QtGui.QMessageBox.Ok)

	def copyThumbnails(self):
		from qshot import Path
		import datetime
		files = []
		for entity in self.getData():
			etype = entity['entity_type']
			if etype=='Shot':
				thumb = entity.get('version_latest',{}).get('_thumbnail')
				if thumb:
					thumb = eval(thumb)
					thumb = thumb['thumbnail_path']
					if os.path.exists(thumb % 720):
						files.append(thumb % 720)
					elif os.path.exists(thumb % 320):
						files.append(thumb % 320)
					elif os.path.exists(thumb % 240):
						files.append(thumb % 240)
		print '\n'.join(files)
		mime = QtCore.QMimeData()
		mime.setUrls(map(QtCore.QUrl.fromLocalFile, files))
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setMimeData(mime)
##		QtGui.QMessageBox.information(self, 'Copied Thumbnails',
##		                              'Paste the files into a older in Windows Explorer',
##		                              QtGui.QMessageBox.Ok)

	def copyTaskInfo(self, what):
		entities = self.getData()
		task_by_shot_step = {}
		for e in entities:
			if e['tasks']:
				for t in e['tasks']:
					task_by_shot_step.setdefault(e['code'], {})
					task_by_shot_step[e['code']][t['step']] = t
		task_by_shot_step


		import qshot.config_tasks as config_tasks
		steps = config_tasks.get_steps3(what, e['projectname'])
		steps = dict((st.code, st) for st in steps)

		def extract_info(task, step):
			if not task:
				return step
			else:
				task = task.copy()
				task['step'] = task['step'].capitalize()
				task['status'] = config_tasks.STATUSES.get(task['status']).name
				if task['remaining']:
					task['remaining'] = ('%s d' % task['remaining'])#.rjust(10)
				else:
					task['remaining'] = ''
				if self.page_type == 'Shot' and task['projectname']=='knutsen':
					#return '{step:<10} {status:<10} {usernames:<10} {remaining}'.format(**task)
					return '{step}\t{status}\t{usernames}\t{remaining}'.format(**task)
				else:
					return '{step}\t{status}\t{usernames}'.format(**task)
		lines = []
		for s, shotdata in task_by_shot_step.items():
			for step in steps:
				if step in ('animatic','denoise','editorial'):
					continue
				lines.append([s, steps[step].weight,
				              extract_info(shotdata.get(step), step)])
			lines.append(['','',''])
		text = []
		for l in sorted(lines):
			text.append(l[0]+'\t'+l[2])
		self.setClipBoard('\n'.join(text))

	def showPopupMessage(self, message):
		view = self.parent().parent()
		pos = self.mapTo(view, self.pos())
		view.showPopupMessage(message,
		                      showWhileMouseDown = False,
		                      timeout = 2000)




class FolderMenu(QtGui.QMenu):

	__debug = register_logger(_LOGNAME+'.ViewContextMenu').debug
	from qshot.projectpaths.projectpaths import ProjectPaths as _ProjectPaths

	def __init__(self, parent):
		super(FolderMenu, self).__init__(parent)
		self.setTitle('Folders')
		self.setIcon(qicons.filetype_folder_open.getQIcon())

	def make_folder_action3(self, parent, label, path,
		                    single_selection_only = True,
		                    icon = qicons.filetype_folder_open,
	                        enabled=True):
		#self.__debug('')
		if label == '':
			return parent.addSeparator()

		try:
			if single_selection_only and not self.parent().single:
				enabled = False
		except:
			# FolderButtonMenu hack 38201
			pass # dont care

		action = makeAction(parent, label,
		                    callback = lambda: self.open_dir(path),
		                    icon = icon,
		                    enabled = enabled)
		action.setStatusTip(unicode(path))
		return action

	def open_dir(self, pth):
		# this will be deprecated. Just emit signal, which will be picked up
		# somwhere upstairs and passed on to EntityPage
		self.__debug(pth)
		daddy =  self.parent()
		try:
			if daddy.entity_type == 'Take':
				daddy.signal_command.emit('open_dir_signalBanana', {})
				return
		except:
			# FolderButtonMenu hack 38201
			pass
##			                         [r.treeItemx._sourceData_ for r in self.selected])


		while not os.path.exists(pth):
			#self.__debug('dir not found; trying parent - '+pth)
			if pth == os.path.dirname(unicode(pth)):
				break
			pth = os.path.dirname(unicode(pth))

		if os.path.exists(pth):
			if Path(pth).isfile():
				Path(pth).selectfile()
			else:
				os.startfile(unicode(pth))
		else:
			daddy.showAppMessage('error', 'Oh darn', 'File/folder not found')


##		def open_version_folder(*x):
##			# whats this doing here? Appearantly, this is called from Version menu.
##			# Same command in shotmemnu calls something else
##			for s in self.selected:
##				data = self.first.sourcedata
##				#if data['entity_type'] == 'Version':
##				path = Path(data['path_root'], data['path_base']).parent
##				#else:
##				# what the hell is this good for
##				#path = self.first.sourcedata['parent']
##				if path and path.exists():
##					path.startfile()


class ExportMenuController(QtCore.QObject):
	signal_command = QtCore.Signal(str, dict)

	# hosts the copy menu, which acts slightly differently in context menus and toolbar menus
	def __init__(self, parent, APPX, entity_type, where):
		super(ExportMenuController, self).__init__(parent)
		self.DICT = self.__dict__

		# This is rebuilt every time it's shown, so don't connect to App
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ExportMenuController',
		                                       persistent=False)
		self.where = where
		self.entity_type = entity_type
		self.makeActions()
		self.menu = ExportMenu(parent, self.entity_type, self.actions)
		self.menu.signal_command.connect(lambda *x: self.signal_command.emit(*x))

	def makeActions(self):
		# This is crappy - here we list all actions, but then ``ExportMenu`` decides which actions to add
		entity_name = self.entity_type.capitalize()
		entity_plural = self.entity_type + 's'
		import qshot.entities.shot.page.shot_actions as shot_actions
		self.actions = {
			'export_selected_mov': {
			    'label':    "Export Selected to Quicktime",
			    'callback': lambda: self.signal_command.emit('export_selected_mov', {}),
			    'icon':     qicons.apps.qube,
				'enabled':  qshot.LOCATION not in ('external','animando'),
			    'tooltip':  qhelp.shot_export_mov_selected},

			'export_all_mov': {
			    'label':    "Export All to Quicktime",
			    'callback': lambda: self.signal_command.emit('export_all_mov', {}),
			    'icon':     qicons.apps.qube,
				'enabled':  qshot.LOCATION not in ('external','animando'),
			    'tooltip':  qhelp.shot_export_mov},

			'export_entitylist_webpage': {
			    'label':    'Export '+entity_name+"List WebPage",
			    'callback': lambda: self.signal_command.emit('export_entitylist_webpage', {}),
			    'icon':     qicons.filetypes.webpage,
			    'tooltip':  ('Save a web page containing a basic list of all visible %s, \n'
			                 'including thumbnails and an area where those who prefer \n'
			                 'analogue can write comments.') % entity_plural},

			'export_entity_gallery_webpage': {
			    'label':    'Export '+entity_name+" Gallery",
			    'callback': lambda: self.signal_command.emit('export_entity_gallery_webpage', {}),
			    'icon':     qicons.filetypes.webpage,
			    'tooltip':  ('Save a web page containing a gallery of all visible %s. \n'
			                 'Print it out and use it for wrapping Christmas presents.') % entity_plural},

			'export_excel': {
			    'label':    'Export to Excel (beta)',
			    'callback': lambda: self.exportExcel(),
			    'icon':     qicons.logos.MicrosoftExcel,
			    'tooltip':  ('Export visible data to an Excel spreadsheet')},
			}
		#if self.entity_type=='Shot' and self.appx.projectname=='solan3':
		# This shouldnt be visible in toolbar menu - only selected?
		self.actions['carlos_window'] = {
	        'label':    'Export Annotated Thumbnails',
	        'callback': lambda: self.exportAnnotatedThumbnails(),
	        'icon':     qicons.fileicons.image,
	        'tooltip':  ("Carlos' Pretty Window")}


	def exportExcel(self):
		self.signal_command.emit('export_excel', {})#{'headers': headers, 'data': data})
		self.showPopupMessage(' Exported Excel file to C:/qvisten_pipeline ')


	def exportAnnotatedThumbnails(self):
		self.appx.gui.setBusyCursor()
		shots = self.appx.selectedEntities(None)
##		if 'assets' not in shots[0]:
##			QtGui.QMessageBox.warning(self, 'Not so fast',
##			                          'Please wait until assets have loaded',
##			                          QtGui.QMessageBox.Ok)
		import qshot.projects.solan3.carlos_thumbnails as carlos
		carlos._showInQshot(self.appx.window, shots)
		self.appx.gui.setArrowCursor()


	def showPopupMessage(self, message):
		if self.where == 'contextMenu':
			menu, view = self.parent(),self.parent().parent()
			view = self.parent().parent()
			pos = menu.mapTo(view, menu.pos())
			view.showPopupMessage(message,
				                  showWhileMouseDown = False,
				                  timeout = 4000)



class ExportMenu(QtGui.QMenu):
	signal_command = QtCore.Signal(str, dict)

	def __init__(self, parent, entity_type, actions):
		super(ExportMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.useSelectedRows = False

		self.setTitle('Export')
		self.setIcon(qicons.actions.export.getQIcon())

		if entity_type=='Shot':
			makeAction(self, **actions['export_all_mov'])
			makeAction(self, **actions['export_selected_mov'])
			self.addSeparator()

		makeAction(self, **actions['export_excel'])
		self.addSeparator()

		if entity_type	in ('Shot', 'Asset', 'Sequence'):
			makeAction(self, **actions['export_entitylist_webpage'])
			makeAction(self, **actions['export_entity_gallery_webpage'])

		if 'carlos_window' in actions:
			self.addSeparator()
			makeAction(self, **actions['carlos_window'])


class StatusContextMenu(ViewContextMenu):
	set_status = QtCore.pyqtSignal(unicode, list, unicode)
	# TODO 2015-06-07: Several status menus - task_menu.TaskStatusMenu, status.StatusContextMenu, qgrid.StatusContextMenu

	__debug = qshot.loggers.register_logger('StatusContextMenu').debug

	def add_items_first(self):
		pass

	def add_items_last(self):
		self.addSeparator()
		self.makeAction('Show History',
				        self.SHOW_HISTORY_FUCK_YEAH)
		columnName = self.first.kolumnConfig.nicename
		self.makeAction('Show History (%s)' % columnName,
				        self.SHOW_HISTORY_FUCK_YEAH_column)

	def add_items(self):
		self.__debug('')
		statuses = config_tasks.get_statuses(self.data['entity_type'],
		                                     self.data['projectname'])

		for status in statuses:
			icon = status.icon
			if icon:
				icon = icon.getQIcon()
			self.makeAction(status.name,
						    lambda x, status_code=status.code: self._emit(status_code),
						    icon)
		self.addSeparator()

		qth.makeAction(self, 'Clear Status',
				       lambda x: self._emit(''))
	setup_menu = add_items

	def _emit(self, status_code):
		self.__debug('emit_set_status %s' % (status_code))
		rows = [{'id':   e['id'],
		         'code': e['code'],
				 'entity_type': e['entity_type']}
		        for e in self.selectedEntities()]
		args = {'column': self.first.kolumnConfig.code,
		        'rows': [x['_HASH'] for x in self.selectedEntities()],
		        #'highlight': len(rows)>1,
		        'hello': 93391019,
		        'value': status_code}

		self.signal_command.emit('save_multiple_jan2017', args)

##class TaskStatusContextMenu(StatusContextMenu):
##	def _emit(self, status_code):
##		#self.__debug('emit_set_status %s' % (status_code))
##		if self.first.sourcedata[C.ETYP]=='Task':
##			step = self.first.sourcedata['step']
##			entities = [x['_HASH'].copy() for x in self.selectedEntities()]
##			data_refactor = [x['_HASH'].copy() for x in self.selectedEntities()]
##			for e in data_refactor:
##				e['status'] = status_code
##		else:
##			step = self.first.kolumnConfig.step
##		data = {
##	        'step': step,
##		    'hello': 'qshot.gui.menus.StatusContextMenu._emit-2371',
##	        C.grSave_multiColumns: ['status'],
##	        'entities': entities,
##		    C.gridSave.saveFormat: data_refactor,
##	        'values': {'status': status_code}
##	    }
##		self.signal_command.emit(C.grSave_saveTask, data)