"""
None of this stuff is in use, but keepigit as a reminder"""
from __future__ import print_function

from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
from qshot.qsix import long
from qshot.qsix import basestring
from qshot.qsix import map2
SHOW_LINKBUTTON_1 = False
SHOW_LINKBUTTON_2 = False # next to ProjectMenuButton

def setupLinkMenuButtons(self, lay):
	for w in (self.linkButton, self.linkButton_2):
		w.setIcon(qicons.icons.link24.QIcon)
		w.linkMenu = Linkmenu(w)
		w.linkMenu.copyLink.connect( lambda: self.appx.copy_link())
		w.setMenu(w.linkMenu)

	if SHOW_LINKBUTTON_1:
		lay.addWidget(self.linkButton_2)
	self.linkButton_2.setVisible(SHOW_LINKBUTTON_1)
	self.linkButton.setVisible(SHOW_LINKBUTTON_2)

class Page:
	def copyLink(self, slectedOnly=False):
		if slectedOnly:
			ids = [x['id'] for x in self._pageSelectedEntities()]
		else:
			ids = [x['id'] for x in self.ENTITY_LIST2]
		try:
			project_id = self.project['id']
		except:
			project_id = 0
		text = 'qshot://%s:%i/%s' % (self.page_type, project_id, '-'.join(map2(str, ids)))

		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(text)
		return text

	def setUrl(self, url):
		qshot.RAISE_HELL('setUrl')
		sbar = self.sidebar
		if not sbar or not hasattr(sbar, 'customSearch'):
			return
		sbar.customSearch.setVisible(True)
##		sbar.customSearch.checkBox.setVisible(True)
##		sbar.customSearch.lineEdit.setVisible(True)
		sbar.customSearch.lineEdit.setText(url)
		sbar.customSearch.checkBox.setChecked(True)
		sbar.accordion_widget.setEnabled(False)
		sbar._emit_filters_changed()

	def selectRows(self, entities, scrollTo=True):
		"""3.0 only - not tested with 2.5"""
		qshot.RAISE_HELL('this doesnt belong here  at all')
		ids, codes = [],[]
		if isinstance(entities[0], (int,long)):
			ids = map2(int, entities)
		elif isinstance(entities[0], basestring):
			codes = entities
		else:
			ids = [e['id'] for e in entities]

		self._log.debug('selectRows: %s'%ids)
		indexes = []
		view = self.pageGrid.view3()
		for index in view.getIndexes('EntityPage.selectRows'):
			item = index.internalPointer()
			if item.isGroupingRow:
				continue
			if ids:
				id = item.get('id')['value']
				if id in ids:
					indexes.append(index)
			else:
				code = item.get('code')['value']
				if code in codes:
					indexes.append(index)
		view.selectRows(indexes)

	def _toggle_views(self, which):
		self._log.debug('')
		if not self.widget.isVisible():
			self._log.debug('cancelled; page not visible')
		else:
			self._log.debug('call controller.views.setLayout')
			self.pageGrid.viewMananager._vm_setLayout(which)

class Linkmenu(QtGui.QMenu):
	copyLink = QtCore.Signal()
	pasteLink = QtCore.Signal()

	def __init__(self, parent):
		super(Linkmenu, self).__init__(parent)
		self.setObjectName('Linkmenu')

		from qshot.qt.qthelpers import makeAction
		ac1 = makeAction(self, 'Copy Link',
				         lambda *x: self.copyLink.emit(),
				         qicons.icons.link24)
		ac2 = makeAction(self, 'Paste Link',
				         lambda *x: self.pasteLink.emit(),
				         qicons.icons.link24)
		self.addSeparator()
		qth.makeAction(self, 'Add Bookmark')
		qth.makeAction(self, 'Edit Bookmarks...')
		self.addSeparator()
		qth.makeAction(self, 'Shots April 21', icon=qicons.shotgun.Shot)
		qth.makeAction(self, 'My Fixes', icon=qicons.shotgun.Shot)
		qth.makeAction(self, 'lalala', icon=qicons.shotgun.Shot)
		qth.makeAction(self, 'missing Assets', icon=qicons.shotgun.Asset)


class History(object):
	"""
	Ths History functionality is supposed to let us go back and forth between
	pages, but it's a bit worthless as long as we don't also allow history on
	age filters. We'll keep it as a reminder though - the arrow buttons are
	hidden in the gui, so the use won't have access to the functionality
	except with alt-left, alt-right
	"""
	def __init__(self, loader):
		self.loader = loader
		self.history = []
		self.history_current = 0
		self.window = loader.w

	def add(self, pageType, project):
		# this may have some issues with double entries, but i dont remember how it works
		#if pages.history_current != -1:
		##self.history = self.history[:self.history_current+1]
		##sys.excepthook = shitfuck
		##if not self.history or self.history[-1] != (pageType, project):
		##	self.history.append((pageType, project))
		if self.history_current != -1:
			self.history = self.history[:self.history_current+1]
			self.history_current = -1
		if not self.history or self.history[-1] != (pageType, project):
			self.history.append((pageType, project))

		tip = []
		for i,h in enumerate(self.history):
			project = h[1]
			if project:
				tip.append('%i: %s/%s' % (i,h[0],project['code']))
			else:
				tip.append('%i: %s/%s' % (i,h[0],'None'))

		self.window.gui.nextButton.setStyleSheet('color:yellow')
		self.window.gui.previousButton.setStyleSheet('color:yellow')
		self.window.gui.nextButton.setToolTip('\n'.join(tip))
		self.window.gui.previousButton.setToolTip('\n'.join(tip))

	def go(self, where):
		#self._log.debug('history_go')
		if (self.history_current, where) == (-1, 1):
			return
		try:
			page, project = self.history[self.history_current + where]
		except IndexError:
			return
		print('%s/%s -- %s/%s' % (self.history_current + where,
		                          len(self.history), project, page))
		self.loader._setPage(page, project, addToHistory=False)
		self.history_current = self.history_current + where

def __historyMenu__showMenu(self, pos):
	for ac in self.actions():
		self.removeAction(ac)
	from qshot.qt.qthelpers import makeAction
	history = self.parent().pages.history
	if len(history)<2:
		return
	history = history[:-1]
	history.reverse()
	for entry in history:
		if entry[1] in ('Help', 'Project', 'User', 'MyTasks', 'Note', 'Ticket'):
			projectname = ''
		else:
			projectname = entry[0]['name'] + ' - '
		makeAction(self, '%s%s' % (projectname, entry[1]))

	self.exec_(QtGui.QCursor.pos())

class __BookmarkMenu(QtGui.QMenu):
	set_bookmarked_page = QtCore.pyqtSignal(str, str)

	def __init__(self, parent, parent_window):
		super(BookmarkMenu, self).__init__(parent)
		self._inited = False
		self._parent_window = parent_window

	def showEvent(self, x):
		misc._BookmarkMenu__showEvent(self)
		super(BookmarkMenu, self).showEvent(x)

	def	setPage(self, project, page):
		self._parent_window.setPage(page, project)

	def addBookmark(self, *x):
		misc._BookmarkMenu__addBookmark(self)

	def editBookmarks(self, *x):
		misc._BookmarkMenu__editBookmarks(self)

	def showEvent(self):
		if not self._inited:
			from qshot.qt.qthelpers import makeAction
			bookmarks = [
		        ({'code': 'knutsen', 'name': 'Knutsen', 'id': 408}, 'Shot'),
		        ({'code': 'knutsen', 'name': 'Knutsen', 'id': 408}, 'Asset'),
		        ({'code': 'solan2', 'name': 'Solan og Ludvig 2', 'id': 409}, 'Shot')]

			for project, page in bookmarks:
				makeAction(self, '%s - %s' % (project['name'], page),
			               lambda x, pr=project, pg=page: self.setPage(pr,pg))
			self.addSeparator()
			makeAction(self, 'Add bookmark')
			makeAction(self, 'Edit bokkmarks...')
			self._inited = True


class __CopyPasteLink:

		    #('Alt+C',         lambda: self.app.copy_link(),   'Copy Link'),
		    #('Alt+V',         lambda: self.app.paste_link(),  'Paste Link'),
	class Page:
		def _on_hotkey_pressed(self, hotkey):
			if hotkey == 'Ctrl+C' and not self.pageGrid.view3().isEditing:
				self.widget.signal_command.emit('copy_link',
					                            {'page': self,
					                             'time_called': time.time(),
					                             'secretArgument':2309309})

			elif hotkey == 'Ctrl+V' and not self.pageGrid.view3().isEditing:
				self.widget.signal_command.emit('paste_link',
					                            {'secretArgument':2309309})

				return

	def copy_link(self, setClipboard=True, entities=None):
		"""
		Tried to implement this back in 2016. Never finished
		it, but ought to, so leaving this as a reminder"""
		tm = time.time()
		page = self.window.currentPage()
		if page.pageGrid.view3().isEditing:
			return
		if not entities:
			entities = page._pageSelectedEntities()

		if setClipboard and not entities:
			self.show_warning('Nothing Selected', 'Copy Error')
			return
##		##import qshot.scratch
##		##return qshot.scratch.copyLink(self, entities, setClipboard)
##
##		#if not all([e['entity_type'] in ('Shot','Asset','Version')]
##		if 'time_called' in kwargs:
##			' .-.-.-. copyLink start', round(time.time()-kwargs['time_called'])
##		tm = time.time()
##		if not entities:
##			entities = widget.page()._pageSelectedEntities()
		if not entities:
			return ''
		entity_type = set([x['entity_type'] for x in entities])

		if len(entity_type) > 1:
			self.show_warning('Can only copy one type of entity at a time')
		entity_type = entity_type.pop()

		projectname = set([x.get('projectname') for x in entities])
		ids = map2(str, [x['id'] for x in entities])
		codes = [x['code'] for x in entities]
		len_codes = len(','.join(codes))

		links = ','.join(codes)
		link_attr = 'code'
		if len(links) > 60 \
		   or entity_type not in ('Sequence','Shot','Take','Asset'):
			links = ','.join(ids)
			link_attr = 'id'

		# eg qshot://hakkebakke/Shot/code=q008.7_s042.0
		#    qshot://hakkebakke/Shot/id=24645,26002,24648,24649 ...
		url = 'qshot://%s/%s/%s=%s' % (list(projectname)[0], entity_type, link_attr, links)

		if setClipboard:
			from qshot.qt import QtGui
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(url)
			print(' .-.-.-. copyLink {0:.3f} done'.format(time.time()-tm))

			urlText = url
			if len(url)>80:
				urlText = url[:80]+'...'
			message = ('<b>Copied URL for %i selected %s '
				       'to memory:</b><br>%s') \
				      % (len(entities), entity_type.lower()+'s', urlText)
			self.showPopup(message, 3000)
		return url

	def paste_link(self):
		from qshot.qt import QtGui
		text = QtGui.QApplication.clipboard().text()
		if text.startswith('qshot://'):
			self.showPopupThing('<b>Paste URL:</b><br>'+text, 2000)
			QtGui.QApplication.processEvents()

			projectname, entity_type, values = \
				text.strip().replace('qshot://','').split('/')
			self.window.setPage(entity_type, projectname,
			                    after_switch_args={'setUrl': text.strip()})
		else:
			self.showPopupThing('No Qshot URL in memory', 2000)
##		if secretArgument!=2309309:
##			raise Exception('Not supposed to happen')
##		import qshot.scratch
##		return qshot.scratch.pasteLink(self)

	def parse_link(self, url):
		projectname, entity_type, values = \
				url.strip().replace('qshot://','').split('/')
		values = [x.strip() for x in values.split(',')]
		if all([all([x.isdigit() for x in word]) for word in values]):
			values = map2(int, values)
		return projectname, entity_type, values