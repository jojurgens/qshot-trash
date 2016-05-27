import os, sys, time
tm = time.time()
from copy import deepcopy
#import pprint
from random import randint
##import qshot.lib.qpath
##reload(qshot.lib.qpath)
##Path = qshot.lib.qpath.Path
import qshot.qt.qthelpers as qth
from qshot.lib.qpath import Path
import qshot.lib.helpers as h
import cutlist_gui_displaydata as displaydata

from qshot.qt import QtCore as qc
from qshot.qt import QtGui as qg

import __init__ as _init

import treeview

# qcut package imports
import ui.qcut_ui as qcut_ui
import cutlist as cutlist
import __init__ as _init
import config as CONFIG
import cutlist_gui_stuff

UserError = cutlist.UserError

MAYA = 'maya' in sys.executable
print "Import Modules: %s seconds" % (round(time.time()-tm, 4) )

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

def log(text, level=1, logger=None):
	if logger:
		logger(level, text)


NAME = '%s %s (qScripts_%s, %s)' % (_init.__name__, _init.__version__,
                                    _init.__qscripts_version__, _init.__status__)


class ProjectShit(object):
	_log = register_logger(_LOGNAME+'ProjectShit')

	def __init__(self, projectname):
		self.projectname = projectname

	def getSequences(self, projectname):
		self.sequences = []
		xml_dir = Path(CONFIG.xml_dir % projectname)
		if not xml_dir.exists():
			return self.sequences
		for xml in xml_dir.files('*.xml'):
			self.sequences.append(str(xml.stem))
		self.sequences.insert(0, '')
		return self.sequences


class CutListController(cutlist_gui_stuff.SettingsPanelMixin):
	_log = register_logger(_LOGNAME+'CutListController')

	def __init__(self, *args, **kwargs):
		self._log.debug('CutListController.__init__ %s, %s' % (str(args), str(kwargs)))
		self.projectShit = ProjectShit(CONFIG.default_projects[0])

		isinstance(self.CUTLIST, cutlist.CutList)
##		isinstance(self.MODEL, treeview.TreeModel)
##		isinstance(self.VIEW, treeview.TreeView)
##		isinstance(self.COLUMNS, treeview.Columns)


	def testing_schmesting(self):
		# Only called by subclasses of CutListGui and is overriddden there
		# This is just to verify that the inheritance is working
		raise Exception('Shouldnt have made it here')

	def _get_class(self, name):
		self._log.debug('')
		if name=='CutList':
			print 'DECREPATED - _get_class()'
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
		options = self.getOptions()
		if kwargs:
			options.update(kwargs)

		overrides = None
		if hasattr(self, 'CUTLIST') and pass_overrides:
			# second run
			overrides = self.CUTLIST.get_overrides()

		empty = False
		if not xmlFile:
			empty = True
		return cutlist.CutList(xmlFile, maya=maya, overrides=overrides,
				               projectname=self.projectname, empty=empty, **options)


	def _getData_(self, data=None):
		self._log.debug("CutListController._getData_(%s)" % data is not None)

		data = data or self.CUTLIST.shots
		data = deepcopy(data)

		# Ensure that data contains all the CONFIG.columns (for backwards compatibility, for example)
		for k in CONFIG.columns:
			for s in data:
				if k not in s:
					s[k] = None
		return data


	def loadXml(self, filename=None):
		self._log.info("CutListController.loadXml('%s')" % filename)

		self.setCursor(self.window, True)
		if self.app:
			self.app.processEvents()

		def _doLoad(filename):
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
			self.xmlPath_lineEdit.setText(filename)
			self.setWindowTitle(len(self.CUTLIST.shots), filename)
			self.toolBarTop.setSequenceComboValue(self.getSeqName())
			self.getSeqName()

		self._executeProtected(_doLoad, filename)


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
		print 'cmd_createShots', self.xmlFile
		self.CREATE_SHOTS = self.getCutList(xmlFile=self.xmlFile, maya=True)

	def cmd_setSeqName(self):
		# todo: Why is this triggered multiple times?
##		return # 2013 #2016-05-04
##		self.assertShots()
		self._log.info('OLSEN HACK')
		name = 'q002.0' # olsenbanden
		if self.CUTLIST.seqname == name:
			return
		self.CUTLIST.seqname = str(name)
##		#if hasattr(self.CUTLIST, 'shots_renamed'):
		self.cmd_rename_shots()

	def cmd_rename_shots(self):
##		return # 2013 #2016-05-04
##		self.assertShots()
##		tm = time.time()
		self._log.info('OLSEN HACK')
		seqname = 'q00.0' # olsenbanden
		self.CUTLIST.rename_shots(seqname)
		print 'Renamed shots in %s' % h.sec2str(time.time()-tm)
		self.VIEW.updateView
		self.updateView(groupBy=None, sortBy='cut_order') # signal

	def cmd_set_image_sequence(self):
		self._log.debug('')
		self.assertShots()
		args = self.getOptions()
		self.CUTLIST.set_image_sequence(True, args['imseq_use_editdir'],
				                        args['imseq_use_shotdir'])
		self.updateView(groupBy=None, sortBy='cut_order')# signal

	def cmd_publish(self):
		self._log.debug('')
		self.assertShots()
		shots = self.getEnabledShots()
		enabledNames = [s['name'] for s in shots]
		shotsDisabled = [s for s in self.CUTLIST if s['name'] not in enabledNames]

		if not shots:
			return

		self.window.setDisabled(True)
		self.progressBar = cutlist_gui_stuff.ProgressBarWin()

		submit = self._executeProtected(self.CUTLIST.publish,
				                        shots,
				                        logger = self.progressBar.update,
				                        shots_disabled = shotsDisabled)

		self.updateView()
		self.progressBar.hide()

		qg.QMessageBox.information(self.window, 'Shotgun happiness',
				                   self.CUTLIST.get_publish_result_message(),
				                   qg.QMessageBox.Ok, qg.QMessageBox.Cancel)


	def cmd_collectThumbs(self, *x):
		thumbs = [(s['name'], Path(s['imseq'])) for s in self.getEnabledShots()]
		thumbdir = Path(u'n:/%s/edit/xml/thumbnails' % self.projectname)
		copied = []
		for shotname, thmb in thumbs:
			name, num, ext = thmb.name.splitnum()
			copy_to = Path(thumbdir, shotname + ext)
			self._executeProtected(thmb.copy, copy_to)
			copied.append(copy_to)
			print 'Copied \n\t%s to \n\t%s' % (thmb, copy_to)


	def cmd_play(self, selectedOnly=False, audioOffset=None):
		self._log.debug('')
		seqname = self.CUTLIST.get_seqname()
		paths = self.CUTLIST.edit_paths.replace([('SEQ_NAME', seqname)])

		gaps = 0
		if audioOffset is None:
			audioOffset = qth.getValue(self.option__play_offsets)
		if audioOffset:
			gaps = 2
		elif qth.getValue(self.option__gaps_apply):
			# Get gap options from rv tab. This is overridden if playing heads & tails
			gaps = qth.getValue(self.option__gap)

		shots = self.get_rv_shotdata(selectedOnly, audioOffset)

		# TEMP HACK 2013
		audio = r'N:\%s\editorial\sequences\SEQ\audio\SEQ_v001.wav' % self.projectname
		audio = audio.replace('SEQ', seqname)

		for s in shots:
			s['audio'] = audio
		self.box_rv.play(shots, audio, gaps, outfps=24, rv32=audioOffset, audioOffset=audioOffset)


	def get_rv_shotdata(self, selectedOnly, audioOffset=False):
		self._log.debug('')
		shots = selectedOnly and self.getSelectedShots() or self.getEnabledShots()
		# Use original imseq frame numbers, not offset ones
		# TODO: All the ways of managing frame numbers, with animatic vs real edit
		shots = [s.copy() for s in shots]

		for s in shots:
			if not s['audio']:
				editPaths = self.CUTLIST.edit_paths
				s['audio'] = editPaths.audio.replace('.wav', '_BEEP.wav')

		if audioOffset:
			# use ofset numbers instead of real number
			for s  in shots:
				s['cut_in'] = s['audio_in']
				s['cut_out'] = s['audio_out']
		else:
			for s  in shots:
				s['cut_in'] = s['cut_in_orig']
				s['cut_out'] = s['cut_out_orig']
		return shots

	def cmd_set_audio_offset(self, selectedOnly=False):
		self._log.info('')
		self.assertShots()
		shots = selectedOnly and self.getSelectedShots() or self.getEnabledShots()

		import wip
		reload(wip)
		wip.fuckYeah(shots)

		self.updateView()

		#self.box_rv.play(shots, audio_export=True)

	def __stuff(x):
		pass

	def updateData(self, what, value):
		self._log.debug("%s='%s'" % (what, value))
		tm = time.time()
		options = self.getOptions()

		if not self.CUTLIST:
			print 'No cutlist loaded'
			return

		if what in ('offset_apply', 'offset_value',
				    'offset_minimum_apply', 'offset_minimum_value',
				    'offset_start_on_hundred', 'offset_start_on_hundred_plus_one'):
			self.CUTLIST.set_startframe_local(**options)

		elif what in ('offset_global_apply', 'offset_global_value'):
			self.CUTLIST.set_startframe_global(options['offset_global_apply'],
						                       options['offset_global_value'])

		elif what=='imageplanes_create':
			#self.CUTLIST.set_imageplanes_create(self.checkBox_imageplanes_create.isChecked())
			print 'imageplanes_create not implemented'

		elif what=='imseq_use_editdir':
			#self.cmd_set_image_sequence(**options)
			print 'cmd_set_image_sequence not implemented'

		elif what=='imseq_use_shotdir':
			#self.cmd_set_image_sequence(**options)
			print 'cmd_set_image_sequence not implemented'

		elif what in ('seqname_from_filename', 'seqname_from_edit'):
			# todo: update imseq, shotname
			self.getSeqName()

		self.updateView()


	def getXmlStartDir(self):
		'''Returns path to start browsing for xml files. todo todo'''
		#return 'N:/%s/edit/xml' % CONFIG.default_projects[0]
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
		self.xmlPath_lineEdit.setText(self.xmlFile)
		self.setWindowTitle(len(self.CUTLIST.shots), self.xmlFile)
		self.getSeqName()


	def filterDuplicateNames(self, x=None):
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


	def filterUniqueNames(self, x=None):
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
	_log = register_logger(_LOGNAME+'CutListGui')
	_log.debug2 = lambda x: x

	_app_id = ('qScripts','qCut 2.0')
	#name = NAME
	_columnOrder  = CONFIG.columns
	_columnHide = CONFIG.columns_hide
	#__module_path__ = 'qcut.cutlist_gui'
	#windowIcon = CONFIG.icons2 + '/multimedia-icon.png'

	def __init__(self, parent=None,
		         projectname='',
		         xmlFile='',
		         cutList=None,
		         errors='strict',
		         columnOrder=None,
		         columnHide=None,
		         cutlist_class=cutlist.CutList,
		         readOnly=False, **kwargs):
		self._log.debug('CLEAR_LOGVIEW!')
		self._log.info("'%s', '%s'" % (projectname, xmlFile))


		self.readOnly = readOnly
		self.projectname = projectname
		self.xmlFile = xmlFile
		self.errors = errors

		#self._cutlist_class = cutlist_class
		self.progressBar = None

		self.data = self.initialLoad(cutList, xmlFile)

		columnOrder = self.getColumnOrder(columnOrder)
		columnHide = columnHide or self._columnHide # blahrrgh, need to translate this as well

		# args that will be passed to TreeView gui base
		winArgs = dict(parent = parent,
				       data = self.data,
				       columnOrder = columnOrder,
				       columnHide = columnHide,
				       columnWidths = CONFIG.column_widths,
				       editable = False,
				       addRemoveRows = False,
				       width = 1000,
				       height=600,

				       # pass custom data class
				       class_displaydata = self._get_class('DisplayData')
				       )

		# Call init on controller explicitely. Note: This sets projectShit, at least for now
		CutListController.__init__(self)

		# Call parent class TreeGui which then q_mainWindow constructor
		super(CutListGui, self).__init__(**winArgs)

		isinstance(self.CUTLIST, cutlist.CutList)
		isinstance(self.MODEL, treeview.TreeModel)
		isinstance(self.VIEW, treeview.TreeView)
		isinstance(self.COLUMNS, treeview.Columns)
		# treeview.TreeViewWindowBase.__init__(self, winArgs)

		#self.gui.setupUi(se)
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

		# set annoying boxes
		self.setDefaults()

		# init gui elements that exist in separate classes
		self.gui.setupRvBox()

		if self.xmlFile:
			self.gui.xmlPath_lineEdit.setText(self.xmlFile)
		num_rows = self.data and len(self.data) or 0

		# gotta call update when inside maya for some reason; initial gui wont show
		#if 'maya' in sys.executable:
		self.updateView()

		self.gui.__makeAccordions()

	def show(self, *x):
		self._log.debug2('')
		# oh but what the fuck
		self.gui.options__offset_global_value.setProperty("value", 1001)
		self.gui.options__offset_value.setProperty("value", 1001)
		self.gui.options__offset_minimum_value.setProperty("value", 100)
		self.gui.options__offset_minimum_value.setProperty("value", 100)
		super(CutListGui, self).show(*x)

	def setupRvBox(self):
		self._log.debug2('')
		self.box_rv = RvBox(
			parent = None,
			owner = self,
			shots = None,
			audio = None
		)
		#self.box_rv._parent.setDisabled(True)


	def setupToolbar(self):
		self._log.debug2('')
		seqName = self.CUTLIST and self.CUTLIST.get_seqname() or ''
		sequences = self.projectShit.getSequences(self.projectname)#) # controller

		self.gui.toolBarTop = cutlist_gui_stuff.ToolbarTop(
			self.window, self, self.projectname, sequences, seqName)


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
		self.gui.enableGui()


	def enableGui(self):
		self._log.debug2('')
		if not hasattr(self, 'window'):
			return # gui not built yet
		self.window.setDisabled(False)
		self.gui.setCursor(self.window, False)

		if self.progressBar:
			self.progressBar.hide()

		try: # building toolBar fails when switching project, loading demo data
			self.gui.toolBarTop.toolBarButtons['collectThumbs'].setEnabled(True)
		except:
			pass

		#self.box_rv._parent.setEnabled(True)


	def __makeAccordions(self):
		self._log.debug2('')
		from qtlib.accordion.accordionwidget import AccordionWidget
		self.gui.accordions = {}
		for groupBox in ('sequenceName', 'commands', 'frameOffset',
				         'tracks', 'mayaOptions'):
			box = getattr(self, 'groupBox_'+groupBox)
			boxWidth = box.width()
			boxHeight = box.height()
			accordion = AccordionWidget(self.gui.centralwidget)
			accordion.addItem(groupBox, box)
			#accordion.setMinimumWidth(200)
			accordion.setMinimumWidth(boxWidth)
			accordion.setMaximumWidth(boxWidth)
			accordion.setMinimumHeight(boxHeight+20)
			accordion.setMaximumHeight(boxHeight+20)
			accordion.setVerticalScrollBarPolicy(qc.Qt.ScrollBarAlwaysOff)
			accordion.setHorizontalScrollBarPolicy(qc.Qt.ScrollBarAlwaysOff)
			self.gui.verticalLayout_9.addWidget(accordion)
			self.gui.accordions[groupBox] = accordion

			box.setFlat(True)
			box.setTitle('')


	def setDefaults(self):
		self._log.debug2('')
		# temp hack: frame overrides and shit
		boxes = ('options__offset_apply options__offset_minimum_apply '
				 'options__offset_start_on_hundred').split(' ')
		for b in boxes:
			box = getattr(self, b)
			box.blockSignals(True)
			box.setChecked(self.projectname in ('pelle2', 'knutsen'))
			box.blockSignals(False)


	def updateView(self, data=None, groupBy=None, sortBy=None, caller=None): # ontroller?
##		print 'updateView', caller
		self._log.debug('')
		data = self.gui._getData_(data)
		self.VIEW.updateView
		super(CutListGui, self).updateView(
			data, groupBy=groupBy, sortBy=sortBy,
			fps = self.CUTLIST.fps,
			thumbdir = self.CUTLIST.get_thumb_dir())


	def getColumnOrder(self, columnOrder=None):
		self._log.debug2('')
##		print 'columnOrder',columnOrder
		CONFIG.columns = columnOrder or self._columnOrder[:]
		if not self.CUTLIST:
			return CONFIG.columns
		all_keys = sorted(self.CUTLIST.shots[0].keys())
		CONFIG.columns.extend([k for k in all_keys if k not in CONFIG.columns])
		return CONFIG.columns


	def initSlots(self):
		self._log.debug2('')
		cutlist_gui_stuff.SettingsPanelMixin.initSlots(self)

		self.gui.action_Publish.triggered.connect(self.cmd_publish)
		self.gui.action_Collect_Thumbnails.triggered.connect(self.cmd_collectThumbs)

		self.gui.action_Export_All_Shots.triggered.connect(lambda x:self.cmd_convert(False))
		self.gui.action_Export_Selected_Shots.triggered.connect(lambda x:self.cmd_convert(True))


	def onRowClicked(self, index):
		self._log.debug2('')
		#if not MAYA:
		#	return
		if index == self.VIEW._lastClicked:
			return # Stop when firing multiple times. Why does it?
		self.VIEW._lastClicked = index

		data = index.internalPointer().itemData
		data = dict([(cell['name'], cell['value_display']) for cell in data])

		print ('CutListGui.onRowClicked: '
			   '%(name)s - local time: %(cut_in)s-%(cut_out)s, '
			   'global time: %(edit_in)s-%(edit_out)s')  % data

		#ms.doShit(cutData)


	def initBottomBar(self):
		return
##		toolBar = self.window.bottomBar = self.gui.toolBar = qg.QToolBar(self.window)
		self.window.addToolBar(qc.Qt.BottomToolBarArea, toolBar)
		self.gui.toolBar.setMaximumHeight(30)
		self.gui.toolBar.setMovable(False)
		self.gui.toolBar.setFloatable(False)

		checkBox_auto = qg.QCheckBox()
		checkBox_auto.setText('Auto Set Range')
		self.gui.toolBar.addWidget(checkBox_auto)

		button = qg.QPushButton()
		button.setText(' Set Range to All ')
		self.gui.toolBar.addWidget(button)


	def showAll(self):
		self._log.debug2('')
		self.VIEW.updateView(self.gui._data, groupBy=None, sortBy='cut_order')
		self.showAllAction.setDisabled(True)


	def addView(self, data, groupBy, dataFormat='',  **kwargs):
		self._log.debug2('')
		super(CutListGui, self).addView(data, groupBy, dataFormat,
				                        fps = self.CUTLIST.fps,
				                        thumbdir = self.CUTLIST.get_thumb_dir(),
				                        **kwargs)
		self.gui.gridLayout.addWidget(self.VIEW, 0, 0, 1, 1)
		return self.VIEW


	def setWindowTitle(self, rows, filePath=''):
		self._log.debug2('')
		#where = Path(__file__.lower()).replace('\\', '/').splitstr('/qscripts/')[1].splitstr('_')[1]
		#where = ''
		filePath = Path(filePath)
		date = filePath.exists() and filePath.created().format('%A %b %d, %Y - %H:%M') or ''

		Path.created
		self.window.setWindowTitle(
			'%(name)s: %(file)s (%(rows)s shots) - %(date)s - qCut %(version)s' \
			% {'name': 'qCut',
			   'file':filePath.name,
			   'rows': rows,
			   'date': date,
			   'version': _init.__version__,
			   #'where': where
			   })

	def showCutsAsText(self):
		self._log.debug2('')
		self.gui.assertShots()
		data = self.gui.getEnabledShots()
		for i, shot in enumerate(data):
			data[i] = shot.copy()
			if data[i]['extra']:
				if isinstance(data[i]['extra'], basestring):
					data[i]['extra'] = eval(data[i]['extra'])
			#else:
			#	data[i]['extra'] = 'missing'
		return self.gui.textWindow('Cuts', data)









class RvBox(object):
	_log = register_logger(_LOGNAME+'RvBox')

	def __init__(self, parent, owner=None, shots=None, audio=''):
		self._log.debug('')
		#super(RvBox, self).__init__()
		#self._parent = parent
		self._owner = owner
		self.SHOTS = shots
		self._audio = audio
		#self.setupUi(parent)
		self._rv = None
		#self.app = qg.QApplication.instance()
		#self.initSlots()


	def initSlots(self):
		self.button_play_all.clicked.connect(self.play)
		self.button_export_movie.clicked.connect(self.convert)
		self.button_kill_rvs.clicked.connect(self.kill)

	def update(self, shots, audio=None):
		self._log.debug("%i shots, audio=''" % (len(shots), audio))
		self.SHOTS = shots
		self._audio = audio


	def play(self, shots=None, audio=None, gaps=0, ___audio_export=False, audioOffset=False, **kwargs):
		self._log.debug("%i shots, audio=''" % (len(shots), audio))
		# todo: DONT take shots, audio args - except WHICH items in playlist to play
		# only set shots, audio in init
		audioOffset = False
		shots = shots or self.SHOTS
		if not shots:
			qg.QMessageBox.critical(None, 'Error',
						            'Could not find image sequences',
						            qg.QMessageBox.Ok, qg.QMessageBox.Cancel)
			return

		audio = audio or self._audio
		# disable the play button for half a sec to avoid doubleclicks
		#self._owner.button_play_all.setDisabled(True)
		#self._owner.button_play_all.setText('Loading...')
		#QtGu.app.processEvents()
		import rv
		reload(rv)
		self._rv = rv.Rv(
			INPUT = shots,
			AUDIO = audio,
			gaps = gaps,
			audio_only = audioOffset,
			**kwargs
		)

		self._rv.play()
		time.sleep(1)


def main(projectname='olsenbanden_2016', demo=0, fps=24, **kwargs):
	CutListGui.launch(projectname=projectname, dark='maya' not in sys.executable)


if __name__=='__main__':
	from qshot.qt.launch import launch
	launch(CutListGui, projectname='solan2', dark=True)

