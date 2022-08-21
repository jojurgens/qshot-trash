from __future__ import print_function
import os, sys, time
from copy import deepcopy
from random import randint
from qshot.qsix import unicode
from qshot.qsix import basestring
from qshot.qsix import reload
# ------------------------------------------------------------------------------
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
	
	import _qshot_bootstrap
	_qshot_bootstrap.LOGGING = True
	import qshot.loggers
# ------------------------------------------------------------------------------

import qshot
import qshot.qt.qthelpers as qth
from qshot.lib.qpath import Path
import qshot.lib.helpers as h
from . import cutlist_gui_displaydata as displaydata
from qshot import loggers2

from qshot.qt import QtCore as qc
from qshot.qt import QtGui as qg

from . import __init__ as _init
from . import treeview
from . import ui.qcut_ui as qcut_ui
from . import ui.qcut_newer_ui as qcut_ui
from . import cutlist as cutlist
from . import __init__ as _init
from . import config as CONFIG
from . import cutlist_gui_stuff
from . import application

UserError = cutlist.UserError


NAME = '%s %s' % (_init.__name__, qshot.__version__)
MAYA = 'maya' in sys.executable
PROJECT_CODE = os.getenv('PROJECT_CODE', os.getenv('PROJECTNAME'))
class ProjectShit(object):
	_log = loggers2.getLogger(__name__+'.ProjectShit')

	def __init__(self, project):
		#assert not isinstance(project, basestring)
		self.PROJECT = project

	def getSequences(self, project):
		self.PROJECT = project

		self.sequences = []
		xml_dir = Path(CONFIG.xml_dir % projectname)
		if not xml_dir.exists():
			return self.sequences
		for xml in xml_dir.files('*.xml'):
			self.sequences.append(str(xml.stem))
		self.sequences.insert(0, '')
		return self.sequences


class CutListController(object):
	_log = loggers2.getLogger(__name__+'.CutListController')

	def __init__(self, *args, **kwargs):
		self._log.debug('CutListController.__init__ %s, %s' % (str(args), str(kwargs)))
		self.projectShit = ProjectShit(CONFIG.default_projects[0])

##		isinstance(self.CUTLIST, cutlist.CutList)
##		isinstance(self.MODEL, treeview.TreeModel)
##		isinstance(self.VIEW, treeview.TreeView)
##		isinstance(self.COLUMNS, treeview.Columns)

	def _get_class(self, name):
		self._log.debug('')
		if name=='CutList':
			print('DECREPATED - _get_class()')
			return cutlist.CutList
		if name=='DisplayData':
			return displaydata.DisplayData


	def getCurrentSequence(self):
		xmlfile = self.xmlFile
		self._log.debug(xmlfile)


	def clear(self):
		self._log.debug('')
		self.CUTLIST = []
		self.VIEW.clear()


	def initialLoad(self, cutList, xmlFile):
		self._log.info("CutListController.initialLoad(%s, '%s')"\
		               % (str(cutList), xmlFile))
		self.CUTLIST = self.getCutList(xmlFile)
		data = self._getData_()
		self.enableGui()
		return data


	def getCutList(self, xmlFile, maya=False, pass_overrides=True, **kwargs):
		self._log.info("CutListController.getCutList('%s', maya=%s, pass_overrides=%s, **{%s})"\
		                % (xmlFile, maya, pass_overrides, str(kwargs)))
		self._cutListArgs = [(xmlFile, maya, pass_overrides), kwargs]
		options = self.getOptions()
		if kwargs:
			options.update(kwargs)
		if options:
			self._log.debug('  options: offset_global: {offset_global_value}/{offset_global_apply}'.format(**options))
			self._log.debug('  options: offset_value: {offset_value}'.format(**options))
			self._log.debug('  options: offset_minimum_value: {offset_minimum_value}'.format(**options))
			self._log.debug('  options: offset_start_on_hundred: {offset_start_on_hundred}/{offset_start_on_hundred_plus_one}'.format(**options))

		overrides = None
		if self.CUTLIST and pass_overrides:
			# second run
			overrides = self.CUTLIST.get_overrides()

		empty = False
		if not xmlFile:
			empty = True
		return cutlist.CutList(xmlFile, maya=maya, overrides=overrides,
				               project=self.PROJECT, empty=empty,
		                       **options)

	def reloadCutList(self):
		self.getCutList(*self._cutListArgs[0], **self._cutListArgs[1])

	def _getData_(self, data=None):
		self._log.debug("CutListController._getData_(%s)" % data is not None)

		data = data or self.CUTLIST.shots
		data = deepcopy(data)

		# Ensure that data contains all the CONFIG.columns (for backwards
		# compatibility, for example)
		for k in CONFIG.columns:
			for s in data:
				if k not in s:
					s[k] = None
		return data


	def loadXml(self, filename=None):
		self._log.info("CutListController.loadXml('%s')" % filename)

		self.setCursor(self.window, True)
		#if self.appOld:
		#	self.appOld.processEvents()

		#def _doLoad(filename):
		if not filename:
			curdir = os.path.abspath('.')
			os.chdir(self.getXmlStartDir())
			filename = qg.QFileDialog.getOpenFileName(self.window,
		                                              "Select FinalCut XML file", '*.xml')#,
			filename = unicode(filename)
			os.chdir(curdir)

			if not filename:
				return

		# extract cut data ready for use in gui
		self.CUTLIST = self.getCutList(filename, pass_overrides=False)
		self.xmlFile = filename

		# Reset view data
		self.updateView()
		self.gui.xmlPath_lineEdit.setText(filename)
		self.setWindowTitle(len(self.CUTLIST.shots), filename)
		#self.toolbar.setSequenceComboValue(self.getSeqName())
		self.getSeqName()

		#self._doLoad(filename)


	def _executeProtected(self, func, *args, **kwargs):
		'''Execute a method wrapped in try/except. A decorator would have been
		more Pythonic, but it's such a pain to step through the code when
		everything is decorated.
		'''
		self._log.info('')
		result = None
		err = None
		#result = func(*args, **kwargs)

		if os.environ['USERNAME'] in ('jo', 'joju'):
			# Unless this is a dev computer, try/except whole thing,  to ensure
			# window is reenabled when done, even if theres an error.
			result = func(*args, **kwargs)
		else:
			try:
				result = func(*args, **kwargs)
			except Exception as err:
				self.showError(err)

		self.enableGui()

		if err:
			# Raise error here to stop any further processing from happening
			raise err
		return result

	def __commands(self):
		pass

	def cmd_createShots(self):
		self._log.info('')
		print('cmd_createShots', self.xmlFile)
		self.CREATE_SHOTS = self.getCutList(xmlFile=self.xmlFile, maya=True)

	def cmd_createShots(self):
		print('cmd_createShots', self.xmlFile)
		self.CREATE_SHOTS = self.getCutList(xmlFile=self.xmlFile, maya=True)

	def cmd_importAudio(self):
		import qshot
		import pymel.all as p
		import qshot.programs.maya.commands as qmc
		import qshot.programs.maya.sequencer_setup as sequencer_setup
		import qshot.projects.elias.setup_maya_scene_01 as setup_maya_scene_01
		import database_config as dbc
		print('mysql_hostname: %s:%s - user: %s' % (dbc.mysql_hostname,
				                                    dbc.mysql_port, dbc.mysql_user))

		# fixme: This fails if scene hasnt been saved, for eample if rescreating
		# it and scene with same name already exists on disk
		seq = p.sceneName().name
		assert '%s/%s/%s' % (seq[0], seq[4], seq[7:11]) == 'q/./anim'
		seq = seq[:6]
		reload(setup_maya_scene_01)
		setup = setup_maya_scene_01.SetupScene(PROJECT_CODE, seq)
		setup.import_shot_audio(audio_version=1, delete_audio=True)
		setup.add_qshot_info()

	def cmd_finalShit(self):
		import qshot
		import pymel.all as p
		import qshot.programs.maya.commands as qmc
		import qshot.programs.maya.sequencer_setup as sequencer_setup
		import qshot.projects.elias.setup_maya_scene_01 as setup_maya_scene_01
		import database_config as dbc
		print('mysql_hostname: %s:%s - user: %s' % (dbc.mysql_hostname,
				                                    dbc.mysql_port, dbc.mysql_user))

		seq = p.sceneName().name
		assert '%s/%s/%s' % (seq[0], seq[4], seq[7:11]) == 'q/./anim'
		seq = seq[:6]
		reload(setup_maya_scene_01)
		setup = setup_maya_scene_01.SetupScene(PROJECT_CODE,seq)

		setup.add_qshot_info()
		setup.save_activity()

		import qshot.programs.maya.publish_shots as pub
		published = pub.mayaPublish()

		configDir = p.sceneName().parent.parent / '.config'
		for f in configDir.files():
			f.remove()
		configDir.rmdir()


	def cmd_rename_shots(self, seqname):
		self._log.info('cmd_rename_shots')
		#seqname = 'q00.0' # olsenbanden
		self.CUTLIST.rename_shots(seqname)
		#print 'Renamed shots in %s' % h.sec2str(time.time()-tm)
		self.VIEW.updateView
		self.updateView(groupBy=None, sortBy='cut_order') # signal

	def __stuff(x):
		pass

	def updateData(self, what, value):
		self._log.debug("%s='%s'" % (what, value))
		tm = time.time()
		options = self.getOptions()

		if not self.CUTLIST:
			print('No cutlist loaded')
			return

		if what in ('offset_apply', 'offset_value',
				    'offset_minimum_apply', 'offset_minimum_value',
				    'offset_start_on_hundred', 'offset_start_on_hundred_plus_one'):
			self.CUTLIST.set_startframe_local(**options)

		elif what in ('offset_global_apply', 'offset_global_value'):
			self.CUTLIST.set_startframe_local(**options)
			#self.CUTLIST.set_startframe_global(options['offset_global_apply'],
			#			                       options['offset_global_value'])

		elif what in ('seqname_from_filename', 'seqname_from_edit'):
			# todo: update imseq, shotname
			self.getSeqName()
		elif what in ('imageplanes_create','imseq_use_editdir','imseq_use_shotdir'):
			raise qshot.ArgumentError(what)
		self.updateView()


	def getXmlStartDir(self):
		'''Returns path to start browsing for xml files. todo todo'''
		xmldir = CONFIG.xml_dir
		self._log.info(xmldir)
		return xmldir


	def reload(self): # debug only
		self._log.debug('')
		refresh()
		try:
			import pymel.all as p
			p.mel.eval('file -f -new') # DEV OPTION!
		except:
			pass
		self.CUTLIST = self.getCutList(self.xmlFile)

		# Reset view data
		self.updateView()
		self.gui.xmlPath_lineEdit.setText(self.xmlFile)
		self.setWindowTitle(len(self.CUTLIST.shots), self.xmlFile)
		self.getSeqName()


	def __filterDuplicateNames(self, x=None):
		self._log.debug('')
		filtered = {}
		for row in self._data:
			value = row['name']['text']
			filtered.setdefault(value, [])
			filtered[value].append(row)
		dupes = []
		for rows in filtered.values():
			if len(rows)>1:
				dupes.extend(rows)
		#for d in self.da
		data = self._getData_(dupes)
		self.VIEW.updateView(data, groupBy='name', sortBy='cut_order')
		#self.VIEW.setGrouping('name')
		self.VIEW.expandGroups()
		self.showAllAction.setEnabled(True)


	def __filterUniqueNames(self, x=None):
		self._log.debug('')
		filtered = {}
		for row in self._data:
			value = row['name']['text']
			filtered.setdefault(value, [])
			filtered[value].append(row)
		unique = []
		for rows in filtered.values():
			if len(rows)==1:
				unique.extend(rows)
		data = self._getData_(unique)
		self.VIEW.updateView(data, groupBy=None, sortBy='cut_order')
		self.showAllAction.setEnabled(True)


	def getEnabledShots(self):
		'''Returns the ``CutList`` shot entries for those shots that are enabled
		in the ``TreeModel``.'''
		self._log.debug('')
		#def _doIt(*args, **kwargs):
		# todo: define model primsary key (using default - id - here)
		if not self.CUTLIST:
			err = UserError('No shots loaded')
			self.showError(err)
			raise err

		cutData = self.CUTLIST.shots
		cutDataD = dict([((s['id'],id(s)), s) for s in cutData])
		modelData = dict([(s['id']['value'], s) for s in self.MODEL.DATA])
		assert len(cutData) == len(modelData), (len(cutData), len(modelData))
		enabled = []
		for cut in cutData:
			if modelData[cut['id']]['create']['value']:
				enabled.append(cut)
		return enabled
		#return self._executeProtected(_doIt)


	def getSelectedShots(self):
		self._log.debug('')
		if not self.CUTLIST:
			err = UserError('No shots loaded')
			self.showError(err)
			raise err

		selectedRows = self.VIEW.getSelectedRows() # something selected signal
		selectedShots = []
		__selectedRowsData = {}
		for row in selectedRows:# todo: extract this to treeView
			colKey = 'name'
			data = dict([(d[colKey], d) for d in row['rowData']])
			selectedShots.append(data['name']['value'])
			__selectedRowsData[data['name']['value']] = data
		shots = [s for s in self.CUTLIST.shots if s['name'] in selectedShots]
		return shots


	def assertShots(self):
		self._log.debug('')
		if not self.CUTLIST:
			self.showError('No shots are loaded')
			raise UserError('No shots are loaded')
		return True


class CutListGui(treeview.TreeGui, CutListController):
	'''Gui for displaying parsed FinalCut Xml'''
	_log = loggers2.getLogger(__name__+'.CutListGui')
	_log.debug2 = _log.debug

	_app_id = ('qScripts','qCut 2.0b')

	def __init__(self, parent,
		         project='',
		         xmlFile=r"S:\pipeline\test_projects\qshot_test_project\editorial\qshot_import\q000.0_chop.xml",
		         cutList=None,
		         errors='strict',
		         columnOrder=None,
		         columnHide=None,
		         cutlist_class=cutlist.CutList,
		         readOnly=False, **kwargs):
		if not MAYA:
			self._log.debug('CLEAR_LOGVIEW!')
		#self._log.info("'%s', '%s'" % (projectname, xmlFile))


		self.readOnly = readOnly
		self.CUTLIST = None
		self.PROJECT = project or {'code': PROJECT_CODE}
		self.xmlFile = xmlFile
		self.errors = errors
		self.progressBar = None

		self.data = self.initialLoad(cutList, xmlFile)

##		columnOrder = self.getColumnOrder(columnOrder)
##		columnHide = columnHide or self._columnHide # blahrrgh, need to translate this as well


		# Call init on controller explicitely. Note: This sets projectShit, at least for now
		CutListController.__init__(self)

		self.appOld = application.QcutApp()
		self.appx = qshot.core.connect_to_app2(self, self.appOld, 'CutListGui')

		# Call parent class TreeGui which then q_mainWindow constructor
		# args that will be passed to TreeView gui base
		winArgs = dict(parent = parent,
				       data = self.data,
				       columnOrder = CONFIG.columns,
				       columnHide = CONFIG.columns_hide,
				       columnWidths = CONFIG.column_widths,
				       editable = False,
				       addRemoveRows = False,
				       width = 1000,
				       height=600,
				       class_displaydata = displaydata.DisplayData,
		               app = self.appOld,
				       )
		super(CutListGui, self).__init__(**winArgs)
		self.appOld._after_build(self)

##		isinstance(self.CUTLIST, cutlist.CutList)
##		isinstance(self.MODEL, treeview.TreeModel)
##		isinstance(self.VIEW, treeview.TreeView)
##		isinstance(self.COLUMNS, treeview.Columns)

		self.setWindowTitle(len(self.CUTLIST), self.xmlFile) # slot

		action = qg.QAction(self.window)
		action.setShortcut('Ctrl+Alt+Backspace')
		action.triggered.connect(lambda: self._log.debug('CLEAR_LOGVIEW!'))
		self.window.addAction(action)


	def setupUi(self, parent):
		self._log.debug2('')
		#super(CutListGui, self).setupUi(parent)
		self.gui = qcut_ui.Ui_MainWindow()
		self.gui.setupUi(parent)

		# cant find the original ui file, so need to do this here
		def abbabab(x):
			self.gui.options__offset_global_value.setEnabled(x)
		self.gui.options__offset_global_apply.clicked[bool].connect(abbabab)

		self.gui.options__offset_global_apply.clicked.connect(lambda x: self.reloadCutList())
		self.gui.button_rename_shots.clicked.connect(lambda x: self.reloadCutList())
		self.gui.options__offset_global_value.valueChanged.connect(lambda x: self.reloadCutList())
		self.gui.options__offset_value.valueChanged.connect(lambda x: self.reloadCutList())
		self.gui.options__offset_minimum_value.valueChanged.connect(lambda x: self.reloadCutList())
		self.gui.options__disable_local_shit.clicked.connect(lambda x: self.reloadCutList())
		self.gui.options__offset_start_on_hundred.clicked.connect(lambda x: self.reloadCutList())
		self.gui.options__offset_start_on_hundred_plus_one.clicked.connect(lambda x: self.reloadCutList())
		self.gui.options__fuckit.clicked.connect(lambda x: self.reloadCutList())

		def fuckIt():
			fuckit = self.gui.options__fuckit.isChecked()
			self.gui.groupBox_frameOffset.setDisabled(fuckit)
		fuckIt()
		self.gui.options__fuckit.clicked.connect(fuckIt)


		# init gui elements that exist in separate classes
		#self.gui.setupRvBox()

##		if self.xmlFile:
##			self.gui.xmlPath_lineEdit.setText(self.xmlFile)
##		num_rows = self.data and len(self.data) or 0

		# gotta call update when inside maya for some reason; initial gui won't show
		#if 'maya' in sys.executable:
		try:
			self.updateView()
		except Exception as err:
			print('wdoweid30i', repr(err))
		#self.gui.__makeAccordions()
		# Hide old trash
		self.gui.groupBox_commands.hide()
		self.gui.groupBox_sequenceName.hide()
		self.gui.groupBox_tracks.hide()
		self.gui.options__disable_local_shit.hide()
		self.gui.options__offset_global_apply.hide()
		self.gui.options__offset_global_value.hide()


	def show(self, *x):
		self._log.debug2('')
		# oh but what the fuck
		self.gui.options__offset_global_value.setProperty("value", 1001)
		self.gui.options__offset_value.setProperty("value", 1001)
		self.gui.options__offset_minimum_value.setProperty("value", 100)
		self.gui.options__offset_minimum_value.setProperty("value", 100)
		super(CutListGui, self).show(*x)


	def setupToolbar(self):
		self._log.debug2('')
		#seqName = self.CUTLIST and self.CUTLIST.get_seqname() or ''
		#if self.PROJECT:
		#	sequences = self.projectShit.getSequences(self.PROJECT['code'])#) # controller

		toolbar = cutlist_gui_stuff.ToolbarTop(self.window, self, self.appOld)
		toolbar.setProject.connect(lambda x: self.setProject(x))
		#toolbar.fillSequenceCombo(seqName, sequences)
		self.window.addToolBar(toolbar)
		self.toolbar = toolbar


	def populateSequenceCombo(self):
		self._log.debug('')
		sequences = self.appOld.get_xmls(name_only=True)
		self.toolbar.seqCombo.fill(sequences)

	def setProject(self, project):
		self._log.info(unicode(project))
		self.PROJECT = project
		self.appOld.PROJECT = project
		self.toolbar.PROJECT = project
		self.populateSequenceCombo()

	def showError(self, err):
		self._log.debug(repr(err))
		if err.__class__.__name__ not in ('UserError', 'ShotgunError', 'WindowsError', 'OSError'):
			message = 'Python error: ' + str(err)
		else:
			message = str(err)
		qg.QMessageBox.critical(self.window,
				                err.__class__.__name__,
				                message,
				                qg.QMessageBox.Ok)
		self.enableGui()


	def enableGui(self):
		self._log.debug2('')
		if not hasattr(self, 'window'):
			return # gui not built yet
		self.window.setDisabled(False)
		self.window.setCursor(qc.Qt.ArrowCursor)

		if self.progressBar:
			self.progressBar.hide()

		try: # building toolBar fails when switching project, loading demo data
			self.toolbar.toolBarButtons['collectThumbs'].setEnabled(True)
		except:
			pass

	def __signals_settings(self): pass

	def initSlots(self):
		self.gui.button_rename_shots.clicked.connect(self.cmd_rename_shots)
		#self.gui.button_set_image_sequence.clicked.connect(self.cmd_set_image_sequence)
##		self.gui.button_set_audio_offset.clicked.connect(self.cmd_set_audio_offset)
		self.gui.action_showCutsAsText.triggered.connect(self.showCutsAsText)
##		self.global_startframe_checkBox.clicked.connect(self.updateView)

		for what in ('disable_local_shit',
				     'offset_global_apply', 'offset_global_value',
				     'offset_apply', 'offset_value',
				     'offset_minimum_apply', 'offset_minimum_value',
				     'offset_start_on_hundred', 'offset_start_on_hundred_plus_one',
				     'imageplanes_create', 'imseq_use_editdir', 'imseq_use_shotdir'):
			widget = getattr(self.gui, 'options__'+what, None)
			if widget:
				if isinstance(widget, (qg.QCheckBox, qg.QRadioButton)):
					widget.clicked.connect(
						lambda value, name=what: self.updateData(name, value))
				else:
					widget.valueChanged.connect(
						lambda value, name=what: self.updateData(name, value))

			#self.sequenceName_lineEdit.editingFinished.connect(self.cmd_setSeqName)


	def getOptions(self):
		if not hasattr(self, 'gui'):#, 'options__offset_global_apply'):
			# Initial data load; gui doesnt exist yet
			return {}
		options = {
			'fuckit':                           self.gui.options__fuckit.isChecked(),
			'offset_global_apply':              self.gui.options__offset_global_apply.isChecked(),
			'offset_global_value':              self.gui.options__offset_global_value.value(),

			#'offset_apply':                     self.gui.options__offset_apply.isChecked(),
			'offset_value':                     self.gui.options__offset_value.value(),

			#'offset_minimum_apply':             self.gui.options__offset_minimum_apply.isChecked(),
			'offset_minimum_value':             self.gui.options__offset_minimum_value.value(),

			'offset_start_on_hundred':          self.gui.options__offset_start_on_hundred.isChecked(),
			'offset_start_on_hundred_plus_one': self.gui.options__offset_start_on_hundred_plus_one.isChecked(),
			'fuckit':                           self.gui.options__fuckit.isChecked(),

##			'imageplanes_create':               self.gui.options__imageplanes_create.isChecked(),
			#'imseq_use_editdir':                True,#self.options__imseq_use_editdir.isChecked(),
			#'imseq_use_shotdir':                False,#self.options__imseq_use_shotdir.isChecked(),

			'seqname_from_edit':                False,#self.options__seqname_from_edit.isChecked(),
			'seqname_from_filename':            True,#self.options__seqname_from_filename.isChecked()
		}
		return options


	def getSeqName(self):
		if not self.CUTLIST:
			return ''
		# listener here
		settings = self.getOptions()
##		seqName = self.CUTLIST.get_seqname(settings['seqname_from_edit'],
##		                                         settings['seqname_from_filename'])
		seqName = self.CUTLIST.get_seqname(False, True)

		# wtf: also SETTING HERE! Move to view
		#self.sequenceName_lineEdit.setText(seqName)

		if hasattr(self.CUTLIST, 'shots_renamed'):
			self.cmd_rename_shots(seqName) # slot

		return seqName


	def updateView(self, data=None, groupBy=None, sortBy=None, caller=None): # ontroller?
##		print 'updateView', caller
		self._log.debug('')
		data = self._getData_(data)
		self.VIEW.updateView
		super(CutListGui, self).updateView(
			data, groupBy=groupBy, sortBy=sortBy,
			fps = self.CUTLIST.fps,
			thumbdir = self.CUTLIST.get_thumb_dir())


	def addView(self, data, groupBy, dataFormat='',  **kwargs):
		self._log.debug2('')
		super(CutListGui, self).addView(data, groupBy, dataFormat,
				                        fps = 25,
				                        thumbdir = None, #self.CUTLIST.get_thumb_dir(),
				                        **kwargs)
		self.gui.gridLayout.addWidget(self.VIEW, 0, 0, 1, 1)
		return self.VIEW


	def setWindowTitle(self, rows, filePath=''):
		self._log.debug2('')
		filePath = Path(filePath)
		date = filePath.exists() and filePath.created().format('%A %b %d, %Y - %H:%M') or ''

		Path.created
		self.window.setWindowTitle(
			'%(name)s: %(file)s (%(rows)s shots) - %(date)s - qCut %(version)s' \
			% {'name': 'qCut',
			   'file':filePath.name,
			   'rows': rows,
			   'date': date,
			   'version': _init.__version__,})


	def showCutsAsText(self):
		self._log.debug2('')
		self.assertShots()
		data = self.getEnabledShots()
		for i, shot in enumerate(data):
			data[i] = shot.copy()
			if data[i]['extra']:
				if isinstance(data[i]['extra'], basestring):
					data[i]['extra'] = eval(data[i]['extra'])
			#else:
			#	data[i]['extra'] = 'missing'
		return self.textWindow('Cuts', data)


def main(projectname=PROJECT_CODE, demo=0,
         fps=int(os.getenv('FPS', 24)), **kwargs):
	mayaFrameRates = {15 : "game",
                      24 : "film",
                      25 : "pal",
                      30 : "ntsc",
                      48 : "show",
                      50 : "palf",
                      60 : "ntscf" }
	if MAYA:
		import maya.cmds as m
		m.currentUnit(time=mayaFrameRates[fps])

	return CutListGui.launch(projectname=projectname,
	                         dark='maya' not in sys.executable)


if __name__=='__main__':
	
	main()

