# -*- coding: utf-8-*-

import os, sys, time
from functools import partial
import warnings

import qshot
from qshot import constants as c
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.lib.helpers as h
import qshot.icons2 as qicons
import qshot.config as config
import qshot.config.gui as config_gui
import qshot.config.tasks as config_tasks
import qshot.qt.spyder.icon_manager as ima
import qshot.gui.tooltips as qhelp
import qshot.thumbnail
from qshot.qt.qthelpers import makeAction

from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)


class MainMenuBar(object):

	def __init__(self, widget):
		# TODO: Extract menus to separate classes - having it in ui file is stoopid
		self.menuBar = widget.menuBar
		widget.menuWidget.layout().addWidget(self.menuBar)
		self._menuWidget = widget.menuWidget

		#self.toolMenu = widget._menuBar_toolmenu
		self.createMenu = widget.menuCreate

		#assert isinstance(widget, Header)
		# Hackety Boing!
		# Very hacky: Add various stuff to the menu - whether we will have a menuBar
		# is still being tested, so won't spend too much time on it at this point
		#self.toolMenu.setTitle('Tools')
		##self.toolMenu.setStyleSheet('background-color:rgb(245,245,245);color:rgb(40,40,40)')
		#self.menuBar.addMenu(self.toolMenu)
		#self.menuBar.addMenu(self.toolMenu.debugMenu)

		# Set up create actions
		kw = {'app': widget.appx, 'parent': widget.centralwidget}
		widget.actionCreateProject.triggered.connect(lambda: actions.createEntity('Project', **kw))
		widget.actionCreateUser.triggered.connect(lambda: actions.createEntity('User', **kw))
		widget.actionCreateAsset.triggered.connect(lambda: actions.createEntity('Asset', **kw))
		widget.actionCreateSequence.triggered.connect(lambda: actions.createEntity('Sequence', **kw))
		widget.actionCreateShot.triggered.connect(lambda: actions.createEntity('Shot', **kw))
		widget.actionCreateTask.triggered.connect(lambda: actions.createEntity('Task', **kw))


		self.createMenu.addSeparator()


		qth.makeAction(self.createMenu, 'Run Jupyter',
			           callback = self.runJupyter,
			           icon = qicons.qshot.cut)

		self.createMenu


		m = QtGui.QMenu(self.menuBar);
		m.setTitle('Help');
		self.menuBar.addMenu(m)

		#widget._menuBar_toolmenu.debugMenu.setStyleSheet('background-color:rgb(245,245,245);color:rgb(40,40,40)')
		if not qshot.core.SCHEME=='light':
			self.menuBar.setStyleSheet(self._styleSheet)


	_styleSheet = """
	QMenuBar {
	    background-color: rgb(245,245,245);
	    color: rgb(60,60,60);
	}

	QMenuBar::item {
	    spacing: 3px; /* spacing between menu bar items */
	    padding: 1px 4px;
	    background: transparent;
	    /*border-radius: 4px;*/
	}

	QMenuBar::item:selected { /* when selected using mouse or keyboard */
	    background: rgb(215,215,215);
	}
	QMenuBar::item:pressed {
	    background: rgb(215,215,215);
	}
	QMenu {
	    color: rgb(60,60,60);
	    background-color: white;
	    margin: 2px; /* some spacing around the menu */
	}

	QMenu::item {
	    padding: 2px 25px 2px 20px;
	    border: 1px solid transparent; /* reserve space for selection border */
	}

	QMenu::item:selected {
	    border-color: darkblue;
	    background: rgba(100, 100, 100, 150);
	}

	QMenu::icon:checked { /* appearance of a 'checked' icon */
	    background: gray;
	    border: 1px inset gray;
	    position: absolute;
	    top: 1px;
	    right: 1px;
	    bottom: 1px;
	    left: 1px;
	}
	/*
	QMenu::separator {
	    height: 2px;
	    background: r;
	    margin-left: 10px;
	    margin-right: 5px;
	}*/

	QMenu::indicator {
	    width: 13px;
	    height: 13px;
	}
	"""

	def runJupyter(self):
		notebook_path = ''
		notebook_path = r"C:\Python27\Scripts\jupyter-notebook.exe"
		if not os.path.exists(notebook_path):
			QtGui.QMessageBox.warning(self, 'Missing required modules',
			                          'Jupyter has not been installed on this machine.',
			                          QtGui.QMessageBox.Ok)
			return
		# Windows only?
		os.system('start %s  --notebook-dir="%s"'
		          % (notebook_path, qshot.ROOT_PACKAGE + r'\scripts\jupyter'))


class ViewContextMenu(QtGui.QMenu):
	_log = getLogger(_LOGNAME+'.ViewContextMenu')

	signal_play = QtCore.pyqtSignal()
	signal_play_selected = QtCore.pyqtSignal()
	signal_reloadData = QtCore.pyqtSignal()
	signal_command = QtCore.pyqtSignal(str, object)

	signal_set_task_value = QtCore.pyqtSignal(dict)
	signal_set_task_multiple_values = QtCore.pyqtSignal(dict)

	appCommand = QtCore.pyqtSignal(str, dict)
	"""A signal that is passed all the way up to the App and executed there. Not really in use"""

	signal_thumbnail_command = QtCore.pyqtSignal(str)

	def __init__(self, parent, APPX):
		tm = time.time()
		self._log.debug('menu init start')
		self.DICT = self.__dict__

		# This is rebuilt every time it's shown, so don't connect to App
		self.APP_HACK = APPX

		guiWidget = parent.CONTROLLER.parent()
		self.parentPage = guiWidget.page
		assert hasattr(self.parentPage, 'pageGrid')

		self._mouseClickPosition = QtGui.QCursor.pos()
		super(ViewContextMenu, self).__init__(parent)

		self.hovered.connect(self.showActionToolTip)
		# Remove darkened background on disabled menu items
		self._dontDarkenDisabled()

		self.selected = parent.getSelected()
		self.selectedItems = parent.getSelectedItems()
		self.single = len(self.selected)==1
		self.first = self.selected and self.selected[0] or {}
		self.firstItem = self.selectedItems and self.selectedItems[0] or None
		self.something_selected = len(self.selected)>0

		if self.first: # hack
			self.firstEntity = self.first.sourcedata
			self.entity_type = self.firstEntity['entity_type']
		else:
			self.firstEntity = {}
			self.entity_type = ''

		self.add_items_first()
		self.add_items()
		self.add_items_last()

		self._log.debug('menu init done: %s s' % round(time.time()-tm, 3))

	@property
	def data(self):
		qshot.RAISE_HELL('firstEntity')
		return self.firstEntity

	def _debug_info(self):
		"""Extracts some basic info about the menu. This is added to RollBar error reports."""
		data = {}
		try:
			f = self.first.sourcedata
			data['ERRLOG: first selected entity'] = (f.get('projectname'), f.get('code'),
			                                        f.get('id'), f.get('entity_type'))
			window = self.parent().topLevelWidget()
			data['ERRLOG: page'] = window.currentPage()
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
		self._log.debug('Emit save_multiple_sep2014')
		self.signal_command.emit('save_multiple_sep2014',
		                         {'entities': entities,
		                          'key': code,
		                          'after_save_NEW_callback': after_save_NEW_callback,
		                          'value': value})

	def add_items_first(self):
		if not self.first:
			return
		conf = self.first.kolumnConfig

		if 'ListView' in str(self.parent()):
			if self.first.sourcedata['entity_type'] in ('Asset', 'User', 'Shot',
			                                            'Take', 'Version', 'Assetfile'):
				self.makeAction('Edit Tags...', # show tag edit gui
				                lambda *x: self.show_multi_edit_gui('tags', 'tagstr'),
				                icon = qicons.qshot.Tag)
		elif conf.datatype == 'bool' and conf.editable:
			self.makeAction('Check',# % conf.nicename,
		                    lambda *x: self.emit_save(conf.code, True),
		                    icon = QtGui.QIcon(':/icons/checkBox/checked.png'))
			self.makeAction('Uncheck',# % conf.nicename,
		                    lambda *x: self.emit_save(conf.code, False),
		                    icon=QtGui.QIcon(':/icons/checkBox/unchecked.png'))

		elif len(self.selected)>1:
			if (conf.datatype in ('str','int','float')
			    and conf.editable and conf.multiEdit
			    and conf.code!='code'):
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
			import qshot.actions.create_files_gui as create_files_gui
			create_files_gui.taskMenu_assetCommands(self)

		if self.first.kolumnConfig.datatype in ('filmstrip', 'thumbnail'):
			self._addThumbnailMenu()
			self.addSeparator()
		elif self.first.kolumnConfig.code == 'hack':
			# Strange new bug> After dropping a thumbnail on a view that ISN'T
			# grouped, we suddenly get the wrong column here when the thumbnail is
			# right clicked. Doesn't really matter, so just show the menu in any case
			self._addThumbnailMenu()
			self.addSeparator()
		elif 'ListView' in str(self.parent()):
			self._addThumbnailMenu()
			self.addSeparator()

		if config_gui.menu_rv_playcommands(data):
			self.setupRvPlayActions()
			self.addSeparator()

		self._addCopyMenu()
		self._addSelectionMenu()
		self._addPushMenus()

	def _addCopyMenu(self):
		self.copyMenu = CopyMenu(self, {'page_type': 'Shot'})
		self.copyMenu.signal_copyUrl.connect(
		    lambda x: self.signal_command.emit('copyUrl', {'what': 'rv'}))
		self.addMenu(self.copyMenu)
		self.copyMenu.setTitle('Copy')
		self.copyMenu.setIcon(qicons.actions.paste.getQIcon())

	def _addSelectionMenu(self):
		if config_gui.menu_selection(self.parentPage.page_type)\
		    and not self.parent_is_subtab():
			self.selectionMenu = SelectionMenu(self, {'page_type': 'Shot'})
			if config_gui.menu_toplevel_selection_actions:
				self.addAction(self.selectionMenu.actions['showSelectedOnly'])
				self.addAction(self.selectionMenu.actions['hideSelected'])
				self.selectionMenu.removeAction(self.selectionMenu.actions['showSelectedOnly'])
				self.selectionMenu.removeAction(self.selectionMenu.actions['hideSelected'])
			self.addMenu(self.selectionMenu)
			self.selectionMenu.setTitle('Selection')
			self.selectionMenu.setIcon(qicons.actions.select_row.getQIcon())

	def _addPushMenus(self):
		if (self.entity_type in config_gui.menu_push_priority
		    and self.first.kolumnConfig.code=='priority'):
			self.makeAction('Push Priority to Tasks',
			                lambda *x: self.signal_command.emit('push_priority_to_tasks', {}),
			                icon=ima.icon2('fa.sort-numeric-asc',
			                               color=QtGui.QColor(200, 200, 200)))
		elif (self.entity_type in config_gui.menu_push_production_order
		      and  self.first.kolumnConfig.code=='production_order'):
			self.makeAction('Push Priority to Shots',
			                lambda *x: self.signal_command.emit('push_priority_to_shots', {'tasks': False}),
			                icon=ima.icon2('fa.sort-numeric-asc',
			                               color=QtGui.QColor(200, 200, 200)))
			self.makeAction('Push Priority to Shots and Tasks',
			                lambda *x: self.signal_command.emit('push_priority_to_shots', {'tasks': True}),
			                icon=ima.icon2('fa.sort-numeric-asc',
			                               color=QtGui.QColor(200, 200, 200)))

	def add_items(self):
		pass

	def add_items_last(self):
		self.exportMenu = ExportMenuController(self, self.APP_HACK, self.entity_type, 'contextMenu')
		self.exportMenu.signal_command.connect(
	        lambda *x: self.signal_command.emit(*x))
		self.addMenu(self.exportMenu.menu)

		if self.entity_type in config_gui.menu_retire:
			self.addSeparator()
			self.makeAction("Delete "+self.entity_type,
			                self.retire,
			                qicons.actions.kill,
			                tooltip = qhelp.delete_entity)

		# Embed Step/Status menus in Task boxView contextMenu. Broken
		##if isinstance(self.parent(), QtGui.QListView):
		##	# Embed Step/Status menus in Task boxView contextMenu. Broken
		##	if self.entity_type=='Task':
		##		import qshot.entities.task.page.task_menu as task_menu
		##
		##		class TaskMenuInAnotherMenu_boom_boom(task_menu._TaskSummaryMenu_base):
		##			def __init__(self, DADDY):
		##				self.IN_BOX = True
		##				self.selected = DADDY.selected
		##				self.first = DADDY.first
		##				self.link_type = DADDY.firstEntity['link_type']
		##				self.step = DADDY.firstEntity['step']
		##				self.columnConfig = self.first.kolumnConfig
		##				self.projectname = DADDY.firstEntity['projectname']
		##				self.setup_menu(parent_menu=DADDY)
		##
		##			def makeAction(self, *args, **kwargs):
		##				return makeAction(self, *args, **kwargs)
		##
		##		TaskMenuInAnotherMenu_boom_boom(self)
		##		self.addSeparator()

		url = self.first.sourcedata.get('url', '')

		if url:
			self.makeAction('Load Web Page',
			                lambda x, url=url: self.load_url(url),
			                qicons.icons.publish)
		self.addSeparator()
		self.makeAction('Show History',
		                self.showHistoryWindow,
		                actionName='show_row_history')

		columnName = self.first.kolumnConfig.nicename
		self.makeAction('Show History (%s)' % columnName,
		                self.showColumnHistoryWindow,
		                actionName='show_column_history')

		if config.debug['show_menu_labels']:
			self.makeAction('m-6328')

		self.addSeparator()
		self.makeAction('Show Info Message',
	                    partial(self.showAppMessage,'info', 'Hey!',
		                        'A pregnant goldfish is called a twit'))
		self.makeAction('Show Warning Message',
	                    partial(self.showAppMessage, 'warn', 'Oh Noes!',
		                        'Look behind you!'))
		self.makeAction('Show Error Message',
	                    partial(self.showAppMessage, 'error', 'Wrongness',
		                        'You have fucked up. AGAIN. Please ask for a reduced salary this month.'))

	def parent_is_subtab(self):
		page = self.parentPage
		return self.parentPage.config_page['is_subtab']

	def showAppMessage(self, level, title, message):
		self._log.debug('emit appCommand %s' % c.signal_showAppMessage)
		self.appCommand.emit(c.signal_showAppMessage,
		                     {'level': level, 'title':title, 'message': message})

	def load_url(self, url):
		self._log.debug(url)
		import webbrowser
		webbrowser.open_new_tab(url)

	def show_multi_edit_gui(self, dataType='', columnName=''):
		self._log.debug('%s/%s' % (dataType, columnName))
		import qshot.gui.tagEditor2 as tagEditor2
		if dataType=='tags':
			tagEditor2.showTagDialog(self, self.selectedEntities(),
			                         columnName or self.first.kolumnConfig.code,
			                         'show_multi_edit_gui')
		else:
			import qshot.scratch
			qshot.scratch.show_multi_edit_gui(self)

	def _delete_or_purge(self, operation):
		self._log.debug(operation)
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
				self.signal_reloadData.emit()

	def retire(self, *x):
		self._delete_or_purge('delete')

	def purge(self, *x):
		self._delete_or_purge('purge')

	def searchReplacePaths(self):
		self._log.debug('')
		appi = qshot.core.get_app_from_parent(self)
		if not getattr(self, '_searchReplacePathsWidget', None):
			from qshot.gui.widgets.filepath_widgets import ChangePathsAction
			entities = self.selectedEntities()
			self.searchReplacePathsAction = \
			    ChangePathsAction(appi, self.first.sourcedata['entity_type'],
			                      self.first.kolumnConfig.code,
			                      getEntitiesFunction=self.selectedEntities)
		self.searchReplacePathsAction.showGui(self)

	def showHistoryWindow(self):
		self._log.debug('')
		import qshot.gui.misc as misc
		misc.showHistoryWindow(
		    self.parent().topLevelWidget(),
		    self.first.sourcedata['entity_type'],
		    self.first.sourcedata['id'])

	def showColumnHistoryWindow(self):
		self._log.debug('')
		import qshot.gui.misc as misc
		misc.showHistoryWindow(
		    self.parent().topLevelWidget(),
		    self.first.sourcedata['entity_type'],
		    self.first.sourcedata['id'],
		    column =  self.first.kolumnConfig.code)

	def setupRvPlayActions(self):
		self._log.debug('')
		if self.something_selected:
			#if self.entity_type == 'Shot' and self.first.kolumnConfig['name'] == 'takes'
			self.makeAction('Play Selected in Rv',
						lambda x: self._emit_signal('signal_play_selected', self.signal_play_selected),
						qicons.film.play_smallArrow_darktheme)
		self.makeAction('Play All in Rv',
		                lambda x: self.signal_play.emit(),
		                qicons.film.play_darktheme)

	def _addThumbnailMenu(self, refresh=True):
		self.thumbnailMenu = ThumbnailMenu(self)
		self.thumbnailMenu.setTitle('Thumbnails')
		self.thumbnailMenu.signal_command.connect(self.signal_command)
		self.thumbnailMenu.signal_thumbnail_command.connect(self.signal_thumbnail_command)
		self.addMenu(self.thumbnailMenu)

	def makeAction(self, *args, **kwargs):
		return makeAction(self, *args, **kwargs)

	def _emit_signal(self, what, signal, *args):
		self._log.debug('emit '+what)
		signal.emit(*args)

	def selectedEntities(self):
		try:
			# Hack. We need to access page to figure out what is selected when
			# this menu is shown anywhere else than in the grid - such as
			# the toolbar Folders button
			page = self.toolbarParentPage
			return page.selectedEntities()
		except: # ok
			return [x.sourcedata for x in self.parent().getSelected()]

	def selectedRows(self):
		return self.selected

	def entities(self):
		return self.parent().CONTROLLER.sourceData()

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
				pos = QtCore.QPoint(actionGeo.x() - textWidth - 10, actionGeo.y() - 20)
			else:
				pos = QtCore.QPoint(actionGeo.x()+self.rect().width(), actionGeo.y() - 20)

			if tip != action.text() and tip+'...' != action.text():
				QtGui.QToolTip.showText(pos, tip,
			                            action.parent(),
			                            action.parent().actionGeometry(action))

	def _dontDarkenDisabled(self):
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
		           lambda x: signal_command.emit(c.THUMBNAIL_SCREENGRAB, first.sourcedata),
		           r"C:\qvisten_pipeline\qshot-dev\qshot\qt\tank\resources\camera.png")

	def open_thumbnail_parent(self, what):
		self._log.debug(what)
		if 'thumbnail' not in self.DADDY.first.sourcedata:
			import datetime
			print 'thumbnail what the fuck'
			self.DADDY.first.sourcedata['thumbnail'] = eval(self.DADDY.first.sourcedata['_thumbnail'])
		thumbnail = self.DADDY.first.sourcedata['thumbnail']

		if thumbnail == 'deferred':
			print 'thumbnail still deferred'
			import datetime
			thumbnail = eval(self.DADDY.first.sourcedata['_thumbnail'])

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
		self._log.debug('')
		# MOVE THIS DAMN SHIT SOMEWEHERE! (July 2015)
		self.setCursor(Qt.BusyCursor)
		data = treeItem.sourcedata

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


class ThumbnailMenu(QtGui.QMenu):
	_log = getLogger(_LOGNAME+'.ThumbnailMenu')

	signal_command = QtCore.Signal(str, dict)
	signal_thumbnail_command = QtCore.pyqtSignal(str)


	def __init__(self, parent):
		super(ThumbnailMenu, self).__init__(parent)
		self._mouseClickPosition = QtGui.QCursor.pos()
		self.DICT = self.__dict__
		self.DADDY = parent # Deep coupling, I know.
		subMenu = self
		self._actions = {}

		# this was extracted from main menu class, so still using some
		# functionality from self.DADDY, cause I'm lazy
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
			           lambda x: self.signal_thumbnail_command.emit('refresh'),
			           qicons.gui.thumbnail_refresh,
			           enabled=True)

##			if self.entity_type in ('Shot','Version','Take'):
##				self._actions['refresh_filmstrip_only'] = \
##			    makeAction(self, 'Refresh FilmStrip Only',
##				           lambda x: self.signal_thumbnail_command.emit('refresh_filmstrip_only'),
##				           qicons.gui.thumbnail_refresh,
##				           enabled=True)

		makeAction(self, 'Clear Thumbnail',
		           lambda x: self.signal_thumbnail_command.emit('clear_thumbnail'),
		           qicons.actions.kill,
		           enabled=True)

##		if self.entity_type == 'Version':
##			makeAction(self, 'Clear Filmstrip',
##			           lambda x: self.signal_thumbnail_command.emit('clear_filmstrip'),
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
			           lambda x: self.signal_thumbnail_command.emit('crop'),
			           qicons.actions.crop_darkbg,
			           enabled=1)

			makeAction(self, 'Thumbnail: Fit All',
			           lambda x: self.signal_thumbnail_command.emit('longest'),
			           qicons.gui.thumbnail_fit_square,
			           enabled=1)

			makeAction(self, 'Thumbnail: Fit Width',
				            lambda x: self.signal_thumbnail_command.emit('width'),
				            qicons.gui.thumbnail_fit_width,
				            enabled=1)

			makeAction(self, 'Thumbnail: Fit Height',
				            lambda x: self.signal_thumbnail_command.emit('height'),
				            qicons.gui.thumbnail_fit_height,
				            enabled=1)
			self.addSeparator()

			makeAction(self, 'Screengrab to Thumbnail',
				       lambda x: self.DADDY.signal_command.emit(c.THUMBNAIL_SCREENGRAB, {}),
			           icon = qicons.film.camera_negative.QIcon,)

			makeAction(self, 'Paste Image as Thumbnail',
				       lambda x: self.DADDY.signal_command.emit(c.PASTE_IMAGE, {}),
			           icon = ima.icon2('fa.paste'))
			self.addSeparator()

	def open_thumbnail_parent(self, what):
		self._log.debug(what)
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
					= qshot.thumbnail.extract_thumbnail(data['version_latest'])

		DADDY = self.parent()

		if thumbnail == 'deferred':
			if self.entity_type=='Shot' and not hasattr(data,'_thumbnail'):
				warnings.warn('Shots do not have _thumbnail')
				return
			else:
				warnings.warn('thumbnail still deferred')
			thumbnail = qshot.thumbnail.extract_thumbnail(self.first.sourcedata)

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

	def use_as_seqthumb(self, treeItem):
		self._log.debug('')
		# MOVE THIS DAMN SHIT SOMEWEHERE!
		self.setCursor(Qt.BusyCursor)
		data = treeItem.sourcedata
		import qshot.sql.model as m
		shot = m.Shot.find_one(m.Shot.id==data['id'])
		seq = m.Sequence.find_one(m.Sequence.id==data['sequence_id'])
		import qshot.reader_new as read3
		latest_version = read3.add_master_version_to_shot([shot], map_entity=False,
		                                                  caller='use_as_seqthumb')
		seq._thumbnail = latest_version.values()[0]['_thumbnail']
		seq.session.commit()
		self.signal_command.emit('set_dirty', {'page_type': 'Sequence',
		                                       'projectname': data['projectname'],
		                                       'signal_to_gui': 'NOT IMPLEMENTED'})
		self.setCursor(Qt.ArrowCursor)



class SelectionMenu(QtGui.QMenu):
	_log = getLogger(_LOGNAME+'.SelectionMenu')

	def __init__(self, parent, config_page):
		super(SelectionMenu, self).__init__(parent)
		self.config_page = config_page
		self.page_type = self.parent().first['sourcedata']['entity_type']

		self.actions = {
		    'showSelectedOnly': makeAction(self, 'Show Selected Only (Control+Backspace)',
		                                   lambda: self.parentPage().hideRows(selected=False),
		                                   qicons.actions.select_row_plus.getQIcon()),
		    'hideSelected': makeAction(self, 'Hide Selected (Alt+Backspace)',
		                                   lambda: self.parentPage().hideRows(selected=True),
		                                   qicons.actions.select_row_x.getQIcon())}
		self.addSeparator()
		self.actions['selectAll'] = makeAction(self, 'Select All', self.selectAll)
		self.actions['selectOpposite'] = makeAction(self, 'Select Opposite', self.selectOpposite)

	def parentPage(self):
		# hacky
		return self.parent().parent().CONTROLLER.parent().daddy

	def getData(self):
		if self.useSelectedRows:
			return [x.itemRowSourceData for x in self.parent().selected]
		else:
			return [it.itemRowSourceData for it in self.parent().parent().getItems()]

	def selectAll(self, *x):
		self._log.debug('')
		views = self.parent().parent().CONTROLLER.viewManager
		views.selectAll()

	def selectOpposite(self, *x):
		self._log.debug('')
		views = self.parent().parent().CONTROLLER.viewManager
		slected = views.getSelectedIndexes()
		indexes = [x for x in views.getIndexes() if x not in slected]
		views.selectRows(indexes)


class CopyMenu(QtGui.QMenu):
	_log = getLogger(_LOGNAME+'.CopyMenu')

	useSelectedRows = True
	signal_copyUrl = QtCore.Signal(str)

	def __init__(self, parent, config_page):
		super(CopyMenu, self).__init__(parent)
		self.config_page = config_page
		self.page_type = self.parent().first['sourcedata']['entity_type']
		view = self.parent().parent() # damnit

		if self.page_type in ('Shot','Asset') and config.beta.copy_paste:
			self._copyLinkAction = makeAction(self, "Copy Qshot Link  (control+C)",
			                                  lambda x: self.signal_copyUrl.emit('qshot'),
			                                  icon = qicons.icons.link)
		else:
			self._copyLinkAction = None

		if self.page_type in ('Shot', 'Version', 'Sequence', 'Take', 'Task'):
			self._copyRvLinkAction = makeAction(self, "Copy Rv Link",#  (Control+R)",
			                                    lambda x: self.signal_copyUrl.emit('rv'),
			                                    icon = qicons.apps.rv)
		elif self.page_type=='Assetfile':
			ent = self.parent().selectedEntities()[0]
			##if ent['format'] in ('imseq', 'movie'):
			self._copyRvLinkAction = makeAction(self, "Copy Rv Link",#  (Control+R)",
		                                        lambda x: self.signal_copyUrl.emit('rv'),
		                                        icon = qicons.apps.rv)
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
		makeAction(self, 'Copy Column Data...',
	               lambda *x: QtGui.QMessageBox.information(self, 'bah', 'This command has been moved to the export menu'),
		           icon = qicons.gui.columns)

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
		           lambda *x: self.copyPythonList('id'))
		makeAction(self, 'Copy Data to Python Dict', self.copyPythonDict)
		self.addSeparator()

		self.copyOptions = {}

		a1 = makeAction(self, 'Use Selected Rows',
		                lambda *x: self.setUseSelectedRows(True),
		                checkable=True,
		                checked=self.useSelectedRows)
		a2 = makeAction(self, 'Use All Rows',
		                lambda *x: self.setUseSelectedRows(False),
		                checkable=True,
		                checked=not self.useSelectedRows)

		self.copyOptions = QtGui.QActionGroup(self)
		self.copyOptions.setExclusive(True)
		self.copyOptions.addAction(a1)
		self.copyOptions.addAction(a2)

	def setClipBoard(self, text):
		self._log.debug('')
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(text)

	def setUseSelectedRows(self, state):
		self._log.debug('')
		self.__class__.useSelectedRows = state

	def getData(self):
		if self.useSelectedRows:
			return [x.sourcedata for x in self.parent().selected]
		else:
			return [it.itemRowSourceData
			        for it in self.parent().parent().getItems()] # 2.7.7: self.parent().parent().CONTROLLER.sourceData()

	def copyNames(self, comma_separated=False):
		self._log.debug('')
		codes = [x['code'] for x in self.getData()]
		try:
			# get rid of u'unicode indicators'
			codes = map(str, codes)
		except:
			# guess this has unicode - so keep it as is
			pass

		if x['entity_type'] == 'Cut':
			for i, code in enumerate(codes):
				codes[i] = code.split('- ')[1]
		if comma_separated:
			self.setClipBoard(', '.join(codes))
		else:
			self.setClipBoard('\n'.join(codes))
		#self.showPopupMessage(' You can now paste the names wherever. ')

	def copyNames2(self, key, comma_separated=False):
		self._log.debug('')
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
		self.setClipBoard(statement)
		self._log.debug(statement[:100])
		#self.showPopupMessage(' Copied Sql command - paste it wherever. ')

	def copyPython(self, key):
		values = [x[key] for x in self.getData()]
		if all([isinstance(x, long) for x in values]):
			values = map(int, values)
		self.setClipBoard(str(values))
		self._log.debug(str(values)[:100])

	def copyPythonDict(self):
		def clean_dict(row):
			row = row.copy()
			for k in ('_HASH', '_properties', '_property_schema',
			          '_rowCachedAttributes18', '_rowColumnConfig18', '_rowSourceData18',
			          '_ICON_PIXMAP', '_ICON_STATUS', '_note_count', '_thumbnail',
			          '_html_summary_data', '_html_summary_dates', '_html_summary_frames',
			          '_thumbnail2', '_note_count'):
				row.pop(k, None)

			for k, v in row.items():
				try:
					if k=='entity' and row['entity_type']=='Task':
						row[k] = qshot._entity_hash(row['project'])
					elif k.startswith('Version>'):
						row.pop(k)
					elif k=='thumbnail':
						row.pop('_thumbnail', '')
						row['thumbnail'] = row['thumbnail'].copy()
						for k in ('f-rev', 'filmstrip', 't-rev', 'thumbnail', 'ext',
						          'source_in', 'source_out', 'time_convert', 'step',
						          'moved', 'version_id',
							      'filmstrip_frames', 'filmstrip_gapsize', 'filmstrip_framenums',
							      ):
							row['thumbnail'].pop(k, None)
					elif k=='project':# and isinstance(v, dict):
						row['project'] = qshot._entity_hash(row['project'])
					elif isinstance(v, Path):
						row[k] = unicode(v)
					elif isinstance(v, long):
						row[k] = int(v)
					elif isinstance(v, dict):
						row[k] = clean_dict(v)
					elif isinstance(v, list):
						for i, item in enumerate(v):
							if isinstance(item, dict):
								v[i] = clean_dict(item)
				except:
					pass
			return row

		rows = []
		for row in self.getData():
			rows.append(clean_dict(row))

		import pprint
		text = pprint.pformat(rows)
		self.setClipBoard(text)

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
			self._log.debug(','.join(paths)[:100])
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

		self._log.debug(','.join(files)[:100])
		mime = QtCore.QMimeData()
		mime.setUrls(map(QtCore.QUrl.fromLocalFile, files))
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setMimeData(mime)
		self.showPopupMessage('Copied Thumbnails. Paste the files into a folder in Windows Explorer.')

	def copyTaskInfo(self, what): # probably deprecate this
		self._log.debug('')
		entities = self.getData()
		task_by_shot_step = {}
		for e in entities:
			if e['tasks']:
				for t in e['tasks']:
					task_by_shot_step.setdefault(e['code'], {})
					task_by_shot_step[e['code']][t['step']] = t

		steps = config_tasks.get_steps(what, e['projectname'])
		steps = dict((st.code, st) for st in steps)

		def extract_info(task, step):
			self._log.debug('')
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
	_log = getLogger(_LOGNAME+'.FolderMenu')

	def __init__(self, parent):
		super(FolderMenu, self).__init__(parent)
		self.setTitle('Folders')
		self.setIcon(qicons.filetype_folder_open.getQIcon())

	def make_folder_action3(self, parent, label, path,
		                    single_selection_only = True,
		                    icon = qicons.filetype_folder_open,
	                        enabled=True):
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
		self._log.debug(pth)
		daddy =  self.parent()
		try:
			if daddy.entity_type == 'Take':
				daddy.signal_command.emit('open_dir_signalBanana', {})
				return
		except:
			pass

		while not os.path.exists(pth):
			#self._log.debug('dir not found; trying parent - '+pth)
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


class ExportMenuController(QtCore.QObject):
	_log = getLogger(_LOGNAME+'.ExportMenuController')
	signal_command = QtCore.Signal(str, dict)

	# hosts the copy menu, which acts slightly differently in context menus and toolbar menus
	def __init__(self, parent, APPX, entity_type, where):
		super(ExportMenuController, self).__init__(parent)
		self.DICT = self.__dict__

		# This is rebuilt every time it's shown, so don't connect to App
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ExportMenuController',
		                                       persistent=False)
		self.where = where
		self.actions = None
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
				'enabled':  qshot._LOCATION not in ('external','animando'),
			    'tooltip':  qhelp.shot_export_mov_selected},

			'export_all_mov': {
			    'label':    "Export All to Quicktime",
			    'callback': lambda: self.signal_command.emit('export_all_mov', {}),
			    'icon':     qicons.apps.qube,
				'enabled':  qshot._LOCATION not in ('external','animando'),
			    'tooltip':  qhelp.shot_export_mov},

			c.EXPORT_ENTITYLIST_HTML: {
			    'label':    'Export '+entity_name+"List WebPage",
			    'callback': lambda: self.signal_command.emit(c.EXPORT_ENTITYLIST_HTML, {}),
			    'icon':     qicons.filetypes.webpage,
			    'tooltip':  ('Save a web page containing a basic list of all visible %s, \n'
			                 'including thumbnails and an area where those who prefer \n'
			                 'analogue can write comments.') % entity_plural},

			c.EXPORT_GALLERY_HTML: {
			    'label':    'Export '+entity_name+" Gallery",
			    'callback': lambda: self.signal_command.emit(c.EXPORT_GALLERY_HTML, {}),
			    'icon':     qicons.filetypes.webpage,
			    'tooltip':  ('Save a web page containing a gallery of all visible %s. \n'
			                 'Print it out and use it for wrapping Christmas presents.') % entity_plural},

			c.EXPORT_EDL: {
			    'label':    'Export EDL',
			    'callback': self.exportEdl,
			    'icon':     qicons.qshot.cut,
			    'tooltip':  ('Export visible data to an Excel spreadsheet')},

			c.SUBMIT_CACHE: {
			    'label':    'Submit Cache',
			    'callback': self.submitCache,
			    'icon':     qicons.apps.qube,
			    'tooltip':  ('Export visible data to an Excel spreadsheet')},

		    c.EXPORT_CSV: {
			    'label':    'Export Data 2019 funky beta',
			    'callback': lambda: self.exportExcel2019(),
			    'icon':     qicons.logos.MicrosoftExcel,
			    'tooltip':  ('Export visible data to CSV, Excel and similar')},
			}

		if self.entity_type in ('Sequence', 'Shot'):
			for operation, step in [('start','anim'),('end','anim'),
				                    ('start','light'),('end','light')]:
				label = ('{} {}'.format('Starting' if operation=='start' else 'Ending',
					                    'Animation' if step=='anim' else 'Lighting'))
				callback = lambda x, op=operation, st=step: \
				    self.signal_command.emit(c.EXPORT_FREDSFUNKYFLYER,
				                             {'operation': op, 'step': st})
				self.actions['%s_%s_%s' % (c.EXPORT_FREDSFUNKYFLYER, step, operation)] = {
					'label':    label,
					'callback': callback,
					'icon':     qicons.filetypes.webpage,
					'tooltip':  ('Arntzen wanted this')}

		try:
			# https://github.com/qvistenanimation/qshot/issues/36
			# Cannot get app.project while building subpage, because App asks
			# the page, and it doesnt exist yet
			if self.entity_type=='Shot' and self.appx.projectname=='solan3':
				# This shouldn't be visible in toolbar menu - only selected?
				self.actions['carlos_window'] = {
					'label':    'Export Annotated Thumbnails',
					'callback': lambda: self.exportAnnotatedThumbnails(),
					'icon':     qicons.fileicons.image,
					'tooltip':  ("Carlos' Pretty Window")}
		except:
			print('Carlos Window error')

	def exportExcel2019(self):
		self._log.debug('')
		self.signal_command.emit(c.EXPORT_CSV, {})

	def exportEdl(self):
		self._log.debug('')
		self.signal_command.emit(c.EXPORT_EDL, {})#{'headers': headers, 'data': data})

	def submitCache(self):
		self._log.debug('')
		self.signal_command.emit(c.SUBMIT_CACHE, {})#{'headers': headers, 'data': data})

	def exportAnnotatedThumbnails(self):
		self._log.debug('')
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
		#isinstance(actions, ExportMenuController.actions)
		self.DICT = self.__dict__
		self.useSelectedRows = False

		self.setTitle('Export')
		self.setIcon(qicons.actions.export.getQIcon())
		makeAction(self, **actions[c.EXPORT_CSV])
		self.addSeparator()

		if entity_type=='Shot':
			makeAction(self, **actions['export_all_mov'])
			makeAction(self, **actions['export_selected_mov'])
			makeAction(self, **actions[c.EXPORT_EDL])
			self.addSeparator()

		if entity_type in ('Shot','Sequence'):
			self.addSeparator()
			makeAction(self, **actions[c.SUBMIT_CACHE])
			self.addSeparator()
			makeAction(self, **actions[c.EXPORT_FREDSFUNKYFLYER+'_anim_start'])
			makeAction(self, **actions[c.EXPORT_FREDSFUNKYFLYER+'_anim_end'])
			makeAction(self, **actions[c.EXPORT_FREDSFUNKYFLYER+'_light_start'])
			makeAction(self, **actions[c.EXPORT_FREDSFUNKYFLYER+'_light_end'])
			self.addSeparator()

		self.addSeparator()

		if entity_type	in ('Shot', 'Asset', 'Sequence'):
			makeAction(self, **actions['export_entitylist_webpage'])
			makeAction(self, **actions[c.EXPORT_GALLERY_HTML])

		if 'carlos_window' in actions:
			self.addSeparator()
			makeAction(self, **actions['carlos_window'])
