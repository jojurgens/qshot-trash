from qshot import Path
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt, QtWebKit


class MayaMessage(QtGui.QDialog):
	def __init__(self, parent, publisher):
		super(MayaMessage, self).__init__(parent)
		self._publisher = publisher

		self.setWindowTitle('Qshot Naggy Nanny')
		self.setWindowIcon(qicons.qshot_logo.QIcon)

		self.verticalLayout = QtGui.QVBoxLayout(self)

		self.webView = QtWebKit.QWebView(self)
		self.webView.setHtml(self.getText())
		self.verticalLayout.addWidget(self.webView)

		self.buttonLayout = QtGui.QHBoxLayout()
		self.verticalLayout.addLayout(self.buttonLayout)

		self.okButt = QtGui.QPushButton('Publish to Qshot')
		icon = QtGui.QIcon(QtGui.QPixmap(r"S:\pipeline\qscripts\qpublish\qpublish-dev\qpublish\ui\icon\qpublish16.png"))
		self.okButt.setIcon(icon)
		self.okButt.clicked.connect(self.accept)

		self.cancelButt = QtGui.QPushButton('Oops, I need to fix something')
		self.cancelButt.clicked.connect(self.close)
		self.cancelButt.setIcon(qicons.actions.kill.QIcon)

		self.buttonLayout.addWidget(self.okButt)
		self.buttonLayout.addWidget(self.cancelButt)

	def getText(self):
		tpl = Path(__file__).parent / 'ui/big_message.html'
		messages = report(self._publisher)
		text = tpl.read() % ('<pre>' + '\n'.join(messages)  +'</pre>')
		return text

	def accept(self):
		if self._publisher:
			self._publisher.update_db()
		self.close()


def report(publisher):
	text = []
	if publisher.missing['sequence']:
		text.append('Create sequence %s' % publisher.missing['sequence'].code)
	if publisher.missing['scene']:
		text.append('Create scene %s' % publisher.missing['scene'].code)
	if publisher.missing['shots']:
		if len(publisher.missing['shots'])==1:
			text.append('Create 1 new shot: %s' % publisher.missing['shots'][0])
		else:
			text.append('Create {shotcount} new shot{s}:\n    {shotnames}\n'
						.format(shotcount = len(publisher.missing['shots']),
								s = 's' if len(publisher.missing['shots']) > 1 else '',
								shotnames = ', '.join(publisher.missing['shots'])))
	if publisher.messages:
		changecount = sum([len(x) for x in publisher.changes.values()])
		text.append('Make {0} update{1} on {2} shot{3}:\n'
					.format(changecount, 's' if changecount>1 else '',
							len(publisher.changes), 's' if len(publisher.changes)>1 else ''))

		for shotname, entries in publisher.messages.items():
			text.append(shotname)
			for entry in entries:
				text.append('    '+entry)
	return text

def showError(title, message, exception=None):
	from qshot.qt import getWindowParent, QtGui
	QtGui.QMessageBox.critical(getWindowParent(), title, message,
	                           QtGui.QMessageBox.Ok)
	if exception:
		raise qshot.HandledError(repr(exception))


if __name__=='__main__':
	class _FakePublisher(object):
		def report(self):
			return ['foo', 'barf']
	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])
	DLG = MayaMessage(None, _FakePublisher())
	DLG.show()
	qapp.exec_()
