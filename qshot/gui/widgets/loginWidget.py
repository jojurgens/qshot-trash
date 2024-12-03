# -*- coding: utf-8-*-
from qshot.qsix import basestring, unicode
from functools import partial
import qshot
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.qt.omnibar.omnibar as omnibar
import qshot.qt.omnibar.loader as loader

# ToDo: Merge ProjectMenu and UserMenu



class SelectUserButton(QtGui.QPushButton):
	"""A button that opens a dropdown menu to select a user."""
	userSelectedSignal = QtCore.Signal(object)

	_setupLoginButton = lambda slf, *x, **xx: slf.setup(*x, **xx)

	def setup(self, selectUser=None, hohey=False):
		"""Set up the button with a UserListMenu and connect its signals."""
		if not selectUser:
			selectUser = qshot.LoggedInUser.data

		if hohey:
			self.menu = UserListMenu(self, selectUser)
			self.setMenu(self.menu)
			self.menu.userSelectedSignal.connect(self.userSelected)
			self.setMenu(self.menu)

		self._user = None
		if selectUser['code']=='unknown_user':
			self.setText('Not Logged In')
			self.setStyleSheet('color:red')
		elif hohey:
			self.userSelected(self.menu.user, True)
		else:
			self.userSelected(selectUser, True)

		self.setFlat(True)

	def userSelected(self, user, blockSignals=False):
		"""Set the button text and emit the userSelectedSignal."""
		self.setText(user['name'])
		_setUserToolTip(self)
		self.userSelectedSignal.emit(user)
		self._user = user

	def user(self):
		"""Get the currently selected user. This value is set by the menu's ``userSelectedSignal``"""
		if self._user['name'] != self.text():
			# Raise hell if there's a mismatch between the selected user and the button text.
			qshot.RAISE_HELL('User menu mismatch')
		return self._user
	getValue = user

	def _cycleUsers(self, direction):
		"""Cycle to the next or previous user in the list."""
		if qshot.USERNAME in qshot.config.MEGAUSERS:
			# Get the list of all users from the UserListMenu.
			allUsers = self.menu._users['all'][1]
			# Find the position of the current user in the list.
			currentUserPos = allUsers.index(self._user)
			# Calculate the position of the next or previous user.
			goToUser = allUsers[currentUserPos+direction]
			self.userSelected(goToUser)

	def setPreviousUser(self):
		"""Cycle to the previous user in the list."""
		self._cycleUsers(-1)

	def setNextUser(self):
		"""Cycle to the next user in the list."""
		self._cycleUsers(1)
"""
class LoginButton(SelectUserButton):
	def setup(self, selectUser=None):
		selectUser = selectUser or qshot.LoggedInUser.name.lower()
		super(LoginButton, self).setup(selectUser)

	def userSelected(self, user, blockSignals=False):
		if user:
			qshot.LoggedInUser.set_user(user)
			self.setStyleSheet('''
			    QPushButton{color:rgb(50,50,50);
			        background-color: transparent;}
			        QPushButton:hover{color:orange;}
			''')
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

"""
def _setUserToolTip(widget):
	try:
		user = qshot.LoggedInUser._userdata
		widget.setToolTip(
	        '<table>'
	        u'<tr><td><b>Name:</b>         </td><td>{name}</td></tr>'
	        u'<tr><td><b>Login:</b>        </td><td>{login}</td></tr>'
	        u'<tr><td><b>Mail:</b>         </td><td>{email}</td></tr>'
	        u'<tr><td><b>Gui Name:</b> </td><td>{shortname}</td></tr>'
	        u'<tr><td><b>Id:</b>           </td><td>{id}</td></tr>'
	        '</table>'
	        .format(**user)
	    )
	except:
		qshot.report_exception()

##def _setupLoginButton(button, # type: SelectUserButton
##                      callback, # type: callable
##                      where=''):
##	qshot.LoggedInUser._get_user()
##	user = qshot.LoggedInUser._userdata
##	if user['login'] in qshot.config.SUPERUSERS:
##		button._setupLoginButton(user['login'], hohey=where=='qclock')
##		button.userSelectedSignal.connect(callback)
##		button.userSelectedSignal.connect(callback)
##	else:
##		button._setupLoginButton(user['login'], hohey=False)



def get_active_users_by_location():
	"""
	Returns a dict of users by category, something like this... ::

       {
       'default': [
           'Qvisten Oslo',
           [{
             'entity_type': 'User', 'id': 1234,  'location': 'Oslo',
             'active': 1, 'assign_tasks': 0,
             'code': 'bobby_bang',
             'email': 'bobby.bang@qvisten.no',
             'login': 'bobby.bang', 'name': 'Bobby Bang',
             'payment_type': 'Salary', 'shortname': 'Bobby.b', 'tb': 99
            } ...
           ],
       'editorial': ['Editorial',
                     [{'code': 'fullgass_editorial','email': 'fla-editorial@qvisten.no',...},
                      {'code': 'sb2_edit', 'email': 'sb2_editorial@qvisten.no',...}
       'external': ['External',
                    [{'code': 'danish_animator', 'location': 'External'}...
       'imaginary': ['Imaginary Users',
                     [{'code': 'GenericAnimationDirector',
                       'location': 'CyberSpace',
                       'login': 'GenericAnimationDirector',},
                      {'location': 'CyberSpace',
                       'login': 'GenericCFXArtist',
                       'name': 'CFX Artist',...
                       'assign_tasks': 1,

	"""

	import qshot.entities.user.find as user_find # lazy import
	users = user_find.CachedQueries()

	editorial = [
		usr for usr in users.active
		if usr['shortname']
		in (
			'Hes-2d', 'Kajsaedit', 'Kt3_2d',
			'Generic freelancer', 'Animera_A', 'Animera_B'
		)
		or 'editorial' in usr['shortname'].lower()
	]
	imaginary = [
		usr for usr in users.inactive + users.active
		if usr['location'].lower() == 'cyberspace'
	]
	oslo = [
		usr for usr in users.active
		if unicode(usr['location']).lower() not in ('external','None')
		and usr not in imaginary
	]
	external = [
		usr for usr in users.active
		if unicode(usr['location']).lower() in ('external','None')
		and usr not in imaginary
	]
	locations = {
	    'oslo':      ['Qvisten Oslo',    oslo],
	    'external':  ['External',        external],
	    'inactive':  ['Inactive',        users.inactive],
		'editorial': ['Editorial',       editorial],
		'imaginary': ['Imaginary Users', imaginary]
	}
	for k in locations:
		locations[k][1] = sorted(
			locations[k][1], key=lambda x: (x['name'] or 'zzzz').lower()
		)
	locations['default'] = locations['oslo']
	return locations


class UserListMenu(QtGui.QMenu):
	"""Used by the (mostly deprecated) login widget, and by task context menus and similar"""
	userSelectedSignal = QtCore.Signal(object)
	signal_command = QtCore.Signal(str, object)
	user = None
	_populated = False
	_users = None

	def __init__(self, parent, selectUser=None, lazy=False):
		super(UserListMenu, self).__init__(parent)
		self.setObjectName('UserListMenu')
		self.user = None
		self._selectUser = selectUser
		if selectUser and isinstance(selectUser, basestring):
			qshot.RAISE_HELL('yeah, okay')

		entries, mainUsers = self.getUsers()
		self.__class__._users = entries

		self.omnibar = self._buildOmniBar( mainUsers + entries['external'][1])
		wac = QtGui.QWidgetAction(self)
		wac.setDefaultWidget(self.omnibar)
		self.addAction(wac)

		self.populate(entries, mainUsers)

	def getUsers(self):
		entries = get_active_users_by_location()
		mainUsers = entries.pop('oslo', entries.pop('default'))[1]
		mainUsers = sorted(
			mainUsers + entries['external'][1],
			key=lambda usr: usr['shortname'].lower()
		)
		return entries, mainUsers

	def populate(self, entries, mainUsers):
		limiters = [
			('A-C', list('abc')),
			('D-F', list('def')),
			('G-J', list('ghij')),
			('K-L', list('kl')),
			('M-N', list('mn')),
			(u'O-S', list(u'opqrs')),
			(u'T-Å', list(u'tuvwxyzæøå'))
		]
		alphabetized = {}
		firstletter = lambda usr: (usr['name'] or usr['shortname'] or usr['code'])[0].lower()
		for label, letters in limiters:
			alphabetized[label] = [usr for usr in mainUsers if firstletter(usr) in letters]
		for label in sorted(alphabetized):
			submenu = QtGui.QMenu(self)
			submenu.setObjectName('UserListMenu/%s' % label)
			submenu.setTitle(label)
			self.addAction(submenu.menuAction())
			self._makeMenu(submenu, alphabetized[label], self._selectUser)
		self.addSeparator()

		entries['all'] = ['All', mainUsers + entries['external'][1]]
		for x in ('all', '', 'external', '', 'editorial', 'imaginary'): # 'inactive'
			if x:
				label, users = entries[x]
				users = sorted(users, key=lambda usr: usr['shortname'].lower())
				if users:
					submenu = QtGui.QMenu(self)
					submenu.setObjectName('UserListMenu/%s' % x)
					submenu.setTitle(label)
					self.addAction(submenu.menuAction())
					self._makeMenu(submenu, users, self._selectUser)
			else:
				self.addSeparator()

		if CONFIG._old_debug_settings['show_menu_labels']:
			qth.makeAction(self, 'm-9725')

	def _makeMenu(self, menu, users, selectUser):
		for usr in users:
			if usr is None:
				menu.addSeparator()
				continue
			ac = qth.makeAction(
				menu, usr['name'],
				# Did we have a problem with partial or lamnbda on Mac? Cant remember
				partial(self.userSelected, usr),
				#lambda *x: partia(self.userSelected, usr),
				qicons.shotgun.HumanUser,
				checkable=True
			)
			if selectUser:
				if ('login' in usr
					and 'login' in selectUser
					and usr['login'].lower()==selectUser['login'].lower()):
					ac.setChecked(True)
					self.user = usr
					self.userSelectedSignal.emit(usr)
				if ('shortname' in usr
					and 'shortname' in selectUser
					and usr['shortname'].lower()==selectUser['shortname'].lower()):
					ac.setChecked(True)
					self.user = usr
					self.userSelectedSignal.emit(usr)

			## @340948 cheap hack for errors with shortname not matching login name
			#if selectUser and not self.user:
			#	for usr in users:
			#		if usr and usr['login']:
			#			if selectUser.lower()=='birtles' and usr['id']==216:
			#				# Why so much truble with Birtles?
			#				self.user = usr
			#			elif usr['login'] and usr['login'].lower()==selectUser:
			#				self.user = usr

	def showEvent(self, e):
		if not self._users:
			self.populate()
		self.omnibar.setFocus()
		super(UserListMenu, self).showEvent(e)

	def _buildOmniBar(self, users):
		# Similar code in qshot.gui.widgets.loginWidget, qshot.gui.widgets.projectmenu
		def filterCallable(needle, haystack):
			return (haystack or '').startswith(needle)
		def userSelected(user):
			self.omnibar.clear(blockSignals=True)
			self.hide()
			self.userSelected(user)

		self._omniBarLoader = _DataLoader(users=users)
		bar = omnibar.Omnibar(self,
							  self._omniBarLoader,
							  autoClose = False,
							  filterCallable = filterCallable)
		bar.setPlaceholderText('Search...')
		bar._view.setMinimumWidth(250)
		bar._view.setMaximumHeight(600)

		bar.somethingSelected.connect(userSelected)
		return bar

	def userSelected(self, user, *x):
		self.userSelectedSignal.emit(user)
		self.signal_command.emit('userSelected', user)

class _DataLoader(loader.LoaderThread):
	"""Thread to populate the initial User list"""

	def __init__(self, root='', users=None, mask=None, func=None, parent=None):
		super(_DataLoader, self).__init__(func, parent)
		self._root = root
		self._mask = mask
		self._users = users

	def setModel(self, model):
		self._model = model

	def __len__(self):
		"""Returns how much of the long name to trim"""
		return len(self._root)

	def run(self):
		import qshot.qt.omnibar.constants as constants

		for ent in self._users:
			subject = (ent['name'] or ent['shortname'])
			item = QtGui.QStandardItem(subject)
			item.setData(subject.lower(), constants.FILTER_ROLE)
			item.setData(ent, constants.DATA_ROLE)
			item.setData(ent['name'], constants.LONG_NAME_ROLE)
			self._model.appendRow(item)

def unknownUserWarning(parent):
	if qshot.LoggedInUser.name == 'Unknown User':
		QtGui.QMessageBox.warning(
	        parent, 'Unknown user',
	        "Could not find a user in Qshot named '%s'. You will not be able to"
	        " save any data in Qshot. Please contact Pipe/IT."
	        % qshot.USERNAME
	    )
		try:
			import socket
			raise Exception(
				'Unknown user: %s on %s' % (qshot.USERNAME, socket.gethostname())
			)
		except:
			qshot.report_exception()



def _demo(exec_=True):
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

	widget = SelectUserButton(None)
	widget.setup(hohey=True)
	widget.resize(60,30)
	widget.setText('User')

	def yeah(x):
		print(x)

	widget.userSelectedSignal.connect(yeah)
	if exec_:
		widget.show()
		qapp.exec_()
	return widget

if __name__=='__main__':
	_demo()