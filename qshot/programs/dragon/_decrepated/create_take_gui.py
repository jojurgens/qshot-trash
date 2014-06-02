from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.darkscheme import applyScheme
import create_take
from qshot.config import FEATURE, COMMERCIAL

class TakeWindow(QtGui.QMainWindow):
	def __init__(self, parent=None):
		super(TakeWindow, self).__init__(parent)
		self.DICT = self.__dict__
		widget = QtGui.QWidget(self)
		self.setCentralWidget(widget)
		layout = QtGui.QVBoxLayout(widget)
		widget.setLayout(layout)

		#def setpUi(self, event):
		shotLayout = QtGui.QHBoxLayout()
		layout.addLayout(shotLayout)
		label = QtGui.QLabel('Shot')
		label.setMinimumWidth(90)
		self.shot = QtGui.QLineEdit()
		self.shot.setText('q001.0_s001.0')
		shotLayout.addWidget(label)
		shotLayout.addWidget(self.shot)
		layout.addWidget(QtGui.QLabel(''))

		self.rows = {}
		for entry in [('anim',  'Anim',        '', 1),
		              ('anim2', 'Anim2',       '', 1), '-',
		              ('clean', 'CleanPlate',  '', 1), '-',
		              ('fg',    'Foreground',  '', 1),
		              ('fg2',   'Foreground2', '', 1),
		              ('bg',    'Background',  '', 1),
		              ('bg2',   'Background2', '', 1), '-',
		              ('chck',  'CheckerBoard','', 1), '-']:
			if entry=='-':
				layout.addWidget(QtGui.QLabel(''))
			else:
				code, name, comment, num_takes = entry
				self.rows[code] = TakeRow(self, code, name, comment, num_takes)
				layout.addWidget(self.rows[code])

		self.rows['anim'].checkBox.setChecked(True)
		self.rows['clean'].checkBox.setChecked(True)

		self.button = QtGui.QPushButton('Create Takes')
		layout.addWidget(self.button)

		self.button.clicked.connect(self.createTakes)

	def getValues(self):
		values = {
		    'projectname': 'solan2',
		    'seqname': 'q001.0_s001.0',
		    'shotname': self.shot.text(),
		    'layers': []
		}
		for layer, row in self.rows.items():
			if row.checkBox.isChecked():
				values['layers'].append(row.getValues())
		return values


	def createTakes(self, *x):
		values = self.getValues()
		import pprint
		print pprint.pformat(values)
		return

		#dragon_shotname = values['shotname'].replce(
		for layer in values['takes']:
			args = dict(rootdir = FEATURE+'solan2/footage/%s/takes' % values['seqname'],
			            project = values['projectname'],
			            shotname = values['shotname'],
			            layers = values['takes'],
			            #num_takes = values['take'],
			            audio = FEATURE+'.SyncArchive/solan2/editorial/sequences/q005.0/audio/q005.0_s004.0_v001.wav',
			            audio_offset = 0,
			            cut_out = 99,
			            head = 10,
			            tail = 10,
			            clipLength = 4124999)

			create_take.create(**args)


class TakeRow(QtGui.QWidget):
	def __init__(self, parent, code, name, comment, num_takes):
		super(TakeRow, self).__init__(parent)
		self.setContentsMargins(0,0,0,0)
		self.code = code
		self.name = name

		layout = QtGui.QHBoxLayout(self)
		layout.setMargin(0)
		self.setLayout(layout)

		self.checkBox = QtGui.QCheckBox(self)
		self.checkBox.setText(name)
		self.checkBox.setMinimumWidth(90)

		self.comment = QtGui.QLineEdit(self)
		self.comment.setText(comment)
		self.num_takes = QtGui.QLineEdit()
		self.num_takes.setText(str(num_takes))
		self.num_takes.setMaximumWidth(20)

		self.addTake = QtGui.QPushButton('+')
		self.addTake.setMaximumWidth(20)

		layout.addWidget(self.checkBox)
		layout.addWidget(self.comment)
		layout.addWidget(self.num_takes)
		layout.addWidget(self.addTake)

	def getValues(self):
		return {
		    'code': self.code,
		    'name': self.name,
		    'comment': self.comment.text(),
		    'num_takes': int(self.num_takes.text())
		    }



if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = TakeWindow()
	applyScheme(widget)
	widget.show()
	app.exec_()