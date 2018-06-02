from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
SHOW_LINKBUTTON_1 = True
SHOW_LINKBUTTON_2 = True # next to ProjectMenuButton

def makeTinyHeader(self):
	self.top_navBar_scrollArea.hide()
	self.widget.setMaximumHeight(30)
	self.nextButton.hide()
	self.previousButton.hide()
	self.linkButton.hide()
	#self.horizontalLayout_4.addWidget(self.loginButton)
	self.horizontalLayout_4.addWidget(self.toolButton)
	self.toolButton.setIcon(qicons.actions.config.QIcon)
	self.appx.gui.set_widget_stylesheet('header_toolButton', self.toolButton)

def setupLinkMenuButtons(self, lay):
	for w in (self.linkButton, self.linkButton_2):
		w.setIcon(qicons.icons.link24.QIcon)
		w.linkMenu = Linkmenu(w)
		w.linkMenu.copyLink.connect( lambda: self.appx.copy_link())
		w.linkMenu.pasteLink.connect(lambda: self.appx.paste_link())
		w.setMenu(w.linkMenu)

	if SHOW_LINKBUTTON_1:
		lay.addWidget(self.linkButton_2)
	self.linkButton_2.setVisible(SHOW_LINKBUTTON_1)
	self.linkButton.setVisible(SHOW_LINKBUTTON_2)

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

		page, project = self.history[self.history_current + where]
		print '%s/%s -- %s/%s' % (self.history_current + where, len(self.history), project, page)
		self.loader.x_setPage(page, project, addToHistory=False)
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