from __future__ import print_function
import sys
import qshot
from qshot.qt import QtGui, Qt, QtCore
from qshot.qsix import reload
q = QtGui
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.programs.hiero as qhi
reload(qhi)

class BuildWindow(q.QMainWindow):
	settings = {}
	def __init__(self, parent):
		super(BuildWindow, self).__init__(parent)
		self.widgets = {}
		widget = q.QWidget(self)
		mainLayout = q.QVBoxLayout(widget)
		#widget.setLayout(lay)
		self.setCentralWidget(widget)

		mainLayout.addWidget(q.QLabel('Sequence:'))
		lay = q.QHBoxLayout()
		self.seqCombo = q.QComboBox(self)
		self.seqCombo.setMinimumWidth(200)
		self.seqCombo.view().setMinimumWidth(240)
		self.fillSequenceList()
		lay.addWidget(self.seqCombo)
		self.widgets['sequence'] = self.seqCombo

		refreshButt = q.QPushButton(self)
		refreshButt.setMaximumWidth(30)
		refreshButt.setIcon(qicons.actions.refresh.QIcon)
		refreshButt.clicked.connect(self.fillSequenceList)
		lay.addWidget(refreshButt)
		mainLayout.addLayout(lay)

		for code, (widgetType, label, value) in qhi.BUILD_REEL_SETTINGS.items():
			if widgetType == 'bool':
				cb = q.QCheckBox(label)
				cb.setChecked(value)
				cb.clicked.connect(lambda x, c=code: self.onCheckBoxClicked(c, x))
				self.widgets[code] = cb
				mainLayout.addWidget(cb)

		self.buildButton = q.QPushButton('Go Baby')
		self.buildButton.clicked.connect(self.buildWindow)
		mainLayout.addWidget(self.buildButton)

	def fillSequenceList(self):
		self.seqCombo.clear()
		self.sequences = getSequences()
		for name in sorted(self.sequences):
			self.seqCombo.addItem(name)

	def onCheckBoxClicked(self, code, value):
		print('Clicked', code, value)
		qhi.BUILD_REEL_SETTINGS[code][2] = value

	def buildWindow(self):
		print('\nBUILD:')
		settings = {}
		for code, widget in self.widgets.items():
			if code=='sequence':
				seq = qth.getValue(widget)
				settings['project']  = self.sequences[seq][0]
				settings['sequence'] = self.sequences[seq][1]
			else:
				settings[code] = qth.getValue(widget)
		for k,v in settings.items():
			print(k,v)
		self.parent().signal_command.emit('hiero:build_reel', settings)



if 'hiero' in sys.executable.lower():
	import hiero as hi
	def getSequences():
		seqs = {}
		projects = hi.core.projects()
		for pr in projects:
			for q in pr.sequences():
				name = '%s/%s' % (pr.name(), q.name())
				seqs[name] = [pr, q]
		return seqs
else:
	def getSequences():
		return {'_template_v001-hieroplayer/Sequence 3': ["Project('_template_v001-hieroplayer')",
		                                                  "Sequence('Sequence 3')"],
		        '_template_v001-hieroplayer/Sequence 2': ["Project('_template_v001-hieroplayer')",
		                                                  "Sequence('Sequence 2')"]}
