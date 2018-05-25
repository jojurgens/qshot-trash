import os, sys, imp
# ------------------------------------------------------------------------------
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot.qt import QtCore, QtGui
from qshot.qt.widgets.accordion import AccordionWidget

from qshot.lib.dicts import odict
from qshot.lib.qpath import Path
import qshot.qt.qthelpers as qth
import qshot.projectpaths.projectpaths_template as projectpaths_template
#import projectpaths_template_solan
import qshot.projectpaths.projectpaths as projectpaths
sys.path.append(os.path.dirname(__file__))
import projectpaths_demo_ui as ui

try:
	utf = QtCore.QString.fromUtf8
except AttributeError:
	utf = lambda s: s

DARK = True


HIDE = ['element', 'storyboard', 'publish', 'editproject_sequence']
HIDE_GROUPS = ['take','asset','editorial','publish']
class ProjectPathsDemo(QtGui.QDialog, ui.Ui_Dialog):
	default_width = QtCore.QSize(1000, 800)
	def __init__(self):
		super(ProjectPathsDemo, self).__init__()
		self._boxes = {}
		self._accordionItems = {}
		self._rows = {}

		self.setTemplate()

		self._groups = odict()
		grouped = odict()
		for t in self._template.types:
			self._groups[t] = self._template.get_type(t)

		self.font = QtGui.QFont()
		self.font.setWeight(75)
		self.font.setBold(True)

		self.setupUi(self)

		self.applyButton.clicked[bool].connect(self.applyArguments)
		self.resetButton.clicked[bool].connect(self.reset)

		#settings = self.settingsRead()
		self.setWindowSize()

	def setTemplate(self):
		reload(projectpaths_template)
		self._template = projectpaths_template.Template()

	@classmethod
	def launch(cls):
		Dialog = QtGui.QDialog()
		ui = cls()
		ui.setupUi(Dialog)
		Dialog.show()

	def setupUi(self, Dialog):
		super(ProjectPathsDemo, self).setupUi(Dialog)

		self.scrollArea = AccordionWidget(Dialog)
		self.verticalLayout.addWidget(self.scrollArea)

		collapseState = self.getCollapseStateSettings()

		for group, items in self._groups.items():
			if group in HIDE_GROUPS:
				continue
			box = self.addGroup(Dialog, group, items)
			acc = self.scrollArea.addItem(group, group.capitalize(), box,
			                              collapsed=collapseState.get(group))
			self._accordionItems[group] = acc
			self._boxes[group] = box

		self.setDefaultArgs()

	def addGroup(self, Dialog, name, items):
		groupBox = QtGui.QGroupBox(Dialog)
		groupBox.setFlat(True)

		verticalLayout = QtGui.QVBoxLayout(groupBox)

		for key, entry in items.items():
			if key in HIDE:
				continue
			print key
			self._rows.setdefault(key, [])
			row = PathRow(groupBox, verticalLayout, label=key)
			row.setValue(entry.template_str, unicode(entry))
			self._rows[key].append(row)

		return groupBox

	def applyArguments(self, *x):
		self.setTemplate()
		args = {}
		for k in ('projectname', 'seqname', 'shotname', 'layer', 'rpass',
		          'quality', 'version', 'frame', 'ext'):
			widget = getattr(self, 'field_'+k)
			args[k] = qth.getValue(widget)
		args['unc'] = qth.getValue(self.checkBox_unc)
		self.projectpaths = projectpaths.ProjectPaths(**args)

		for k, rows in self._rows.items():
			for row in rows:
				row.setPathColor()
				try:
					text = self.projectpaths.GET(k)
					# fuckhack
					text = text.replace('VERSION', 'v%03d' % args['version'])\
					           .replace('%04d', '.{frame}')\
					           .replace('jpg', '{ext}')
					text = text.format(**args)
					row.setPathText(text)

					if not Path(text).exists():
						row.setPathColor('missing')

					if any([x in text for x in ('SEQ', 'SHOT', 'STEP', 'VERSION')]):
						row.setPathColor('bug')
				except Exception as err:
					row.setPathText('%s: %s' % (err.__class__.__name__, err))
					row.setPathColor('error')

##				except Exception as err:
##					text = '%s - %s' % (err.__class__.__name__, err)
##					row.setPathColor('error')

	def setDefaultArgs(self):
		self.field_projectname.setCurrentIndex(0)
		self.field_seqname.setText('q001.0')
		self.field_shotname.setText('q001.0_s006.0')
		#self.field_step.setText('block')

	def reset(self):
		self.setTemplate()
		for k, rows in self._rows.items():
			for row in rows:
				row.setPathText(self._template.paths[k])
				row.setPathColor()

	def closeEvent(self, event):
		self.settingsWrite()
		super(ProjectPathsDemo, self).closeEvent(event)

	def getCollapseState(self):
		return dict([(key, acc.isCollapsed()) for key, acc in self._accordionItems.items()])

	def getCollapseStateSettings(self):
		settings = QtCore.QSettings('ProjectPathsDemo', '1.3.6')
		settings.beginGroup("MainWindow")
		collapse = settings.value('collapseState', {})
		collapse = dict([(str(k), v) for k, v in collapse.items()])
		return collapse

	def settingsWrite(self):
		settings = QtCore.QSettings('ProjectPathsDemo', '1.3.6')
		settings.beginGroup('MainWindow')
		settings.setValue('windowSize', self.size())
		settings.setValue('windowPos', self.pos())
		settings.setValue('collapseState', self.getCollapseState())
		settings.setValue('collapsed', self.pos())

		settings.endGroup()

	def setWindowSize(self):
		settings = QtCore.QSettings('ProjectPathsDemo', '1.3.6')
		settings.beginGroup("MainWindow")
		size = settings.value("windowSize", self.default_width)
		pos = settings.value("windowPos", QtCore.QPoint(200, 200))

		self.resize(size)
		self.move(pos)




class GroupBox(QtGui.QGroupBox):
	pass

class PathRow(QtGui.QHBoxLayout):
	colors = {
	    'default':  DARK and 'white' or 'black',
	    'override': DARK and 'yellow' or 'blue',
	    'bug':      DARK and 'yellow' or 'blue',
	    'missing':  DARK and 'magenta' or 'darkMagenta',
	    'error':    DARK and '#FF9797' or 'red'}

	def __init__(self, groupBox, groupVerticalLayout, label):
		super(PathRow, self).__init__()
		self.font = QtGui.QFont()
		self.font.setWeight(50)
		self.font.setBold(False)

		groupVerticalLayout.addLayout(self)

		self.label = QtGui.QLabel(groupBox)
		self.label.setText(label)
		self.label.setMinimumSize(QtCore.QSize(125, 0))
		self.label.setFont(self.font)

		self.addWidget(self.label)
		self.lineEdit_1 = QtGui.QLineEdit(groupBox)
		self.lineEdit_1.setFont(self.font)
		self.lineEdit_1.setReadOnly(True)

		self.addWidget(self.lineEdit_1)
		self.lineEdit_2 = QtGui.QLineEdit(groupBox)
		self.lineEdit_2.setFont(self.font)
		self.lineEdit_2.setReadOnly(True)

		self.addWidget(self.lineEdit_2)

	def setValue(self, template, path):
		self.setTemplateText(template)
		self.setPathText(path)

	def setTemplateText(self, text):
		self.lineEdit_1.setText(text)

	def setPathText(self, text):
		self.lineEdit_2.setText(text)

	def setPathColor(self, what=''):
		if what in ('', 'default'):
			color = self.colors['default']
		else:
			color = self.colors[what]
		qth.setTextColor(self.lineEdit_2, color)


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	#ProjectPathsDemo.launch()
	ui = ProjectPathsDemo()
	from qshot.qt.darkscheme import applyScheme
	applyScheme(ui)
	ui.show()
##	Dialog = QtGui.QDialog()
##	ui = ProjectPathsDemo()
##	ui.setupUi(Dialog)
##	Dialog.show()
	sys.exit(app.exec_())

