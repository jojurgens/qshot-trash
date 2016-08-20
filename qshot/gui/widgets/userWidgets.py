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

		self._users = user_find.CachedQueries()
		self._users = dict((usr['shortname'], usr)
		                   for usr in self._users.active if usr['email'])
		completer = UserCompleter(sorted(self._users.keys()), self)
		super(Editor, self).setCompleter(completer)

	def getValue(self):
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
				print 'Invalid:', usr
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
