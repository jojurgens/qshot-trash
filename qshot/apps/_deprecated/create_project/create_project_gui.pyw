#!/usr/bin/python
# -*- coding: utf-8-*-
import sys, os, time
import webbrowser
print sys.executable


# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp,time
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
# ------------------------------------------------------------------------------

#import sip
#sip.setapi('QVariant', 2)

def _log(txt):
	if 'qscripts_current' not in __file__.lower():
		print txt

def _get_architecture(errors='ignore'):
	try:
		data = sys.version.split(' ')
		for i, hnghh in enumerate(sys.version.split(' ')):
			if data[i] == 'bit':
				return int(data[i-1])
	except Exception as err:
		if errors!='ignore':
			raise err
	return 32


tm = time.time()
try:
	# Try import from current sys.path (presumably local site-packages) first
	from qshot.qt import QtCore, QtGui, Qt
	_log('Importing local PyQt failed')
except:
	# Hm, probably not installed. Fall back to global version
	sys.path.append(r'S:\pipeline\external\python\site-packages')
	from qshot.qt import QtCore, QtGui, Qt
_log('import PyQt: %s' % (round(time.time()-tm, 3)))
_log(str(QtCore).split("'")[3])


import qshot.qt.window as qtwindow
from qshot.lib.qpath import Path
from qshot.lib.dicts import odict
import qshot.qt.qthelpers  as qth
import qshot.apps.create_project.ui.qproject_ui as ui
from qshot.apps.create_project._dependencies.pathField import PathWidget
import qshot.apps.create_project.config as settings
import qshot.apps.create_project.create_project as qproject

_log('import local modules: %s' % (round(time.time()-tm, 3)))

class qProject_Gui(qtwindow.MainWindow):
	_app_id = ('qScripts', 'qProject')
	def __init__(self, parent=None, app=None, **kwargs):
		#if 'maya' in sys.executable.lower():
		#QtGui.QMainWindow.__init__(self, parent) # tricky maya business
		#else:
		#Ui_MainWindow.__init__(self)
		#prinxt locals()
		#self.window = QtGui.QMainWindow()
		#self.window = self

		self.args = kwargs
		self.app = app
		self.dirty = False
		self._paths = {}
		self.window = self
		#self.window = self # decrepating

		super(qProject_Gui, self).__init__(parent, app=app)

		# ui
		#self.window.selectProjectFolder = self.selectProjectFolder
		#self.setupUi(self)
		self.gui.projectdir_browseButton_placeHolder.hide()
		self.gui.projectdir_line_placeHolder.hide()
		#self.show()

		self.makePretty()
		self._values = None

		#self.gui.projectdir_line.connect
		#self.currentValues = self.getValues()[0]


		#verticalLayout = QtGui.QVBoxLayout(self.gui.group_productionRoot)
		#horizontalLayout = QtGui.QHBoxLayout(self.gui.group_productionRoot)
		self._create_projectdir_box()

		self._qProject = qproject.qProject(**kwargs)

		for k, v in kwargs.items():
			if hasattr(self, k+'_line'):
				qth.setValue(getattr(self, k+'_line'), v, True)
		if any([k in kwargs for k in ('project_name', 'product', 'agency')]):
			self.set_project_root(**kwargs)
			self.updatePreview()

		#import qbrain in the background
		#qproject._import_qbrain_background

		# slots
		#self.gui.actionShowHelp.connect.triggered(self.show_help)
		#iconPath = 'ui
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(os.path.dirname(__file__)+'/ui/help.png'), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.gui.helpButton.setIcon(icon)
		self.gui.actionShowHelp.setIcon(icon)
		self.window.showHelp = self.showHelp


		self.setValues(kwargs)

	def setupUi(self, parent):
		self.widget = QtGui.QWidget(self)
		self.gui = ui.Ui_MainWindow()
		self.gui.setupUi(self)
		self.gui.options_add_to_db_cb.hide()

##		self.window.apply = self.apply
##		#self.window.mainShitChanged = self.mainShitChanged
##		self.window.updateDirty = self.updateDirty
##		self.window.updatePreview = self.updatePreview
##		self.window.showHelp = self.showHelp
##		self.window.showAbout = self.showAbout
##		self.window.fillProjectList = self.fillProjectList

		super(qProject_Gui, self).setupUi(parent)

	def showHelp(self):
		import webbrowser
		html = Path(__file__).parent / 'docs/index.html'
		#html = 'file:///S:/pipeline/qscripts/qscripts_current/doc/pages/qProject.html'
		#prinxt html
		#webbrowser.open_new_tab(html.url)
		Path(html).startfile()

	def _create_projectdir_box(self):

		projectDirBox_layoutWidget = self.gui.group_productionRoot.children()[0]
		#= QtGui.QVBoxLayout(self.gui.group_productionRoot)
		self.gui.projectdir_line = PathWidget(name = 'projectdir',
		                                      showLabel = False,
		                                      parentLayout = projectDirBox_layoutWidget,
		                                      parentRoot = self.gui.group_productionRoot,
		                                      func_onEditingFinished = self.onPathFieldChanged,
		                                      func_onReset = self.onPathFieldChanged,
		                                      darkScheme = True)
		self.gui.projectdir_line.PROJECTDIR_CUSTOM_VALUE = False
		#self.gui.projectdir_line = pathShit.lineEdit
##		QtCore.QObject.connect(self.gui.projectdir_line.lineEdit,
##		                       QtCore.SI GNAL('textChanged(QS tring)'),
##		                       self.mainShitChanged)

	def onPathFieldChanged(self, name, value, widget, CUSTOM_VALUE=False):
		projectdir = unicode(self.gui.projectdir_line.lineEdit.text()) # ha ha ha
		assert projectdir == unicode(value)
		self.gui.projectdir_line.PROJECTDIR_CUSTOM_VALUE = CUSTOM_VALUE

##		if self.gui.projectdir_line.defaultValue != projectdir:
##			self.getPaths_HACK(projectdir=projectdir, update=True)
##		else:
##			self.getPaths_HACK(update=True)

		self.dirty = True

		self.updatePreview()

	def updateDirty(self):
		self.dirty = True
		self.updatePreview()


	def set_project_root(self, projectdir='', project_name='', product='', project_type='',
	                     agency='', client='', technique='', **kwargs):#>>+
		current_root = self.gui.projectdir_line.text()
		self.project_root = \
		    self._qProject.get_projectdir(
		        project_name = project_name,
		        product = product,
		        project_type = project_type,
		        projectdir = projectdir,
		        agency = agency,
		        client = client,
		        technique = technique)
		self.gui.projectdir_line.setText(self.project_root)

		return self.project_root


	def makePretty(self):
		self.resize(816, 599)
		self.gui.progressText.hide()
		self.gui.progressBar.hide()
		self._skipUpdatePreview = True
		self.gui.project_type_combo.clear()
		for i, typ in enumerate(settings.PROJECT_TYPES):
			self.gui.project_type_combo.addItem(typ)

		self.gui.technique_combo.clear()
		for i, text in enumerate(settings.TECHNIQUES):
			self.gui.technique_combo.addItem(text)

		del(self._skipUpdatePreview)

	def _progressBar_advance(self, progress, message):
		self.gui.progressBar.setValue(progress)
		self.gui.progressText.setText(message)
		try:
			self.app.processEvents()
		except:
			pass
		print message

	def apply(self):
		'''Ask user a few questions, then call methods on ProjectManager to create
		folders, add project to Shotgun, add to SVN.'''
		#ff = self._qProject.projectRoot(self.getValues()[0])
		self.gui.projectCreate_butt.setEnabled(False)

		values = self.getValues()[0]
		settings = self.getSettings()

		# We've used string replacement up til now for the paths (to speed things
		# up), so update paths now
		self.setPaths(**values)

		if not values['project_name'] or not values['product']:# or not valueself.gui.projectdir_linename']:
			QtGui.QMessageBox.critical(self.window, 'Error',
			                           "Make sure you fill the Project name and Client fields.")
			self.gui.projectCreate_butt.setEnabled(True)
			return

		# dude, why is suddenly shit firing
		self.gui.projectdir_line.lineEdit.blockSignals(True)

		# final warning
		reply = QtGui.QMessageBox.warning(self.window, 'Warning',
		            ('Are you sure everything has been filled correctly?\n'
		             'Is the project name spelled right?\n'
		             'Did you select the right project type and technique?\n\n'
		             'Once the Project has been created, some things are very difficult\n'
		             'to change, so please make sure everything\'s okay.'),
		            QtGui.QMessageBox.Ok, QtGui.QMessageBox.Cancel)

		if reply == QtGui.QMessageBox.Cancel:
			self.gui.projectCreate_butt.setEnabled(True)
			return

		# go baby go
		self.gui.progressText.show()
		self.gui.progressBar.show()

		if settings['create_folders']:
			self._progressBar_advance(10, 'Creating folders')
			self._qProject.create_project_on_disk(opendir=True,
			            PROJECTDIR_SERIOUSLY=self.gui.projectdir_line.text(), **values)

		if settings['add_to_db']:
			#self._progressBar_advance(30, 'Adding Project to Shotgun')
			values.update(settings)
			if values['product'] == 'create_project_tests':
				values['status'] =  'Python Testing'
			elif 'status' in self.args:
				# Add Python Testing status (used when unit testing/debugging)
				values['status'] = self.args['status']
			values['projectdir'] = self._paths['projectdir']

			# do it!
			new_project_id = self._qProject.create_project_db(
			    progress_bar = self._progressBar_advance,
			    progress_current = 10, **values)
			print 'Created Shotgun project',new_project_id

			import webbrowser
			webbrowser.open_new_tab(('https://electricputty.shotgunstudio.com/detail/'
			                         'Project/%s' % new_project_id))
			# todo: update projects menu

		if settings['add_to_svn'] and self.gui.options_add_to_svn_cb.isEnabled():
			print '60 Creating repository'
			self._progressBar_advance(60, 'Creating repository')
			values.update(settings)
			values['projectdir'] = self._paths['projectdir'] # stupid repeat

			self._qProject.svn_create_repository(**values)

			print '80 Adding default folders to repository'
			self.gui.progressText.setText('Adding default folders to repository')
			self.gui.progressBar.setValue(80)

			self._qProject.svn_add_default_files()

		for i in range(81,101):
			self.gui.progressBar.setValue(i)
			import time
			time.sleep(0.005)

		self.gui.projectCreate_butt.setEnabled(True)
		self.gui.progressText.hide()
		self.gui.progressBar.hide()

		self.gui.projectdir_line.lineEdit.blockSignals(False)

		message = '\n'.join(self._qProject.message())
		#if any([e for e in self._qProject.errors.values()]):
		QtGui.QMessageBox.information(self.window, 'Result', message,
		                    QtGui.QMessageBox.Ok, QtGui.QMessageBox.Cancel)

		if settings['create_folders'] and '3d' in values['technique']:
			message = ("Please add shortcuts to the 'asset' and 'footage' folders in '_projectRoot'")
			QtGui.QMessageBox.information(self.window, 'Finishing up', message,
		                    QtGui.QMessageBox.Ok, QtGui.QMessageBox.Cancel)



	def getValues(self):
		clean = self._qProject.clean_string
		values = {
			'project_type':    str(self.gui.project_type_combo.currentText()),
			'product':         clean(self.gui.product_line.text()),
			'agency':          clean(self.gui.agency_line.text()),
			'technique':       str(self.gui.technique_combo.currentText()),
			'project_name':    clean(self.gui.project_name_line.text()),
		    'description':     unicode(self.gui.plainTextEdit.toPlainText()),
		    'resolution':      unicode(self.gui.resolution_combo.currentText()),
			'year':            int(self.gui.year_spinBox.value()),
		    #'projectdir':      unicode(self.gui.projectdir_line.text())
			#'project_number':  int(self.project_number_spinBox.value())
		}


		# Get project dir. Only pass if the default has been overridden
		projectdir = self.gui.projectdir_line.text()
		if self.gui.projectdir_line.PROJECTDIR_CUSTOM_VALUE:
			values['projectdir'] = projectdir

			#folders = self.getPaths_HACK(**values)

		if values==self._values and not self.dirty:
			return values, False
		else:
			self._values = values
			return values, True

	def setValues(self, values):
		widgets = {
			'project_type':    self.gui.project_type_combo,
			'product':         self.gui.product_line,
			'agency':          self.gui.agency_line,
			'technique':       self.gui.technique_combo,
			'project_name':    self.gui.project_name_line,
		    'description':     self.gui.plainTextEdit,
		    'resolution':      self.gui.resolution_combo,
			'year':            self.gui.year_spinBox,
		    #'projectdir':     self.gui.projectdir_line
			#'project_number':  int(self.project_number_spinBox.value())
		}
		for k,v in values.items():
			if v and k in widgets:
				qth.setValue(widgets[k], v, True)
		if values.get('projectdir'):
			self.gui.projectdir_line.setText(values['projectdir'])

##	def get_project_type(self):
##		return str(self.gui.project_type_combo.currentText())


	def getSettings(self):
		return {
			#'archive':         self.options_archived_project_cb.checkState(),
			'create_folders':  self.gui.options_create_folders_cb.checkState(),
			'add_to_db':       False, #self.gui.options_add_to_db_cb.checkState(),
			'add_to_svn':      self.gui.options_add_to_svn_cb.checkState()
		}

	def getPaths_HACK(self, project_name='', projectdir='', product='', project_type='',  agency='',
	              client='', technique='', update=False, **swallow):

		# Only update if...
		# * Caller specified update=True (decrepate)
		# * paths not set yet (initial load)
		# * path field has changed (self.dirty)
		# The rest of the time we use string replacement, because Jinja is
		# too slow to work in realtime
		if update or not self._paths or self.dirty:
			self._paths_orig = self._qProject.get_paths(
				project_name = 'PROJECT_NAME',
				product = 'PRODUCT',
				projectdir = projectdir,
				project_type = project_type,
				agency = agency,
				client = client,
				technique = technique)
				#paths
			self.dirty = False
		self._paths = odict()

		# hackalooba
		project_name = self._qProject.clean_string(project_name)
		product = self._qProject.clean_string(product)

		for k, v in self._paths_orig.items():
			if v:
				self._paths[k] = v.replace('PROJECT_NAME', project_name)\
					.replace('PRODUCT', product)

		#self._paths = paths
		# hack shit
		if 'feature' in project_type.lower():
			for k, v in self._paths.items():
				self._paths[k] = v.replace('/%s/'%product, '/')
		return self._paths

	def setPaths(self, project_name='', projectdir='', product='', project_type='',  agency='',
	              client='', technique='', **swallow):
		# hackalooba
		#project_name = self._qProject.clean_string(project_name)
		#product = self._qProject.clean_string(product)

		self._paths_orig = self._qProject.get_paths(
				project_name = project_name,
				product = product,
				projectdir = projectdir,
				project_type = project_type,
				agency = agency,
				client = client,
				technique = technique)
		#self._qProject.pro

	def mainShitChanged(self):
		pass
##		projectdir = unicode(self.gui.projectdir_line.lineEdit.text())
##		self.setPaths(projectdir=projectdir)
##		self.updatePreview()

	def verify(self, warn=True):
		project_type = str(self.gui.project_type_combo.currentText())
		for k in ('project_name', 'product'):#, 'projectdir'
			widget = self.gui.__dict__[k+'_line']

			# okay, do replace shit right here
			value = unicode(widget.text())
			value = self._qProject.clean_string(value)
			if value != widget.text():
				widget.setText(value)# Maintain cursor position here!

			if k == 'product' and project_type=='Feature Film':
				continue
			if str(value) == '':
				qth.setWidgetBackground(widget, warn=True)
			else:
				qth.setWidgetBackground(widget)


	def updatePreview(self, decrepated=None, decrepated2='decrepated'):
		tm = time.time()
		if self.__dict__.get('_skipUpdatePreview'): # still building initial gui
			return

		self.verify() # color highlight empty fields

		values, valuesChanged = self.getValues()

		currentPaths = self._paths.copy()
		paths = self.getPaths_HACK(**values)
		pathsChanged = currentPaths != paths
##			pathsChanged = True
##		else:
##			pathsChanged = any([currentPaths[k] != paths[k] for k in paths.keys()])


		root = self.set_project_root(**values) # why?

		if not valuesChanged and not pathsChanged:
			# Only updated fields that don't affect the paths (year etc)
			print 'nothing important changed'
			return

		self.gui.listWidget.clear()


		# fill preview listWidget
		if not paths:
			# Looks like something went wrong w template parsing.
			QtGui.QListWidgetItem(self.gui.listWidget)
			self.gui.listWidget.item(0).setText('Error')
		else:
			# add folder items to list
			for i, pth in enumerate(paths.values()):
				QtGui.QListWidgetItem(self.gui.listWidget)
				self.gui.listWidget.item(i).setText(str(pth))

		# this gets called over and over again. stupid
		if self._qProject.svn_required(values):
			self.gui.options_add_to_svn_cb.setEnabled(True)
			self.gui.options_add_to_svn_cb.setChecked(True)
		else:
			self.gui.options_add_to_svn_cb.setEnabled(False)
			self.gui.options_add_to_svn_cb.setChecked(True)



		# Yeah, okay, maybe the drive letter has chan ged because of differnt
		# project type or something
		#if root[0] != self.values['projectdir']
		self.currentValues = values

		#prinxt self.__class__.__name__+'.updatePreview: %s seconds' % round(time.time()-tm, 4)


	def fillProjectList(self):
		projects = self._qProject.shotgun_getProjects()
		for pr in projects:
			self.gui.shotgunProject_combo.addItem(pr['code'])


	def showAbout(self):
		from gui.projectManager.ui.projectManager_about_ui import Ui_Dialog
		Dialog = QtGui.QDialog(self.window)
		ui = Ui_Dialog()
		ui.setupUi(Dialog)
		Dialog.show()


##	def showHelp(self):
##		#self.statusbar.set
##		from qbrain.gui.browser.browser import Browser
##		browser = Browser(#parent = self.window,
##				          width = 999,
##				          height = 777,
##				          title = 'Project Manager Help',
##				          showToolbar = False,
##				          showMenubar = False,
##				          url = 'http://www.qvisten.no:81/qdoc/?q=tools/projectManager'
##				          )
##		browser.show()

	#def shotgunBrowser(self, url):
	#	from qbrain.gui.browser.browser import Browser
	#	browser = Browser(url=url, width=999, height=777, title='Shotgun', showToolbar=True, showMenubar=False)
	#	browser.show()

##	title='Created Project',
##		                okButtonText=' Thank you so much. What a wonderful script this is. ',
##		                message=('The default project folder structure has been created.\n'+
##		                         'Please do the following:\n\n'+
##		                         '1. Add shortcuts to the asset and footage folders in the _projectRoot folder.\n'+
##		                         '2. Lock the workspace.mel file in the project root folder (Right click > Properties).\n'+
##		                         '3. Check that the Subversion shit flew like a monkey.\n'+
##			                     '   If not, tell Jo to fix as quickloy as possible.'))

	def dialog(self, title, message, okButtonText='OK'):
		'''Shows a dialog box.'''
		dialog = QtGui.QDialog(self.window)

		verticalLayout = QtGui.QVBoxLayout()
		verticalLayout.addWidget(QtGui.QLabel(message))

		spacerItem = QtGui.QSpacerItem(10, 10, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		verticalLayout.addItem(spacerItem)

		horizontalLayout = QtGui.QHBoxLayout()
		spacerItem = QtGui.QSpacerItem(62, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		horizontalLayout.addItem(spacerItem)
		pushButton = QtGui.QPushButton(okButtonText)
		horizontalLayout.addWidget(pushButton)
		spacerItem1 = QtGui.QSpacerItem(62, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		horizontalLayout.addItem(spacerItem1)
		verticalLayout.addLayout(horizontalLayout)

		self.window.connect(pushButton, QtCore.SIGNAL("clicked()"), dialog.close)
		dialog.setLayout(verticalLayout)
		dialog.show()
		return dialog

##def splash():
##	# make proper imports
##	app = QtGui.QApplication(sys.argv)
##	pixmap = QtGui.QPixmap(r"S:\scripts\jjScripts_beta\qbrain\gui\resources\fileicons\sg_icon_image_map.png")
##	splash = QtGui.QSplashScreen(pixmap)#, QtCore.WindowStaysOnTopHint)
##	splash.setMask(pixmap.mask()) # this is usefull if the splashscreen is  not a regular ractangle...
##	splash.show()
##	#splash.showMessage(_(u'Starting...'), Qt.AlignRight | Qt.AlignBottom, Qt.yellow)
##	# make sure Qt really display the splash screen
##	app.processEvents()
##
##	# start tha main app window
##	tm = ProjectManager_GUI()
##
##	# now kill the splashscreen
##	splash.finish(tm.window)
##
##	sys.exit(app.exec_())

def maya_main():
	import maya.OpenMayaUI as mui
	import sip
	global app
	global form
	global qApp

	#global MAYA_WINDOW

	#app = qApp

	def getMayaWindow():
		if not mui:
			return None
		ptr = mui.MQtUtil.mainWindow()
		return sip.wrapinstance(long(ptr), QtCore.QObject)

	maya_window = getMayaWindow()
	try:
		gui = qProject_Gui(parent=maya_window, app=app)
	except:
		print 'app is not defined'
		try:
			gui = qProject_Gui(parent=maya_window, app=qApp)
		except:
			print 'qApp is not defined'
			gui = qProject_Gui(parent=maya_window)
	return gui



def main():
	app = QtGui.QApplication(sys.argv)
	qProject_Gui(
        project_name = 'test_project_%s' % random.randint(10000, 99999),
        product = 'create_project_tests',
        client = 'fuckface',
        app = app
    )
	sys.exit(app.exec_())

if __name__=='__main__':
	from random import randint
	from qshot.qt.launch import launch
	"""

		widgets = {
			'project_type':    self.gui.project_type_combo,
			'product':         self.gui.product_line.text(),
			'agency':          self.gui.agency_line.text(),
			'technique':       self.gui.technique_combo.currentText(),
			'project_name':    self.gui.project_name_line.text(),
		    'description':     self.gui.plainTextEdit.toPlainText(),
		    'resolution':      self.gui.resolution_combo.currentText(),
			'year':            self.gui.year_spinBox.value(),
		    'projectdir':     self.gui.projectdir_line.text()
			#'project_number':  int(self.project_number_spinBox.value())
		}
	"""
	launch(qProject_Gui,
	       dark = True,
	       project_type = '',
	       product = '',
##	       agency = '#agency',
##	       technique = '#technique',
##	       description = '#description',
##	       project_name = '#test_project_%s' % randint(10000, 99999),
##	       client = '#fuckface',
##	       projectdir = 'x:/knullebolla'
	       )
##    )
##	import random
##	#main()
##	qProject_Gui.launch(
##	    #dark = False,
##        project_name = 'test_project_%s' % random.randint(10000, 99999),
##        product = 'create_project_tests'
##    )
