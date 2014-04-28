#!/usr/bin/python
# -*- coding: utf-8-*-

import os
import qshot.qt.QtWebKit as QtWebKit
from qshot.gui.pages.details import *
from qshot.lib.qpath import Path
from qshot.qt.widgets.lineEdit import makeDroppable
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.details as JALLABALLA
import qshot.config as CONFIG
TIP = CONFIG._set_tooltip

_LOGNAME = 'qshot.entities.project.page.project_details'

# ------------------------------------------------------------------------------

isinstance(JALLABALLA.Details, QtGui.QWidget)
class Details(JALLABALLA.Details):
	#page_type = 'Shot' # a/s
	__debug = qshot.loggers.register_logger(_LOGNAME).debug

	def __init__(self, parent, projectname, sidebar=True, page_type=''):
		self.__debug('')
		self.page_type = page_type # a/s
		self.projectname = projectname
		self.temp_html_file = ''
		self.current_quicktime = ''
		self.__CURRENT_ENTITY = None

##		if sidebar:
##			import qshot.entities.asset.page.ui.asset_details_ui as asset_details_ui
##		else:
##			import qshot.entities.asset.page.ui.asset_details_tab_ui as asset_details_ui

		if self.page_type == 'Shot':
			import qshot.gui.ui.shot_page_ui as ui # a/s
		elif self.page_type == 'Sequence':
			import qshot.entities.sequence.page.ui.sequence_details_ui as ui # a/s

		super(Details, self).__init__(parent, ui, sidebar)
		TIP(self, self.page_type+'Details 78459')

	def setupGui(self, ui):
		self.gui = super(Details, self).setupGui(ui)

		# move to daddy
		self.gui.webView.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True)
		self.gui.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOff)
		self.gui.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)
		self.gui.webView.setMinimumSize(QtCore.QSize(615, 400))

		if not self.sidebar:
			self.task_box = taskfilters.TaskFilters(self, self.page_type, None, self.projectname,
		                                        useBoringCombo=True)
			layout = self.gui.tasksContainer.layout()
			if not layout:
				layout = QtGui.QHBoxLayout(self.gui.tasksContainer)
			layout.addWidget(self.task_box)

##		icon = QtGui.QIcon()
##		icon.addPixmap(QtGui.QPixmap(r"S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qshot\qshot_2_0\qshot\gui\ui\assets.png"),
##		               QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		self.gui.pushButton.setIcon(icon)
		"""
		"Andre siden av juvet",
		"Flåklypa sentrum",
		"Flåklypa Tidende",
		"Frossent elveleie",
		"Huset til Reodor",
		"Juv",
		"Kleppvolds leirplass",
		"Langs juvet",
		"Leirplass",
		"Lia",
		"Reodors leirplass",
		"Reodors verksted",
		"Setra",
		"Skogen",
		"Slidre",
		"Slidre sentrum",
		"Toppen",
		"Tømmerhoggerkoie",
		"Vann",
		"""

		return self.gui


	def set_values(self, rows):
		if not rows:
			self.clear()
			return
		if not self.sidebar:
			rows = [rows[0]]
			if rows[0]['id']==self.__CURRENT_ENTITY:
				return
			self.__CURRENT_ENTITY = rows[0]['id']

		self.hide()
		super(Details, self).set_values(rows)

		import qshot.entities.asset.page.scratch as scratch
		reload(scratch)
		scratch.set_values(self, rows)
		self.show()
##		if not self.sidebar:
##			rows = [rows[0]]
##		super(Details, self).set_values(rows)
##
##		if not self.sidebar:
##			if rows[0]['thumbnail'] and rows[0]['thumbnail']['movie']:
##				movie_path = rows[0]['thumbnail']['movie']['path'].replace('\\','/')
####				if not self.tempfile:
####					self.tempfile = Path(tempfile.gettempdir(),
####					                     '/qshot_%s_%s.htm' % (self.projectname, self.page_type))
##				self.gui.webView.setHtml("""
##				    <body bgcolor="#494949" padding:0;border:0" padding=0 border=0>
##				    <embed src="file:///%s"
##				           width="600" height="386"
##				           scale=tofit
##				           controller=true
##				           loop=true
##				           autoplay=true></embed>
##				    </body></html>""")
##				#self.gui.webView.setUrl(QtCore.QUrl(html.url))


##		for k in ('root', 'ref'):
##			lineEdit     = getattr(self.gui, 'f_path_'+k)
##			openButton   = getattr(self.gui, 'b_open_'+k)
##			selectButton = getattr(self.gui, 'b_select_'+k)
##			if lineEdit is None:
##				raise ValueError('f_path_'+k)
##			makeDroppable(lineEdit)
##
##			openButton.clicked[bool].connect(
##			    lambda x, w=lineEdit, kk=k: self.cmd_startfile(w, parent=(kk=='movie')))
##			selectButton.clicked[bool].connect(
##			    lambda x, w=lineEdit: self.cmd_select_folder(w))

##		self.gui.b_select_root.hide()
##		self.gui.b_select_online.hide()
##		self.gui.b_select_movie.hide()


	"""
	def cmd_startfile(self, lineEdit, parent=False):
		path = lineEdit.text()
		if parent:
			path = os.path.dirname(path)
		if os.path.exists(path):
			if path.startswith('//'):
				path = path.replace('/','\\')
			os.startfile(path)
		else:
			QtGui.QMessageBox.critical(self.gui.details_tabWidget, u'Error',
		                           ('Could not find file/folder.'),
			                       QtGui.QMessageBox.Ok)


	def cmd_select_folder(self, lineEdit, native=True):
##			curdir = os.path.abspath('.')
##			if startdir:
##				if startdir == 'gui':
##					startdir = self.lineEdit.text()
##				if os.path.exists(startdir):
##					os.chdir(str(startdir))
		if native:
			directory = QtGui.QFileDialog.getExistingDirectory()
		else:
			fd = QtGui.QFileDialog(None, 'Select Folder', "")
			#if defaulting to windows My Computer:
			# '::{20D04FE0-3AEA-1069-A2D8-08002B30309D}'
			fd.setFileMode(QtGui.QFileDialog.DirectoryOnly)
			#fd.setOption(QtGui.QFileDialog.DontUseNativeDialog, False)
			if fd.exec_() == 1:
				directory = str(fd.selectedFiles().first())
		#os.chdir(curdir)
		#if callable(func_se
		#self.set_project_root(path=directory)
		lineEdit.setText(directory)#, blockSignals=False, defaultValue=False)
		#return directory
	    """

##	def set_title(self, rows):
##		if hasattr(self.gui,'title_label'):
##			if self.multi_selected:
##				self.gui.title_label.setText(
##				    '%i %ss selected' % (len(rows), self.page_type))
##			else:
##				if self.page_type=='Project':
##					name, year = rows[0]['name'], rows[0]['year']
##					if year and str(year) not in name:
##						name = '%s (%s)' % (name, year)
##				else:
##					name = rows[0]['code']
##				self.gui.title_label.setText(name)

def demo():
	import qshot.entities.project.page.ui.asset_details_ui as ui
	from qshot.qt.window import MainWindow

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.resize(270, 1000)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)

			gui = ui.Ui_Form()
			gui.setupUi(widget)


			def on_save(x):
				import pprint
				text.setHtml('<pre>%s</pre>'%pprint.pformat(x))

			#gui.button_save.clicked.disconnect(gui.save)
			gui.button_save.clicked[bool].connect(on_save)


	Demo.launch(dark=True)


if __name__=='__main__':
	demo()
##	app = QtGui.QApplication([])
##
##	import qshot.entities.project.page.ui.project_page2_ui as ui
##	hidden_widget = QtGui.QWidget(None)
##	project_gui = ui.Ui_Form()
##	project_gui.setupUi(hidden_widget)
##	#project_gui.tabWidget.hide()
##
##	gui = Details(hidden_widget, project_gui)
##
##	lay = QtGui.QVBoxLayout()
##	project_gui.view_parent.setLayout(lay)
##	text = QtGui.QTextBrowser()
##	lay.addWidget(text)
##
##
##
##	hidden_widget.show()
##	app.exec_()