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
#import _dependencies.init_qt
import cutlist_gui_displaydata as displaydata

from qshot.qt import QtCore as qc
from qshot.qt import QtGui as qg

#import _dependencies.rv.rv_gui as rv

import __init__ as _init

#from qtlib.widgets import widgetMenu
import treeview

# qcut package imports
import ui.qcut_ui as qcut_ui
import cutlist as cutlist
import __init__ as _init
import config as CONFIG
import cutlist_gui_stuff

UserError = cutlist.UserError

MAYA = 'maya' in sys.executable

#import _dependencies.refresh_modules as rfr

print "Import Modules: %s seconds" % (round(time.time()-tm, 4) )

##def refresh():
##	import publish
##	# Do not refresh treeview, cutlist_gui_stuff (any class inherited by CutListGui).
##	# Leads to problems with calling super
##	# http://stackoverflow.com/questions/2808010/super-function-doesnt-work-inside-a-maya-python-module
##	import _dependencies.rv.ui.rv_ui as rv_ui
##	import finalcut.fcp_read as qfcp
##	rfr.refresh(qfcp, cutlist, _init, qcut_ui, rv_ui, CONFIG, publish)

def log(text, level=1, logger=None):
	if logger:
		logger(level, text)


NAME = '%s %s (qScripts_%s, %s)' % (_init.__name__, _init.__version__,
                                    _init.__qscripts_version__, _init.__status__)


class ProjectShit(object):
	def __init__(self, projectname):
		self.projectname = projectname

	def getSequences(self, projectname):
		self.sequences = []
		#CONFIG.xml_dir = ('n:/%s/edit/xml' % projectname)
		CONFIG.xml_dir = Path(CONFIG.xml_dir)
		if not Path(CONFIG.xml_dir).exists():
			return self.sequences
		for xml in Path(CONFIG.xml_dir).files('*.xml'):
			self.sequences.append(str(xml.stem))
		self.sequences.insert(0, '')
		return self.sequences


class CutListController(cutlist_gui_stuff.SettingsPanelMixin):

	def __init__(self, *args, **kwargs):
		log('CutListController.__init__ %s, %s' % (str(args), str(kwargs)))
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
		if name=='CutList':
			return cutlist.CutList
		if name=='DisplayData':
			return displaydata.DisplayData


	def getCurrentSequence(self):
##		if not self.xmlFile:
##			err = UserError('No  loaded')
##			self.showError(err)
##			raise err
		return self.xmlFile


	def clear(self):
		self.CUTLIST = []
		self.VIEW.clear()


	def initialLoad(self, cutList, xmlFile):
		print "CutListController.initialLoad(%s, '%s')"\
			  % (str(cutList), xmlFile)
##		if cutList is None:
##			# cutlist not passed from outside; get it now
##			# maybe decrepate passing - just get it, man
##			if not xmlFile:
##				# Just display empty line to avoid gui raising errors
##				# Todo: Maybe handle this in treeModel code
##				##data = [dict([(k, None) for k in CONFIG.columns])]
##				data = self.CUTLIST = []#self.getCutList('', data=data)
##			else:
		self.CUTLIST = self.getCutList(xmlFile)
		data = self._getData_()
##		else:
##			self.CUTLIST = cutList
##			data = self._getData_()

		self.enableGui()
##
##
##		# TEMP HACK!!! this doesnt run in all data load situations
##		for d in data:
##			for c in self._columnOrder:
##				if c not in d:
##					d[c] = 'missing'

		return data

	def getCutList(self, xmlFile, maya=False, pass_overrides=True, **kwargs):
		#try:
		print("CutListController.getCutList('%s', maya=%s, pass_overrides=%s, **{%s})"\
			% (xmlFile, maya, pass_overrides, str(kwargs)))
		options = self.getOptions()
		if kwargs:
			options.update(kwargs)

		overrides = None
		if hasattr(self, 'CUTLIST') and pass_overrides:
			# second run
			overrides = self.CUTLIST.get_overrides()

		# get the CutList class. Default is cutlist.CutList, but that may be overridden
		CLASS = self._get_class('CutList')


			#audioFile = None,
		#instance CutList
		empty = False
		if not xmlFile:
			empty = True
		return CLASS(xmlFile, maya=maya, overrides=overrides,
				     projectname=self.projectname, empty=empty, **options)


	def _getData_(self, data=None):
		print "CutListController._getData_(%s)" % data is not None
		data = data or self.CUTLIST.shots
		data = deepcopy(data)

		# Ensure that data contains all the CONFIG.columns (for backwards compatibility, for example)
		for k in CONFIG.columns:
			for s in data:
				if k not in s:
					s[k] = None
##			if not all([k in s for s in data]):
##				raise KeyError("Expected key '%s' not found in cutlist" % k)
##		# convert Path objects to str
##		for d in data:
##			for k, v in d.items():
##				if k=='imseq':
##					pass
##				if v.__class__.__name__=='Path':# > do in treemodel?
##					d[k] = unicode(v)
		return data


	def loadXml(self, filename=None):
		print "CutListController.loadXml('%s')" % filename
		#self.clear() # do wwe wanna clear grid first?
		#self.window.setDisabled(True)
		#self.VIEW.setDisabled(True)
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

##		self.box_rv.update(
##		    self.CUTLIST.shots,
##		    r'N:/%s/edit/audio/sequences/%s.wav' % (self.projectname, self.getSeqName()))
##		self.box_rv._parent.setEnabled(True)


	def _executeProtected(self, func, *args, **kwargs):
		'''Execute a method wrapped in try/except. A decorator would have been
		more Pythonic, but it's such a pain to step through the code when
		everything is decorated.
		'''
		result = None
		err = None
		#result = func(*args, **kwargs)

		if os.environ['USERNAME'] in ('jo', 'jo'):
			# Unless this is a dev computer, try/except whole thing,  to ensure
			# window is reenabled when done, even if theres an error.
			#stupidHack = self.progressBar #
			#self.progressBar = None
			#self.enableGui()
			#self.progressBar = stupidHack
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
		print 'cmd_createShots', self.xmlFile
		self.CREATE_SHOTS = self.getCutList(xmlFile=self.xmlFile, maya=True)

	def cmd_setSeqName(self):
		# todo: Why is this triggered multiple times?
		return # 2013
		self.assertShots()
		name = self.sequenceName_lineEdit.text()
		if self.CUTLIST.seqname == name:
			return
		self.CUTLIST.seqname = str(name)
		#if hasattr(self.CUTLIST, 'shots_renamed'):
		self.cmd_rename_shots()

	def cmd_rename_shots(self):
		return # 2013
		self.assertShots()
		tm = time.time()
		seqname = self.sequenceName_lineEdit.text()
		self.CUTLIST.rename_shots(seqname)
		print 'Renamed shots in %s' % h.sec2str(time.time()-tm)
		self.VIEW.updateView
		self.updateView(groupBy=None, sortBy='cut_order') # signal

	def cmd_set_image_sequence(self):
		self.assertShots()
		args = self.getOptions()
		self.CUTLIST.set_image_sequence(True, args['imseq_use_editdir'],
				                        args['imseq_use_shotdir'])
		self.updateView(groupBy=None, sortBy='cut_order')# signal

	def cmd_publish(self):
		self.assertShots()
		shots = self.getEnabledShots()
		enabledNames = [s['name'] for s in shots]
		shotsDisabled = [s for s in self.CUTLIST if s['name'] not in enabledNames]

		if not shots:
			return

		# KUK = self.window.mapToGlobal(self.window.pos())
		self.window.setDisabled(True)
		self.progressBar = cutlist_gui_stuff.ProgressBarWin()#, self._app)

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

		if self.projectname=='rulletrappen':
			# TEMP HACK 2013
			audio = r'N:\rulletrappen\editorial\sequences\SEQ\audio\SEQ_v01.wav'
			audio = audio.replace('SEQ', seqname)
##		else:
##			raise Exception('audio')
##			# TEMP HACK 2011
##			audio = paths.audio.replace('.0.wav', '_0.wav')
		#audio = paths.audio.parent / 'beep2.wav'
		for s in shots:
			s['audio'] = audio
		self.box_rv.play(shots, audio, gaps, outfps=24, rv32=audioOffset)


	def get_rv_shotdata(self, selectedOnly, audioOffset=False):
		shots = selectedOnly and self.getSelectedShots() or self.getEnabledShots()
		#if self.projectname=='pelle2': # IF OFFSETS APPLIED!
		# Use original imseq frame numbers, not offset ones
		# TODO: All the ways of managing frame numbers, with animatic vs real edit
		shots = [s.copy() for s in shots]

		for s in shots:
			if not s['audio']:
				editPaths = self.CUTLIST.edit_paths
				s['audio'] = editPaths.audio.replace('.wav', '_BEEP.wav')

		if audioOffset:
			# use ofset numbers instead of real number
			#if shots[0]['audio_out'] != 0:
			# doing audio export
			for s  in shots:
				s['cut_in'] = s['audio_in']
				s['cut_out'] = s['audio_out']
		else:
			for s  in shots:
				s['cut_in'] = s['cut_in_orig']
				s['cut_out'] = s['cut_out_orig']
		return shots

##	def cmd_convert(self, selectedOnly=False):
##		#self.window.setDisabled(True)
##		shots = self.get_rv_shotdata(selectedOnly)
##		self.box_rv.convert(shots)

	def cmd_set_audio_offset(self, selectedOnly=False):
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
		tm = time.time()
		options = self.getOptions()

##		if self.options__disable_local_shit.isChecked():
##			options.update({
##				'offset_apply':            False,
##				'offset_minimum_apply':    False,
##				'offset_start_on_hundred': False})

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
		return CONFIG.xml_dir


	def reload(self): # debug only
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
		if not self.CUTLIST:
			self.showError('No shots are loaded')
			raise UserError('No shots are loaded')
		return True


##	def getDisabledShots(self):





class CutListGui(treeview.TreeGui, qcut_ui.Ui_MainWindow, CutListController):
	'''Gui for displaying parsed FinalCut Xml'''
	_app_id = ('qScripts','qCut 2.0')
	name = NAME
	_columnOrder  = CONFIG.columns
	_columnHide = CONFIG.columns_hide
	__module_path__ = 'qcut.cutlist_gui'
	windowIcon = CONFIG.icons2 + '/multimedia-icon.png'

	def __init__(self, parent=None,
	             projectname='',
	             xmlFile='',
	             cutList=None,
	             errors='strict',
		         columnOrder=None,
	             columnHide=None,
		         cutlist_class=cutlist.CutList,
	             readOnly=False, **kwargs):

		#self.parent = parent
		self.readOnly = readOnly
		self.projectname = projectname
		self.xmlFile = xmlFile
		self.errors = errors

		#self.shotgun_names = shotgun_names # wtf
		self._cutlist_class = cutlist_class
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

		#self.setupUi(se)
		self.setWindowTitle(len(self.CUTLIST), self.xmlFile) # slot

		#import actions
		#actions.insertRow(self.window, self.fileMenu)

	def setupUi(self, parent):
		super(CutListGui, self).setupUi(parent)

		# set annoying boxes
		self.setDefaults()

		# init gui elements that exist in separate classes
		self.setupRvBox()

		if self.xmlFile:
			self.xmlPath_lineEdit.setText(self.xmlFile)
		num_rows = self.data and len(self.data) or 0

		# gotta call update when inside maya for some reason; initial gui wont show
		#if 'maya' in sys.executable:
		self.updateView()
		#	self.initBottomBar()

##		icon1 = qg.QIcon()
##		icon1.addPixmap(qg.QPixmap(CONFIG.icons3 + '/icons/rename__bulkrenameutility.png'), qg.QIcon.Normal, qg.QIcon.Off)
##		self.button_rename_shots.setIcon(icon1)
##
##		icon2 = qg.QIcon()
##		icon2.addPixmap(qg.QPixmap(CONFIG.icons3 + '/icons/film/frames.png'), qg.QIcon.Normal, qg.QIcon.Off)
##		self.button_set_image_sequence.setIcon(icon2)

##		if self.readOnly:
##			self.menubar.hide()
##			self.dockWidget.hide()
##			self.toolBarTop.toolBar.hide()
##			self.xmlPath_label.hide()
##			self.xmlPath_lineEdit.hide()
##		del(self.readOnly, self.parent, self.data)

		self.__makeAccordions()

	def show(self, *x):


		# oh but what the fuck
		self.options__offset_global_value.setProperty("value", 1001)
		self.options__offset_value.setProperty("value", 1001)
		self.options__offset_minimum_value.setProperty("value", 100)
		self.options__offset_minimum_value.setProperty("value", 100)
		super(CutListGui, self).show(*x)

##	def doShitToTheGui(self, hide=False, show=True, disable=False):
##		items = [self.menubar, self.dockWidget, self.toolBarTop,
##		         self.xmlPath_label self.xmlPath_lineEdit]
##		for item in items:
##			if show:
##				item.show()
##			elif hide:
##				item.hide()
##			if disable:
##				item.

	def setupRvBox(self):
		self.box_rv = RvBox(
			parent = None,
			owner = self,
			shots = None,
			audio = None
		)
		#self.box_rv._parent.setDisabled(True)


	def setupToolbar(self):
		seqName = self.CUTLIST and self.CUTLIST.get_seqname() or ''
		#sequences = []
		#sequences = self._executeProtected(
		sequences = self.projectShit.getSequences(self.projectname)#) # controller

		self.toolBarTop = cutlist_gui_stuff.ToolbarTop(
			self.window, self, self.projectname, sequences, seqName)


	def showError(self, err):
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
		if not hasattr(self, 'window'):
			return # gui not built yet
		self.window.setDisabled(False)
		self.setCursor(self.window, False)

		if self.progressBar:
			self.progressBar.hide()

		try: # building toolBar fails when switching project, loading demo data
			self.toolBarTop.toolBarButtons['collectThumbs'].setEnabled(True)
		except:
			pass

		#self.box_rv._parent.setEnabled(True)


	def __makeAccordions(self):
		from qtlib.accordion.accordionwidget import AccordionWidget
		self.accordions = {}
		for groupBox in ('sequenceName', 'commands', 'frameOffset',
				         'tracks', 'mayaOptions'):
			box = getattr(self, 'groupBox_'+groupBox)
			boxWidth = box.width()
			boxHeight = box.height()
			accordion = AccordionWidget(self.centralwidget)
			accordion.addItem(groupBox, box)
			#accordion.setMinimumWidth(200)
			accordion.setMinimumWidth(boxWidth)
			accordion.setMaximumWidth(boxWidth)
			accordion.setMinimumHeight(boxHeight+20)
			accordion.setMaximumHeight(boxHeight+20)
			accordion.setVerticalScrollBarPolicy(qc.Qt.ScrollBarAlwaysOff)
			accordion.setHorizontalScrollBarPolicy(qc.Qt.ScrollBarAlwaysOff)
			self.verticalLayout_9.addWidget(accordion)
			self.accordions[groupBox] = accordion

			box.setFlat(True)
			box.setTitle('')


	def setDefaults(self):
##		self.options__imseq_use_editdir.blockSignals(True)
##		self.options__seqname_from_filename.blockSignals(True)
##
##		self.options__seqname_from_filename.setChecked(True)
##		self.options__imseq_use_editdir.setChecked(True)
##
##		self.options__imseq_use_editdir.blockSignals(False)
##		self.options__seqname_from_filename.blockSignals(False)

		# temp hack: frame overrides and shit
		boxes = ('options__offset_apply options__offset_minimum_apply '
				 'options__offset_start_on_hundred').split(' ')
		for b in boxes:
			box = getattr(self, b)
			box.blockSignals(True)
			box.setChecked(self.projectname in ('pelle2', 'rulletrappen'))
			box.blockSignals(False)


	def updateView(self, data=None, groupBy=None, sortBy=None, caller=None): # ontroller?
##		print 'updateView', caller
		data = self._getData_(data)
		self.VIEW.updateView
		super(CutListGui, self).updateView(
			data, groupBy=groupBy, sortBy=sortBy,
			fps = self.CUTLIST.fps,
			thumbdir = self.CUTLIST.get_thumb_dir())


	def getColumnOrder(self, columnOrder=None):
##		print 'columnOrder',columnOrder
		CONFIG.columns = columnOrder or self._columnOrder[:]
		if not self.CUTLIST:
			return CONFIG.columns
		all_keys = sorted(self.CUTLIST.shots[0].keys())
		CONFIG.columns.extend([k for k in all_keys if k not in CONFIG.columns])
		return CONFIG.columns


	def initSlots(self):
		cutlist_gui_stuff.SettingsPanelMixin.initSlots(self)

		self.action_Publish.triggered.connect(self.cmd_publish)
		self.action_Collect_Thumbnails.triggered.connect(self.cmd_collectThumbs)

		self.action_Export_All_Shots.triggered.connect(lambda x:self.cmd_convert(False))
		self.action_Export_Selected_Shots.triggered.connect(lambda x:self.cmd_convert(True))
##		self.action_Export_All_Shots_to_one_Movie.triggered.connect(lambda x:self.cmd_convert(False))
##		self.action_Export_Selected_as_one_Movie.triggered.connect(lambda x:self.cmd_convert(False))
##		self.action_Export_Audio_with_offsets
##		self.action_Export_Shot_Audio_separate_files


	def onRowClicked(self, index):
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
		toolBar = self.window.bottomBar = self.toolBar = qg.QToolBar(self.window)
		self.window.addToolBar(qc.Qt.BottomToolBarArea, toolBar)
		self.toolBar.setMaximumHeight(30)
		self.toolBar.setMovable(False)
		self.toolBar.setFloatable(False)

		checkBox_auto = qg.QCheckBox()
		checkBox_auto.setText('Auto Set Range')
		self.toolBar.addWidget(checkBox_auto)

		button = qg.QPushButton()
		button.setText(' Set Range to All ')
		self.toolBar.addWidget(button)


	def showAll(self):
		self.VIEW.updateView(self._data, groupBy=None, sortBy='cut_order')
		self.showAllAction.setDisabled(True)


	def addView(self, data, groupBy, dataFormat='',  **kwargs):
		super(CutListGui, self).addView(data, groupBy, dataFormat,
				                        fps = self.CUTLIST.fps,
				                        thumbdir = self.CUTLIST.get_thumb_dir(),
				                        **kwargs)
		self.gridLayout.addWidget(self.VIEW, 0, 0, 1, 1)
		return self.VIEW


##	def getStatusBarText(self): # broken
##		return 'jalla balla'
##		selected = self.VIEW.getSelectedRows()
##		if not selected:
##			return ''
##		return ''
##		rowIndex = self.VIEW.selectionModel().currentIndex()
##		row = rowIndex.row()
##		if not rowIndex.isValid():
##			return ''
##		rowData = rowIndex.internalPointer().itemData
##		column = self.VIEW.selectionModel().currentIndex().column()
##		if self.VIEW.selectionModel().currentIndex().parent().isValid():
##			key = self.COLUMNS.getColumnNames()[column]
##			data = rowData[column]
##			return ("Position: (%d,%d) - %s: %s" % (row, column, key, data))
##		else:
##			return ("Position: (%d,%d) in top level" % (row, column))


	def setWindowTitle(self, rows, filePath=''):
		where = Path(__file__.lower()).replace('\\', '/').splitstr('/qscripts/')[1].splitstr('_')[1]

		filePath = Path(filePath)
		date = filePath.exists() and filePath.created().format('%A %b %d, %Y - %H:%M') or ''

		Path.created
		self.window.setWindowTitle(
			'%(name)s: %(file)s (%(rows)s shots) - %(date)s - qCut %(version)s (%(status)s, %(where)s)' \
			% {'name': 'qCut',
			   'file':filePath.name,
			   'rows': rows,
			   'date': date,
			   'version': _init.__version__,
			   'status': _init.__status__,
			   'where': where
			   })

	def showCutsAsText(self):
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


class RvBox(object):
	def __init__(self, parent, owner=None, shots=None, audio=''):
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
		self.SHOTS = shots
		self._audio = audio

##	def getShots(self):
##		shotlist = []
##		for s in self.SHOTS:
##			shotlist.append({
##				'cut_in': s['cut_in'],
##				'cut_out': s['cut_out'],
##				'imseq': s['imseq'],
##			    'name': s['name']})
##			#shotlist[-1]['cut_out'] = shotlist[-1]['cut_in'] + 5
##		return shotlist

##	def getAudio(self):
##		if self._audio:
##			return self._audio
##		return r'N:/solan/edit/audio/sequences/%s.wav' % self._owner.getSeqName()


	def play(self, shots=None, audio=None, gaps=0, ___audio_export=False, **kwargs):
		# todo: DONT take shots, audio args - except WHICH items in playlist to play
		# only set shots, audio in init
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
		    **kwargs
		)

		self._rv.play()

		# doubleclick signal?
		time.sleep(1)
		#self._owner.button_play_all.setEnabled(True)
		#self._owner.button_play_all.setText('Play All')


##	def convert(self, shots=None):
##		shots = shots or self.SHOTS
##		errors = []
##		happy = []
##
##		self._owner.window.setDisabled(True)
##		#self.app.processEvents()
##		#self._owner.dockWidget.setDisabled(True)
####		progr = self._owner.progressBar = ProgressBarWin()
####		progr.progressbar.setMinimum(1)
####		progr.progressbar.setMaximum(len(shots))
##		import rv
##
##		tm = time.time()
##		for i, s in enumerate(shots):
##			RV = rv.Rv(
##			    INPUT = [s],
##			    AUDIO = self._audio,
##			    #overlay = {'name': s['name'], 'projectname': 'Solan Animatic 2', 'copyright': 'Qvisten/Maipo'}
##			)
##
##			try: # signal
##				self._owner.window.setStatusTip('Converting %s of %s: %s' \
##				                                % (i+1, len(shots), s['name']))
##			except:
##				pass
##
##			print '\n' + ('-'*80) + '\n'
##			print 'Converting %s of %s: %s' % (i+1, len(shots), s['name'])
##			self.app.processEvents()
##
##			result = RV.convert('n:/solan/edit/testing/%s_animatic.mov' % s['name'])
##
##			if result:
##				happy.append(RV)
##			else:
##				errors.append(RV)
##
####		progr.hide()
##		self._owner.window.setStatusTip('')
##		self._owner.window.setEnabled(True)
##		self.app.processEvents()
##
##		timestr = round(time.time()-tm, 3)
##		qg.QMessageBox.information(self._owner.window, 'Export finished',
##		                           'Exported %s shots in %s' % (len(shots), timestr),
##				                   qg.QMessageBox.Ok, qg.QMessageBox.Cancel)
##
##	def kill(self, x):
##		import rv
##		rv.kill(x)


def main(projectname='rulletrappen', demo=0, fps=25, **kwargs):
	CutListGui.launch(projectname='rulletrappen', dark='maya' not in sys.executable)


if __name__=='__main__':
	from qshot.qt.launch import launch
	launch(CutListGui, projectname='rulletrappen', dark=True)
	#main(projectname="pelle2", demo=False, run=True, sys_exit=True, dark=False)

