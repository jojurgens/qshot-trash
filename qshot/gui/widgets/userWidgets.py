import warnings
import qshot
from qshot.qt import Qt, QtGui, QtCore
from qshot.gui.tagEditor import Editor
import qshot.entities.user.find as user_find


class UserCompleter(QtGui.QCompleter):
	def __init__(self, usernames, parent):
		super(UserCompleter, self).__init__(usernames, parent)
		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.popup().setMinimumWidth(150)

class UserTagWidget(Editor):
	def __init__(self, parent):
		super(UserTagWidget, self).__init__(parent)
		self._users = False

	def enterEvent(self, event):
		if not self._users:
			user_cache = user_find.CachedQueries()

			if any(['email_private' not in usr for usr in user_cache.active]):
				user_cache.clear()
				user_cache.get_users(extra_columns=['email_private'])

			self._users = {}
			for usr in user_cache.active:
				if not usr['email']:
					usr['email'] = usr['email_private']
				if usr['email']:
					self._users[usr['shortname']] = usr

			completer = UserCompleter(sorted(self._users.keys()), self)

			super(Editor, self).setCompleter(completer)
		super(Editor, self).enterEvent(event)

	def getValue(self, error_level='warn'):
		usernames = self.tags()
		users = []
		for usr in self.tags():
			if usr in self._users:
				usr = self._users[usr]
				users.append(usr)
				print {'id': usr['id'], 'shortname': usr['shortname'], 'email': usr['email']}
			elif '@' in usr:
				print usr
				users.append({'email': usr})
				#if usr not in self.completer()._users:
			else:
				if error_level=='warn':
					warnings.warn('Invalid email address: %s' % usr)
				else:
					raise qshot.ArgumentError('Invalid email address: %s' % usr)
		return users

if __name__=='__main__':
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	tagWidget = UserTagWidget(mainWidget)
	butt = QtGui.QPushButton('Get Values')
	butt.clicked.connect(tagWidget.getValue)
	layout.addWidget(tagWidget)
	layout.addWidget(butt)
	mainWidget.show()
	app.exec_()
