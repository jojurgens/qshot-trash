import time
import qshot
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG

class SelectUserButton(QtGui.QPushButton):
	signal_userSelected = QtCore.Signal(object)

	def setup(self, selectUser=None):
		self.menu = UserListMenu(self, selectUser)
		self.setMenu(self.menu)
		self.menu.signal_userSelected.connect(self._on_user_selected)
		self.setMenu(self.menu)
		self._user = None
		if selectUser:
			self._on_user_selected(self.menu.user, True)

	def _on_user_selected(self, user, blockSignals=False):
		self.setText(user['name'])
		self.signal_userSelected.emit(user)
		self._user = user

	def user(self):
		return self._user
	getValue = user


class LoginButton(SelectUserButton):
	def setup(self, selectUser=None):
		selectUser = selectUser or qshot.LoggedInUser.name.lower()
		super(LoginButton, self).setup(selectUser)

	def _on_user_selected(self, user, blockSignals=False):
		if user:
			qshot.LoggedInUser.set_user(user)
			self.setStyleSheet('''QPushButton{color:rgb(50,50,50);
			                                  background-color: transparent;}
			                      QPushButton:hover{color:orange;}''')
			self.setText(qshot.LoggedInUser.name.capitalize())
			self

			# Ask daddy to change page that depends on which user is selected
			# TODO: Use signal
			if not blockSignals:
				if self.mainWindow.currentPage().page_type in ('Note', 'Task'):
					self.mainWindow.currentPage().load()

		#self.mainWindow.gui.set_note_count()
		self.signal_userSelected.emit(user)


def get_active_users_by_location():
	import qshot.entities.user.find as user_find # lazy import
	users = user_find.CachedQueries()

	oslo     = [usr for usr in users.active if usr['location'] and usr['location'].lower() not in ('grini','external','animando')]
	grini    = [usr for usr in users.active if usr['location'] and usr['location'].lower() == 'grini']
	external = [usr for usr in users.active if usr['location'] and usr['location'].lower() in ('external','',None)]
	animando = [usr for usr in users.active if usr['location'] and usr['location'].lower() == 'animando']

	locations = {
	    'oslo':     ['Qvisten Oslo', oslo],
	    'grini':    ['Qvisten Grini', grini],
	    'animando': ['Animando', animando],
	    'external': ['External', external],
	    'inactive': ['Inactive', users.inactive]}
	locations['default'] = locations['oslo']
	return locations


class UserListMenu(QtGui.QMenu):
	signal_userSelected = QtCore.Signal(object)
	user = None

	def __init__(self, parent, selectUser=None):
		super(UserListMenu, self).__init__(parent)
		self.setObjectName('UserListMenu')
		entries = get_active_users_by_location()
		self.user = None

		#try:
		top_menu = entries.pop(qshot._LOCATION, entries.pop('oslo'))
		self._make_menu(self, top_menu[1], selectUser)
		self.addSeparator()
		#except Exception as err:
		#	print 'UserMenu top items error', repr(err)

		for x in ('grini', 'animando', 'external', 'inactive'): # dbconfig
			label, users = entries[x]
			if users:
				submenu = QtGui.QMenu(self)
				submenu.setObjectName('UserListMenu/%s' % x)
				submenu.setTitle(label)
				self.addAction(submenu.menuAction())
				self._make_menu(submenu, users, selectUser)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9725')


	def _make_menu(self, menu, users, selectUser):
		# separate users so those that have `assign_tasks` come first
		##print '\n', menu.objectName()
		users1 = [x for x in users if x['assign_tasks']]
		users2 = [x for x in users if not x['assign_tasks']]

		#foundUser = False
		for usr in users:
			if usr is None:
				menu.addSeparator()
				continue
			ac = qth.makeAction(menu, usr['name'],
			                    lambda x, u=usr: self.signal_userSelected.emit(u),
			                    qicons.shotgun.HumanUser,
			                    checkable=False)
			if usr['login'] and selectUser and usr['login'].lower()==selectUser.lower():
				ac.setChecked(True)
				self.user = usr
				self.signal_userSelected.emit(usr)
				#foundUser = True
			elif usr['shortname'] and usr['shortname'].lower()==selectUser:
				ac.setChecked(True)
				self.user = usr
				self.signal_userSelected.emit(usr)
				#foundUser = True

		# @340948 cheap hack for errors with shortname not matching login name
		if selectUser and not self.user:
			for usr in users:
				#print menu.objectName(), usr['login'] and usr['login'].lower()==selectUser, '   ',selectUser, usr

				if usr and usr['login']:
					if selectUser.lower()=='birtles' and usr['id']==216:
						# Why so much truble with Birtles?
						self.user = usr
					elif usr['login'] and usr['login'].lower()==selectUser:
						self.user = usr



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

class LoginDialog(QtGui.QDialog):
	userSelected = QtCore.Signal(object)
	def __init__(self, parent):
		super(LoginDialog, self).__init__(parent)
		self.user = None
		self.mainLayout = QtGui.QVBoxLayout(self)

		self.label = QtGui.QLabel('Gotta log in, yo')
		self.button = SelectUserButton(self)
		self.button.signal_userSelected.connect(self._userSelected)
		self.button.setup()
		self.okButton = QtGui.QPushButton('Ok')
		self.okButton.clicked.connect(self.accept)
		self.mainLayout.addWidget(self.label)
		self.mainLayout.addWidget(self.button)
		self.mainLayout.addWidget(self.okButton)
		self.setLayout(self.mainLayout)

		self.setWindowFlags(self.windowFlags() & ~Qt.WindowCloseButtonHint);

	def _userSelected(self, user):
		self.user = user

	def accept(self):
		if not self.user:
			self.label.setText('Dude, come on')
		else:
			self.userSelected.emit(self.user)
			self.okImHappy = True
			self.close()

	def closeEvent(self, event, force=False):
		if not self.user:
			self.label.setText('Seriously, how hard can it be')
		if hasattr(self, 'okImHappy'):
			super(LoginDialog, self).closeEvent(event)
		else:
			event.ignore()





if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = LoginDialog(None)
	widget.resize(60,30)
	def yeah(x):
		print x
	widget.userSelected.connect(yeah)
	widget.show()
	app.exec_()