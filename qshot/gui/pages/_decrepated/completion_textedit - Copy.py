"""
http://rowinggolfer.blogspot.no/2010/08/qtextedit-with-autocompletion-using.html
"""
from qshot.qt import QtGui, QtCore

STARTTEXT = ('This TextEdit provides autocompletions for words that have ' +
'more than MINIMUM_LENGTH characters.\nYou can trigger autocompletion using %s\n\n'''% (
QtGui.QKeySequence("Ctrl+E").toString(QtGui.QKeySequence.NativeText)))

STARTTEXT = ''
MINIMUM_LENGTH = 2

WORDS = '''
Dept: Anim
Dept: Art
Dept: Cam
Dept: Director
Dept: Editorial
Dept: Puppet
Type: Anim test
Type: Other test
Type: Build
Type: Redesign
Type: Redraw
Type: Edit
Type: Meeting

no backpack
no hat
backpack on
backpack off
hat on
hat off
jacket on
jacket off
bouncingboots
skates
cheeseharness
neutral head
smiling head
backpack_reodor
Builder
Cabin int
Cabin_gorge
Camera
campUtilities_reodor
Cheese wheel
cheeseHarness_solan
coffe_wagon
coffeseller/shop lady
cow
Emanuel
Desperados
Farm ext
Farm hillside
Farm int
Flaaklypa extention
Forest Kleppvold Camp1
Forest Kleppvold Camp2
Forest modules
Forest Reodor Camp1
Forest Ruin
Frimand Plosen
Plosen
Frozen Lake
Frozen Riverbed
generic crowd #09
generic crowd #1
generic crowd #2
generic crowd #3
generic crowd #4
generic crowd #5
generic crowd #6
generic crowd #7
generic crowd #8
generic crowd #9
Inv bouncingBoots
Inv Bridge
Inv Cheesegrater
inv CheeseMaker
Inv Hanglider
Inv PlatformLift
Inv Racewagon
Inv Radio Transmitters
Inv sailSledge
Inv Television
Inv Toolbox
Goat
bouncingBoots
Bridge
Cheesegrater
CheeseMaker
Hanglider
PlatformLift
Racewagon
Radio Transmitters
sailSledge
Television
Toolbox
knife skates
Ludvig
Lumberjack
Melvind
Snerken
Motocycle Bob
Mountaintop
Old Man
Oliana
Olram Slaapen
Olvar Kleppvold
Slaapen
Kleppvold
Postmann
Press Robot_new
Reodor
Sculpture Kleppvold
Slidre Town
Solan
Flaaklypa Tidene
Flaaklypa Town
Reodor House
Sonar
The Map
Tractor
Vusvol
Wheelbarrow
wine opener
'''.split('\n')
WORDS = [w for w in WORDS if w]


class EditWidget(object):
	pass


class PlainTextEdit(QtGui.QPlainTextEdit):
	valueChanged = QtCore.pyqtSignal(object, unicode)
	looseFocus = QtCore.pyqtSignal(object, unicode)

	def __init__(self, parent):
		super(PlainTextEdit, self).__init__(parent)
		self._defaultValue = ''
		self.textChanged.connect(self._onTextChanged)

##	def leaveEvent(self, event):
##		super(self.__class__, self).leaveEvent(event)
##		print 'leaveEvent', self.objectName()
##		self.valueChanged.emit(self, self.toPlainText())

	def focusOutEvent(self, event):
		super(self.__class__, self).focusOutEvent(event)
		print 'focusOutEvent', self.objectName()
		self.looseFocus.emit(self, self.toPlainText())

	def _onTextChanged(self, *x):
		self.valueChanged.emit(self, self.toPlainText())

	def setPlainText(self, text):
		self._defaultValue = text
		self.blockSignals(True)
		super(PlainTextEdit, self).setPlainText(text)
		self.blockSignals(False)


class LineEdit(QtGui.QLineEdit, EditWidget):
	valueChanged = QtCore.pyqtSignal(object, unicode)
	looseFocus = QtCore.pyqtSignal(object, unicode)

	def focusOutEvent(self, event):
		super(self.__class__, self).focusOutEvent(event)
		self.looseFocus.emit(self, self.text())



class DictionaryCompleter(QtGui.QCompleter):
	def __init__(self, parent=None):
##        words = []
##        try:
##            f = open(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_2\qshot\top10000en.txt","r")
##            for word in f:
##                words.append(word.strip())
##            f.close()
##        except IOError:
##            print "dictionary not in anticipated location"
		QtGui.QCompleter.__init__(self, WORDS, parent)

class CompletionTextEdit(QtGui.QTextEdit):
	valueChanged = QtCore.pyqtSignal(object, unicode)
	looseFocus = QtCore.pyqtSignal(object, unicode)
	focusPrevious = QtCore.pyqtSignal()
	focusNext = QtCore.pyqtSignal()

	def __init__(self, parent=None):
		super(CompletionTextEdit, self).__init__(parent)
		self.setCompleter(DictionaryCompleter())
		#self.moveCursor(QtGui.QTextCursor.End)
		self._defaultValue = ''
		self.textChanged.connect(self._onTextChanged)

	def focusOutEvent(self, event):
		super(self.__class__, self).focusOutEvent(event)
		print 'focusOutEvent', self.objectName()
		self.looseFocus.emit(self, self.toPlainText())

	def _onTextChanged(self, *x):
		self.valueChanged.emit(self, self.toPlainText())

	def setPlainText(self, text, blockSignals=True):
		self._defaultValue = text
		self.blockSignals(blockSignals)
		super(CompletionTextEdit, self).setPlainText(text)
		self.blockSignals(False)

	def setCompleter(self, completer):
		completer = DictionaryCompleter()
##        if self.completer:
##            self.disconnect(self.completer, 0, self, 0)
##        if not completer:
##            return

		completer.setWidget(self)
		completer.setCompletionMode(QtGui.QCompleter.PopupCompletion)
		completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
		self.completer = completer
		self.connect(self.completer,
				     QtCore.SIGNAL("activated(const QString&)"), self.insertCompletion)

		##	def insertCompletion(self, completion):
		##		print 'insertCompletion', completion
		##		tc = self.textCursor()
		##		extra = (len(completion) -
		##		         len(self.completer.completionPrefix()))
		##		tc.movePosition(QtGui.QTextCursor.Left)
		##		for i in (1,2,3,4,5,6,7):
		##			tc.movePosition(QtGui.QTextCursor.StartOfWord)
		##			tc.deleteChar()
		##
		##		tc.insertText(completion)#.right(extra)
		##		self.setTextCursor(tc)
		"""
			def insertCompletion(self, completion):
				tc = self.textCursor()
				extra = (completion.length() -
					self.completer.completionPrefix().length())
				tc.movePosition(QtGui.QTextCursor.Left)
				tc.movePosition(QtGui.QTextCursor.EndOfWord)
				tc.insertText(completion.right(extra))
				self.setTextCursor(tc)
		"""
	def insertCompletion(self, completion):
		#print 'insertCompletion', completion
		tc = self.textCursor()
		extra = (len(completion) - len(self.completer.completionPrefix()))
		tc.movePosition(QtGui.QTextCursor.Left)
		tc.movePosition(QtGui.QTextCursor.EndOfWord)
##		for i in (1,2,3,4,5,6,7):
##			tc.movePosition(QtGui.QTextCursor.StartOfWord)
##			tc.deleteChar()
		tc.insertText(completion[len(self.completer.completionPrefix()):])#.right(extra)
		self.setTextCursor(tc)

	def textUnderCursor(self):
		tc = self.textCursor()
		tc.select(QtGui.QTextCursor.WordUnderCursor)
		return tc.selectedText()

	def focusInEvent(self, event):
		if self.completer:
			self.completer.setWidget(self);
		QtGui.QTextEdit.focusInEvent(self, event)

	def keyPressEvent(self, event):
		#if self.completer:
		completionKeyPressed = False
		print ('keyPressEvent',
		       ' tab:', event.key() == QtCore.Qt.Key_Tab,
		       ' popup:', self.completer.popup().isVisible())

		if self.completer is not None and self.completer.popup().isVisible():
			if event.key() in (
		        QtCore.Qt.Key_Enter,
		        QtCore.Qt.Key_Return,
		        QtCore.Qt.Key_Escape,
		        QtCore.Qt.Key_Tab,
		        QtCore.Qt.Key_Backtab):
				event.ignore()
				return
				#completionKeyPressed = True
				#self.insertCompletion(completion)

		if event.key() == QtCore.Qt.Key_Tab:
			self.focusNext.emit()
##			if self.objectName()=='f_sm_notes':
##				self
##			self.nextInFocusChain().setFocus()
##			print 'TAB >', self.nextInFocusChain().objectName()
			return
		elif event.key() == QtCore.Qt.Key_Backtab:
			self.focusPrevious.emit()
##			self.previousInFocusChain().setFocus()
##			print 'TAB <', self.nextInFocusChain().objectName()
			return

		## has ctrl-E been pressed??
		isShortcut = (event.modifiers() == QtCore.Qt.ControlModifier and
	                  event.key() == QtCore.Qt.Key_E)
		if (not self.completer or not isShortcut) and not completionKeyPressed:
			QtGui.QTextEdit.keyPressEvent(self, event)

		## ctrl or shift key on it's own??
		ctrlOrShift = event.modifiers() in (QtCore.Qt.ControlModifier ,
	                                        QtCore.Qt.ShiftModifier)
		if ctrlOrShift and not event.text():
			# ctrl or shift key on it's own
			return

		eow = QtCore.QString("~!@#$%^&*()_+{}|:\"<>?,./;'[]\\-=") #end of word

		hasModifier = ((event.modifiers() != QtCore.Qt.NoModifier) and
	                   not ctrlOrShift)

		completionPrefix = self.textUnderCursor()

##        if (not isShortcut and (hasModifier or event.text().isEmpty() or
##                                completionPrefix.length() < MINIMUM_LENGTH or
##                                eow.contains(event.text().right(1)))):
		if not isShortcut \
	       and (hasModifier \
	            or not event.text() \
	            or len(completionPrefix) < MINIMUM_LENGTH \
	            or event.text()[-1] in eow):
			self.completer.popup().hide()
			return

		if (completionPrefix != self.completer.completionPrefix()):
			self.completer.setCompletionPrefix(completionPrefix)
			popup = self.completer.popup()
			popup.setCurrentIndex(
		        self.completer.completionModel().index(0,0))

		cr = self.cursorRect()
		cr.setWidth(self.completer.popup().sizeHintForColumn(0)
	                + self.completer.popup().verticalScrollBar().sizeHint().width())
		self.completer.complete(cr) ## popup it up!

if __name__ == "__main__":

	app = QtGui.QApplication([])
	completer = DictionaryCompleter()
	te = CompletionTextEdit()
	te.setCompleter(completer)
	te.show()
	app.exec_()