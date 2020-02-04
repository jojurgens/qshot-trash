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
		#tpl = Path(__file__).parent / 'ui/big_message.html'
		#messages = report(self._publisher)
		#text = tpl.read() % ('<pre>' + '\n'.join(messages)  +'</pre>')
		text = report(self._publisher, html=True)
		return text

	def accept(self):
		if self._publisher:
			self._publisher.update_db()
		self.close()


def report(publisher, html=False):
	htm = {}
	text = []
	if publisher.missing['sequence']:
		text.append('Create sequence %s' % publisher.missing['sequence'])
		htm['create_sequence'] = ['Create sequence <b>%s</b>' % publisher.missing['sequence']]

	if publisher.missing['scene']:
		text.append('Create scene %s' % publisher.missing['scene'])
		htm['create_scene'] = ['Create scene <b>%s</b>' % publisher.missing['scene']]

	if publisher.missing['shots']:
		if len(publisher.missing['shots'])==1:
			text.append('Create 1 new shot: %s' % publisher.missing['shots'][0])
			htm['create_shot'] = ['Create 1 new shot <b>%s</b>' % publisher.missing['shots'][0]]
		else:
			data = {
				'shotcount': len(publisher.missing['shots']),
				's': 's' if len(publisher.missing['shots']) > 1 else '',
				'shotnames': ', '.join(publisher.missing['shots'])}
			text.append('Create {shotcount} new shot{s}:\n    {shotnames}\n'.format(**data))
			htm['create_shot'] = ['Create <font color=yellow>{shotcount}</font> new shot{s}:<br>{shotnames}\n'
								  .format(**data)]


	if publisher.messages:
		changecount = sum([len(x) for x in publisher.changes.values()])
		data = {
			'count_changes': changecount,
			's1': 's' if changecount>1 else '',
			'count_shots': len(publisher.changes),
			's2': 's' if len(publisher.changes)>1 else '',
			'f': '<font color=yellow>',
			'/f': '</font>'
		}
		text.append('Make {count_changes} update{s1} on {count_shots} shot{s2}:\n'.format(**data))
		htm['update_shots'] = ['Make {f}{count_changes}{/f} update{s1} on {f}{count_shots}{/f} shot{s2}:\n'.format(**data)]
		for shotname, entries in publisher.messages.items():
			text.append(shotname)
			htm['update_shots'].append('<br><b>%s</b>' % shotname)
			for entry in entries:
				text.append('    '+entry)
				htm['update_shots'].append(entry)

	html_text = []
	for k in ('create_seq', 'create_scene', 'create_shot', 'update_shots'):
		if htm.get(k):
			html_text.append('<p>')
			html_text.append('\n<br>'.join(htm[k]))
			#html_text.extend(htm[k])
			html_text.append('</p>')

	for line in html_text:
		print(line)

	html_text = (
		'<body style="color:white; background-color: rgb(55,55,55); '
		'font-family: Helvetica, sans-serif; font-size:12px">'
		'{}</body>').format('\n'.join(html_text))
	if html:
		return html_text
	return text

def showError(title, message, exception=None):
	from qshot.qt import getWindowParent, QtGui
	QtGui.QMessageBox.critical(getWindowParent(), title, message,
	                           QtGui.QMessageBox.Ok)
	if exception:
		raise qshot.HandledError(repr(exception))

"""
import qshot
qshot.refresh()
from qshot.programs.maya.publish_shots import mayaPublish
mayaPublish()
"""

if __name__=='__main__':
	class _FakePublisher(object):
		def report(self):
			return ['foo', 'barf']
	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])
	DLG = MayaMessage(None, _FakePublisher())
	DLG.show()
	qapp.exec_()
