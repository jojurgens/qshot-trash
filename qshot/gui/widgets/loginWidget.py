# -*- coding: utf-8-*-
from __future__ import print_function
import time

import qshot
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG


class SelectUserButton(QtGui.QPushButton):
	userSelectedSignal = QtCore.Signal(object)

	def setup(self, selectUser=None):
		self.menu = UserListMenu(self, selectUser)
		self.setMenu(self.menu)
		self.menu.userSelectedSignal.connect(self._on_user_selected)
		self.setMenu(self.menu)
		self._user = None
		if selectUser:
			self._on_user_selected(self.menu.user, True)

	def _on_user_selected(self, user, blockSignals=False):
		self.setText(user['name'])
		self.userSelectedSignal.emit(user)
		self._user = user

	def user(self):
		"""Get the currently selected user. This value is set by the menu's ``userSelectedSignal``"""
		if self._user['name'] != self.text():
			qshot.RAISE_HELL('User menu mismatch')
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

			# Ask daddy to change page that depends on which user is selected
			# TODO: Use signal
			if not blockSignals:
				# Oh dear God
				if hasattr(self, 'mainWindow'):
					if self.mainWindow.currentPage().page_type in ('Note', 'Task'):
						self.mainWindow.currentPage().load()

		#self.mainWindow.gui.set_note_count()
		self.userSelectedSignal.emit(user)


def get_active_users_by_location():
	import qshot.entities.user.find as user_find # lazy import
	users = user_find.CachedQueries()

	imaginary = [usr for usr in users.active
				 if usr['shortname'] in ('Hes-2d', 'Hes-Editorial', 'Kajsaedit',  'Kt3_2d',
									  'KT3-Editorial', 'Generic freelancer')]
	oslo     = [usr for usr in users.active
				if str(usr['location']).lower() not in ('external',) and usr not in imaginary]
	external = [usr for usr in users.active
				if str(usr['location']).lower() in ('external','','None') and usr not in imaginary]
	locations = {
	    'oslo':     ['Qvisten Oslo', oslo],
	    'external': ['External', external],
	    'inactive': ['Inactive', users.inactive],
		'imaginary': ['Imaginary Users', imaginary]}
	for k in locations:
		locations[k][1] = sorted(locations[k][1],
								 key=lambda x: (x['name'] or 'zzzz').lower())
	locations['default'] = locations['oslo']
	return locations


class UserListMenu(QtGui.QMenu):
	userSelectedSignal = QtCore.Signal(object)
	user = None
	_populated = False
	_users = None

	def __init__(self, parent, selectUser=None, lazy=False):
		super(UserListMenu, self).__init__(parent)
		self.setObjectName('UserListMenu')
		self.user = None
		self._selectUser = selectUser
		if not lazy:
			self.populate()

	def populate(self):
		entries = self.__class__._users = get_active_users_by_location()
		try:
			mainUsers = entries.pop(qshot._LOCATION, entries.pop('oslo'))[1]
			alphabetized = {
				'A-J':  [usr for usr in mainUsers if usr['name'][0].lower() in list('abcdefghij')],
				'K-N':  [usr for usr in mainUsers if usr['name'][0].lower() in list('klmn')],
				u'O-Å': [usr for usr in mainUsers if usr['name'][0].lower() not in list('abcdefghijklmn')]
				}
			for letters in ('A-J', 'K-N', u'O-Å'):
				submenu = QtGui.QMenu(self)
				submenu.setObjectName('UserListMenu/%s' % letters)
				submenu.setTitle(letters)
				self.addAction(submenu.menuAction())
				self._makeMenu(submenu, alphabetized[letters], self._selectUser)
		except:
			# just to be on the safe side since this hasnt been tested much.
			# fall back to old menu
			mainUsers = entries.pop(qshot._LOCATION, entries.pop('oslo'))
			self._makeMenu(self, top_menu[1], self._selectUser)
		self.addSeparator()

		for x in ('external', 'imaginary', 'inactive'): # dbconfig
			label, users = entries[x]
			if users:
				submenu = QtGui.QMenu(self)
				submenu.setObjectName('UserListMenu/%s' % x)
				submenu.setTitle(label)
				self.addAction(submenu.menuAction())
				self._makeMenu(submenu, users, self._selectUser)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9725')

	def _makeMenu(self, menu, users, selectUser):
		# separate users so those that have `assign_tasks` come first
		## users1 = [x for x in users if x['assign_tasks']]
		## users2 = [x for x in users if not x['assign_tasks']]

		for usr in users:
			if usr is None:
				menu.addSeparator()
				continue
			ac = qth.makeAction(menu, usr['name'],
			                    lambda x, u=usr: self.userSelectedSignal.emit(u),
			                    qicons.shotgun.HumanUser,
			                    checkable=False)
			if usr['login'] and selectUser and usr['login'].lower()==selectUser.lower():
				ac.setChecked(True)
				self.user = usr
				self.userSelectedSignal.emit(usr)
				#foundUser = True
			elif usr['shortname'] and usr['shortname'].lower()==selectUser:
				ac.setChecked(True)
				self.user = usr
				self.userSelectedSignal.emit(usr)
				#foundUser = True

		# @340948 cheap hack for errors with shortname not matching login name
		if selectUser and not self.user:
			for usr in users:
				if usr and usr['login']:
					if selectUser.lower()=='birtles' and usr['id']==216:
						# Why so much truble with Birtles?
						self.user = usr
					elif usr['login'] and usr['login'].lower()==selectUser:
						self.user = usr


	def showEvent(self, e):
		if not self._users:
			self.populate()
		super(UserListMenu, self).showEvent(e)



class LoginDialog(QtGui.QDialog):
	userSelectedSignal = QtCore.Signal(object)
	def __init__(self, parent):
		super(LoginDialog, self).__init__(parent)
		self.user = None
		self.mainLayout = QtGui.QVBoxLayout(self)

		self.label = QtGui.QLabel('Gotta log in, yo')
		self.button = SelectUserButton(self)
		self.button.userSelectedSignal.connect(self._userSelected)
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
			self.userSelectedSignal.emit(self.user)
			self.okImHappy = True
			self.close()

	def closeEvent(self, event, force=False):
		if not self.user:
			self.label.setText('Seriously, how hard can it be')
		if hasattr(self, 'okImHappy'):
			super(LoginDialog, self).closeEvent(event)
		else:
			event.ignore()

def _demo(what='button', exec_=True):
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

	if what=='button':
		widget = SelectUserButton(None)
		widget.setup()
		widget.resize(60,30)
		widget.setText('User')
	else:
		widget = LoginDialog(None)
		widget.resize(60,30)

	def yeah(x):
		print(x)

	widget.userSelectedSignal.connect(yeah)
	if exec_:
		widget.show()
		qapp.exec_()
	return widget

def _demoUserButton():
	widget = SelectUserButton(None)
	widget.setup()
	widget.resize(60,30)
	widget.setText('User')
	return widget

if __name__=='__main__':
	_demo()