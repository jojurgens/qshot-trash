from __future__ import print_function
import warnings
import qshot
from qshot.qt import Qt, QtGui, QtCore
from qshot.gui.widgets.tagEditor import TagEditor4
import qshot.entities.user.find as user_find


##def SgTag_UserWidget(parent):
##	import qshot.lib.debug

class _Base(object):
	_users = None
	"""List if user data from database"""
	# abba@skk.com
	_unknownUsers = []
	"""
	List of unknown users that have been entered. Perhaps store this in
	settings for future autocomplete"""

	def getValue(self, error_level='warn'):
		if hasattr(self, 'get_value'):
			values = self.get_value()
		else:
			values = self.tags()

		users = []
		for usr in values:
			if usr in self._users:
				usr = self._users[usr]
				users.append(usr)
				print({'id': usr['id'], 'shortname': usr['shortname'], 'email': usr['email']})
			elif '@' in usr:
				usr = {'email': usr}
				users.append(usr)
				self._unknownUsers.append(usr)
				self
				# Fixme: Add to auto complete as well
				##if usr not in self.completer()._users:
				##	usr
			else:
				if error_level=='warn':
					warnings.warn('Invalid email address: %s' % usr)
				else:
					raise qshot.exc.ArgumentError('Invalid email address: %s' % usr)
		return users

	def _fetchUsers(self):
		user_cache = user_find.CachedQueries()

		if any(['email_private' not in usr for usr in user_cache.active]):
			user_cache.clear()
			user_cache.get_users(extra_columns=['email_private'])

		users = {}
		for usr in user_cache.active:
			if not usr['email']:
				usr['email'] = usr['email_private']
			if usr['email']:
				users[usr['shortname']] = usr
		return users


class UserCompleter(QtGui.QCompleter):
	def __init__(self, usernames, parent):
		super(UserCompleter, self).__init__(usernames, parent)
		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.popup().setMinimumWidth(150)

def SgTag_UserWidget(*args, **kwargs):
	"""
	A tag widget with completer for selecting users. Derrived from Shotgun's
	`TagsEditorWidget`. You need to comply with the **SHOTGUN PIPELINE TOOLKIT
	SOURCE CODE LICENSE**, which is why no original Shotgun code is distributed
	with Qshot. I leave it to you to figure out how to use this widget."""
	import qshot.qt.tank.tk_framework_qtwidgets.tags_completer as tktag

	class SgTag_UserWidget(tktag.SgTagsEditorWidget, _Base):
		def enterEvent(self, event):
			if not self._users:
				SgTag_UserWidget._users = self._fetchUsers()
				completer = UserCompleter(sorted(self._users.keys()), self)
				super(SgTag_UserWidget, self).setCompleter(completer)
			super(SgTag_UserWidget, self).enterEvent(event)

		def keyPressEvent(self, event):
			if event.key() in (QtCore.Qt.Key_Enter, QtCore.Qt.Key_Return,
			                   QtCore.Qt.Key_Tab):
				self._handleTabEnterReturn(event)
				event.ignore()
				return
			else:
				super(SgTag_UserWidget, self).keyPressEvent(event)

		def _handleTabEnterReturn(self, event):
			text = self.get_typed_text()
			popup = self.completer.popup()

			if event.key() in (QtCore.Qt.Key_Enter, QtCore.Qt.Key_Return):
				if popup.isVisible()\
			       and popup.currentIndex().isValid():
					print('Use popup.currentIndex')
					data = popup.currentIndex().data(0)
					self.clear_typed_text()
					self.add_tag(data)
				elif '@' in text and '.' in text:
					print('Use typed email')
					self.clear_typed_text()
					self.add_tag(text)
				elif text:
					print('Wrong text')
					QtGui.QMessageBox.information(self, 'Whaaaat',
				                                  "That don't look like no email, yo",
				                                  QtGui.QMessageBox.Ok)

			elif event.key()==QtCore.Qt.Key_Tab:
				# tab completion - use relevant popup entry if it's visible, or reject
				if popup.isVisible():
					if popup.currentIndex().isValid():
						print('Use popup.currentIndex')
						# Use curently highlighted item in popup
						data = popup.currentIndex().data(0)
					else:
						# Nothing highlighted; just use first item, if visible
						print('Use first visible popup item')
						data = popup.model().index(0,0).data()
					self.clear_typed_text()
					self.add_tag(data)
				elif '@' in text and '.' in text:
					print('Use typed email')
					self.clear_typed_text()
					self.add_tag(text)
				elif text:
					print('Wrong text')
					QtGui.QMessageBox.information(self, 'Whaaaat',
				                                  "That don't look like no email, yo",
				                                  QtGui.QMessageBox.Ok)
				self.setFocus()


	return SgTag_UserWidget(*args, **kwargs)


class UserTagWidget(TagEditor4, _Base):
	"""
	A tag widget with completer for selecting users. Not in use, but this
	has no license restrictions - inlike the SHotgun widget we do use
	"""
	def __init__(self, parent):
		super(UserTagWidget, self).__init__(parent)
		self._users = False

	def enterEvent(self, event):
		if not self._users:
			self._users = self._fetchUsers()
			completer = UserCompleter(sorted(self._users.keys()), self)
			import qshot.qt.projexui.xmultitagedit as xmultitagedit
			xmultitagedit.XMultiTagEdit.setCompleter(self, completer)
		TagEditor4.enterEvent(self, event) # super

	def getValue(self, error_level='warn'):
		usernames = self.tags()
		users = []
		for usr in self.tags():
			if usr in self._users:
				usr = self._users[usr]
				users.append(usr)
				print({'id': usr['id'], 'shortname': usr['shortname'], 'email': usr['email']})
			elif '@' in usr:
				print(usr)
				users.append({'email': usr})
				#if usr not in self.completer()._users:
			else:
				if error_level=='warn':
					warnings.warn('Invalid email address: %s' % usr)
				else:
					raise qshot.exc.ArgumentError('Invalid email address: %s' % usr)
		return users

	def setCompleter(self, completer=None):
		pass
		#import qshot.qt.projexui.xmultitagedit as xmultitagedit
		#if completer is None:
		#	completer = UserCompleter(self._users, self)
		#xmultitagedit.XMultiTagEdit.setCompleter(self, completer)
		##super(TagEditor4, self).setCompleter(completer)
		#return



if __name__=='__main__':
	import pprint
	import qshot.qt.qtwidgets2 as qtw2
	app = QtGui.QApplication([])
	def showValues(tagw, textEd):
		values = pprint.pformat(tagw.getValue())
		textEd.setPlainText(values)

	with qtw2.Widget() as mainWidget:
		with qtw2.HBoxLayout(mainWidget) as mainLayout:
			mainWidget.setLayout(mainLayout)

			with qtw2.VBoxLayout(parentLayout=mainLayout) as layout1:
				tagWidget1 = UserTagWidget(mainWidget)
				layout1.addWidget(tagWidget1)

				with qtw2.HBoxLayout(parentLayout=layout1) as layout1a:
					butt1 = QtGui.QPushButton('Get Values 1', styleSheet='background:grey')
					textEditor1 = QtGui.QTextEdit()
					butt1.clicked.connect(lambda: showValues(tagWidget1, textEditor1))
					layout1a.addWidgets(butt1, textEditor1)

			with qtw2.VBoxLayout(parentLayout=mainLayout) as layout2:
				tagWidget2 = SgTag_UserWidget(mainWidget)
				layout2.addWidget(tagWidget2)

				with qtw2.HBoxLayout(parentLayout=layout2) as layout2a:
					butt2 = QtGui.QPushButton('Get Values 1', styleSheet='background:grey')
					textEditor2 = QtGui.QTextEdit()
					butt2.clicked.connect(lambda: showValues(tagWidget2, textEditor2))
					layout2a.addWidgets(butt2, textEditor2)

	mainWidget.show()
	import qshot.qt.darkscheme as scheme
	scheme.applyScheme(mainWidget)
	app.exec_()
