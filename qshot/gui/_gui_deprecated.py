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