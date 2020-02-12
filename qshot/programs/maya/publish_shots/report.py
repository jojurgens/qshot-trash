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
		htm['New Sequenceuence'] = ['Create sequence <b>%s</b>' % publisher.missing['sequence']]

	if publisher.missing['scene']:
		text.append('Create scene %s' % publisher.missing['scene'])
		htm['New Scene'] = ['Create scene <b>%s</b>' % publisher.missing['scene']]

	if publisher.missing['shots']:
		if len(publisher.missing['shots'])==1:
			text.append('Create 1 new shot: %s' % publisher.missing['shots'][0])
			htm['New Shot'] = ['Create 1 new shot <b>%s</b>' % publisher.missing['shots'][0]]
		else:
			data = {
				'shotcount': len(publisher.missing['shots']),
				's': 's' if len(publisher.missing['shots']) > 1 else '',
				'shotnames': ', '.join(publisher.missing['shots'])}
			text.append('Create {shotcount} new shot{s}:\n    {shotnames}\n'.format(**data))
			htm['New Shot'] = ['Create <font color=yellow>{shotcount}</font> new shot{s}:<br>{shotnames}\n'
								  .format(**data)]

	if publisher.orphan_db_shots:
		plural = len(publisher.missing) > 1
		msg = (
			'{a_shot__some_shots} could no longer be found in this Maya scene:'
			'\n%s'
			'\nIf {it_has__they_have} been deleted, please remove {it_them} in Qshot.'
			'\nIf {it_has__they_have} been moved to another Maya scene, please'
			 '\npublish shots from that scene as well'
			 ).format(it_has__they_have = ['it has', 'they have'][plural],
					  a_shot__some_shots = ['A shot', 'Some shots'][plural],
					  it_them = ['it', 'them'][plural])

		shotnames = [s.code for s in publisher.orphan_db_shots]
		text.append(msg % ', '.join(sorted(shotnames)))
		shotnames = ' '.join(['<font color=yellow>%s</font>, ' % s for s in shotnames])
		htm['Removed Shots'] = msg.replace('\n', '<br>') % (shotnames+'<br>')

	if publisher.messages:
		data = {
			'count_changes': publisher.CH_CH_CH_CHANGES,
			's1': 's' if publisher.CH_CH_CH_CHANGES > 1 else '',
			'count_shots': publisher.count_changed_shots,
			's2': 's' if publisher.count_changed_shots > 1 else '',
			'f': '<font color=yellow>',
			'/f': '</font>'
		}
		text.append('Make {count_changes} update{s1} on {count_shots} shot{s2}:\n'.format(**data))
		htm['Updated Shots'] = [('Make {f}{count_changes}{/f} update{s1}'
								' on {f}{count_shots}{/f} shot{s2}:\n').format(**data)]
		for shotname, entries in publisher.messages.items():
			text.append(shotname)
			htm['Updated Shots'].append('<br><b>%s</b>' % shotname)
			for entry in entries:
				text.append('    '+entry)
				htm['Updated Shots'].append(entry)

	html_text = []
	for k in ('New Sequence', 'New Scene', 'New Shot',
			  'Removed Shots', 'Updated Shots'):
		if htm.get(k):
			html_text.append('<h3>%s</h3>' % k)
			if isinstance(htm[k], (list, tuple)):
				html_text.append('\n<br>'.join(htm[k]))
			else:
				html_text.append('\n'+htm[k])
			#html_text.extend(htm[k])
			#html_text.append('</p>')

	#for line in html_text:
	#	print(line)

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
