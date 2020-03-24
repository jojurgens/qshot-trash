from qshot import Path, __version__
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt, QtWebKit


class MayaMessage(QtGui.QDialog):
	def __init__(self, parent, publisher):
		super(MayaMessage, self).__init__(parent)
		self._publisher = publisher

		self.setWindowTitle('Publish Shots %s' % __version__)
		self.setWindowIcon(qicons.qshot_logo.QIcon)

		self.verticalLayout = QtGui.QVBoxLayout(self)

		try:
			self.webView = QtWebKit.QWebView(self)
		except:
			self.webView = QtGui.QTextBrowser(self)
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
		self.resize(500, 450)

	def getText(self):
		#tpl = Path(__file__).parent / 'ui/big_message.html'
		#messages = report(self._publisher)
		#text = tpl.read() % ('<pre>' + '\n'.join(messages)  +'</pre>')
		text = self._publisher.report(html=True)
		return text

	def accept(self):
		if self._publisher:
			self._publisher.update_db()
		self.close()

class Report(object):
	def __init__(self, publisher):
		self._htm = {}
		self.text = []
		self.pub = publisher

		if self.pub.missing['sequence']:
			self._new_sequence()
		if self.pub.missing['scene']:
			self._new_scene()
		if self.pub.missing['shots']:
			self._new_shot()
		if self.pub.orphan_db_shots:
			self._removed_shots()
		if self.pub.messages:
			self._updated_shots()

	def html(self):
		html_text = []
		for k in ('new_sequence', 'new_scene', 'new_shot',
				  'removed_shot', 'updated_shots'):
			if self._htm.get(k):
				html_text.append('<h3>%s</h3>' % k)
				if isinstance(self._htm[k], (list, tuple)):
					html_text.append('\n<br>'.join(self._htm[k]))
				else:
					html_text.append('\n'+self._htm[k])

		self.html_text = (
			'<body style="color:white; background-color: rgb(55,55,55); '
			'font-family: Helvetica, sans-serif; font-size:12px">'
			'{}</body>').format('\n'.join(html_text))
		return self.html_text

	def _new_sequence(self):
		self.text.append('Create sequence %s' % self.pub.missing['sequence'])
		self._htm['new_sequence'] = ['Create sequence <b>%s</b>' % self.pub.missing['sequence']]

	def _new_scene(self):
		self.text.append('Create scene %s' % self.pub.missing['scene'])
		self._htm['new_scene'] = ['Create scene <b>%s</b>' % self.pub.missing['scene']]

	def _new_shot(self):
		if len(self.pub.missing['shots'])==1:
			self.text.append('Create 1 new shot: %s' % self.pub.missing['shots'][0])
			self._htm['new_shot'] = ['Create 1 new shot <b>%s</b>' % self.pub.missing['shots'][0]]
		else:
			data = {
				'shotcount': len(self.pub.missing['shots']),
				's': 's' if len(self.pub.missing['shots']) > 1 else '',
				'shotnames': ', '.join(self.pub.missing['shots'])}
			self.text.append('Create {shotcount} new shot{s}:\n    {shotnames}\n'.format(**data))
			self._htm['new_shot'] = ['Create <font color=yellow>{shotcount}</font> new shot{s}:<br>{shotnames}\n'
								  .format(**data)]

	def _removed_shots(self):
		plural = len(self.pub.missing) > 1
		msg = (
			'{a_shot__some_shots} could no longer be found in this Maya scene:'
			'\n%s'
			'\nIf {it_has__they_have} been deleted, please remove {it_them} in Qshot.'
			'\nIf {it_has__they_have} been moved to another Maya scene, please'
			 '\npublish shots from that scene as well'
			 ).format(it_has__they_have = ['it has', 'they have'][plural],
					  a_shot__some_shots = ['A shot', 'Some shots'][plural],
					  it_them = ['it', 'them'][plural])

		shotnames = [s.code for s in self.pub.orphan_db_shots]
		self.text.append(msg % ', '.join(sorted(shotnames)))
		shotnames = ' '.join(['<font color=yellow>%s</font>, ' % s for s in shotnames])
		self._htm['removed_shot'] = msg.replace('\n', '<br>') % (shotnames+'<br>')

	def _updated_shots(self):
		data = {
			'count_changes': self.pub.CH_CH_CH_CHANGES,
			's1': 's' if self.pub.CH_CH_CH_CHANGES > 1 else '',
			'count_shots': self.pub.count_changed_shots,
			's2': 's' if self.pub.count_changed_shots > 1 else '',
			'f': '<font color=yellow>',
			'/f': '</font>'
		}
		self.text.append('Make {count_changes} update{s1} on {count_shots} shot{s2}:\n'.format(**data))
		self._htm['updated_shots'] = [('Make {f}{count_changes}{/f} update{s1}'
								' on {f}{count_shots}{/f} shot{s2}:\n').format(**data)]
		for shotname, entries in self.pub.messages.items():
			self.text.append(shotname)
			self._htm['updated_shots'].append('<br><b>%s</b>' % shotname)
			for entry in entries:
				self.text.append('    '+entry)
				self._htm['updated_shots'].append(entry)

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
