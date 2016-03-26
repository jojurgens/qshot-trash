import time
import qshot
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.entities.user.find as user_find

class LoginButton(QtGui.QPushButton):
	signal_userSelected = QtCore.Signal(object)

	def setup(self, mainWindow):
		self.mainWindow = mainWindow
		self.menu = LoginMenu(mainWindow.centralWidget())
		self.setMenu(self.menu)
		self.menu.signal_userSelected.connect(self._on_user_selected)
		self.setMenu(self.menu)
		self._on_user_selected(self.menu.user, True)


	def _on_user_selected(self, user, blockSignals=False):
		if user:
			qshot.LoggedInUser.set_user(user)
			self.setStyleSheet('''
			QPushButton{
				   color:rgb(50,50,50);
				   background-color: transparent;}
			QPushButton:hover{color:orange;}''')
			self.setText(qshot.LoggedInUser.name.capitalize())

			# ask daddy to change page that depends on which user is selected
			# TODO: Use signal
			if not blockSignals:
				if self.mainWindow.currentPage().page_type in ('Note', 'Task'):
					self.mainWindow.currentPage().load()

		#self.mainWindow.gui.set_note_count()
		self.signal_userSelected.emit(user)



class LoginMenu(QtGui.QMenu):
	signal_userSelected = QtCore.Signal(object)
	user = None

	def __init__(self, parent):
		super(LoginMenu, self).__init__(parent)
		logged_in_user = qshot.LoggedInUser.name.lower()
		tm = time.time()

		users = user_find.CachedQueries()

		if CONFIG.debug['print_query_timing']:
			print '    query users 3829:', round(time.time()-tm, 4)

		grini    = [usr for usr in users.active if usr['location'] and usr['location'].lower() == 'grini']
		external = [usr for usr in users.active if usr['location'] and usr['location'].lower() == 'external']
		oslo     = [usr for usr in users.active if usr['location'] and usr['location'].lower() not in ('grini','external')]
		animando = [usr for usr in users.users  if usr['location'] and usr['location'].lower() == 'animando']
		#units    = [usr for usr in users.shooting_units]
		def make_menu(menu, users):
			for usr in users:
				ac = qth.makeAction(menu, usr['name'],
					                lambda x, u=usr: self.signal_userSelected.emit(u),
					                qicons.shotgun.HumanUser,
					                checkable=False)
				if usr['shortname'] and usr['shortname'].lower()==logged_in_user:
					#ac.setChecked(True)
					self.user = usr
					self.signal_userSelected.emit(usr)
		submenu = QtGui.QMenu(self)
		submenu.setTitle('Qvisten Oslo')
		self.addAction(submenu.menuAction())
		make_menu(submenu, oslo)

		submenu = QtGui.QMenu(self)
		submenu.setTitle('Qvisten Grini')
		self.addAction(submenu.menuAction())
		make_menu(submenu, grini)

		submenu = QtGui.QMenu(self)
		submenu.setTitle('External')
		self.addAction(submenu.menuAction())
		make_menu(submenu, external)

		if 'qshot-dev' in __file__\
			or qshot.LOCATION=='animando':
			submenu = QtGui.QMenu(self)
			submenu.setTitle('animando')
			self.addAction(submenu.menuAction())
			make_menu(submenu, animando)

		submenu = QtGui.QMenu(self)
		submenu.setTitle('Inactive')
		self.addAction(submenu.menuAction())
		make_menu(submenu, users.inactive)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9725')

		
"""
		self.loginButton.setGeometry(QtCore.QRect(0, 0, 85, 23))
		self.loginButton.setMinimumSize(QtCore.QSize(60, 0))
		self.loginButton.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.loginButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.loginButton.setStyleSheet(_fromUtf8("QPushButton{\n"
"	color:rgb(240,0,0);\n"
"	background-color: transparent;\n"
"	text-align:right;\n"
"}\n"
"QPushButton:hover{color:orange;}"))
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/qshot/entities/User.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.loginButton.setIcon(icon)
		self.loginButton.setIconSize(QtCore.QSize(14, 14))
		self.loginButton.setFlat(True)
"""

##		submenu = QtGui.QMenu(self)
##		submenu.setTitle('Shooting Unit')
##		self.addAction(submenu.menuAction())
##		make_menu(submenu, units)