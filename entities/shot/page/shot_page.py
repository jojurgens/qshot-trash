import imp
import pprint
#from qshot.qt import QtWebKit
from qshot.gui.pages.entitypage_seq_shot import *
import qshot.gui.pages.entitypage_seq_shot
import qshot.entities.shot.page.shot_columnconfig
import qshot.entities.shot.page.shot_sidebar
import qshot.entities.shot.page.shot_toolbar as shot_toolbar

_now = datetime.datetime.now
SIDEBAR_WIDTH = 280


class _QtContext(object):
	def __init__(self, parent=None, layout=None):
		super(_QtContext, self).__init__(parent)
		self._parent = parent
		self._parentLayout = layout
		if hasattr(self, 'setMargin'):
			self.setMargin(0)
		if hasattr(self, 'setSpacing'):
			self.setSpacing(0)
		self.setContentsMargins(0,0,0,0)

class qHBoxLayout(_QtContext, QtGui.QHBoxLayout):
	pass
class qVBoxLayout(_QtContext, QtGui.QVBoxLayout):
	pass
class qWidget(_QtContext, QtGui.QWidget):
	pass
class qTabWidget(_QtContext, QtGui.QTabWidget):
	pass
class qGroupBox(_QtContext, QtGui.QGroupBox):
	pass
class _StatefulSplitter(qshot.gui.settings.StatefulSplitter):
	def __enter__(self, *args): return self
	def __exit__(self, *args): return self

class TabWidget_menu_mixin(object):

	def _clickAreaRect( self ):
		rect = self.rect()
		return QtCore.QRect(rect.width() - 20, rect.y(), rect.width(), rect.height())

	def paintEvent( self, event):
		painter = QtGui.QPainter()
		painter.begin(self)

		self._icon = QtGui.QPixmap(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\gui\panel_menu.png")

		clickArea = self._clickAreaRect()
		painter.drawPixmap(clickArea.x(), clickArea.y()+4, self._icon)
		painter.end()

		super(self.__class__, self).paintEvent(event)

	def mouseReleaseEvent(self, event):
		if self._clickAreaRect().contains(event.pos()):
			print event.pos()
			self.showMenu(event.pos())
			event.accept()
		else:
			event.ignore()

	def showMenu(self, position):
		menu = QtGui.QMenu(self)
		menu.addAction('Move panel to right')
		menu.addAction('Tear off panel')
		menu.addSeparator()
		menu.addAction('Move Versions tab to right')
		menu.addAction('Tear off Versions tab')

		quitAction = menu.addAction("Quit")

		action = menu.exec_(self.mapToGlobal(position))
		if action == quitAction:
			QtGui.QApplication.quit()

import qshot.gui.settings
class FitteTab(qshot.gui.settings.StatefulTabWidget, TabWidget_menu_mixin):
	_name_ = 'FitteTab'
	_WIDGET_NAME = 'FitteTab'
	def __init__(self, parent=None, layout=None):
		super(FitteTab, self).__init__(parent)
		self.setContentsMargins(0,0,0,0)
		#self.setSpacing(0)


LABELS = False

class ShotPage(qshot.gui.pages.entitypage_seq_shot.SeqShotPage_Base):
	type = 'Shot'

	_classes = SeqShotPage_Base._classes.copy()
	_classes.update({
	    'ViewContextMenu': qshot.gui.menus.ViewContextMenu,
	    'ViewContextMenu_module': qshot.gui.menus
	})

	__logname = 'qshot.entities.shot.page.shot_page.ShotPage'
	__debug = loggers.register_logger(__logname).debug
	__signal = loggers.register_logger(__logname+'.signals').warn
	__critical = loggers.register_logger(__logname).critical

	def _get_module(self, projectname, what):
		if what in self._override_modules:
			return self._override_modules

		if what=='shot_sidebar':
			default_module = qshot.entities.shot.page.shot_sidebar
			project_override_dir = Path(qshot.rootdir, 'projects/%s/gui/pages/shot' % projectname)
		elif what=='shot_columnconfig':
			default_module = qshot.entities.shot.page.shot_columnconfig
			project_override_dir = Path(qshot.rootdir, 'projects/%s/gui/pages/shot' % projectname)
		else:
			raise NotImplementedError(what)

		if Path(project_override_dir, what + '.py').exists():
			modules = imp.find_module(what, [project_override_dir])
			override_module = imp.load_module(what, *modules)
			return override_module

		return default_module



	def __init__(self, parent, projectname, **kwargs):
		self.__critical('%s.__init__()' % self.__class__.__name__)
		self._override_modules = {}

		columnconfig_module = self._get_module(projectname, 'shot_columnconfig')
		self._column_config = columnconfig_module.ShotColumns(projectname)

		self.SHOTLIST = None
		self.seqname = ''
		self.step = 'comp'
		self.sequences = []
		self.playback_source = 'server' # decrepate
		self.current_filters = []
##		if CONFIG.QUBE_GROUPSHIT:
##			self._qube_fetched = False
		super(ShotPage, self).__init__(parent, projectname, **kwargs)

	def __build(): pass

	def add_subtabs(self):
##		self.subtabs_splitter = qshot.gui.settings.StatefulSplitter(
##                self.widget, self.widget._WIDGET_NAME+'/splitter')
##		#self.splitter.setSizes([220, 330])
##		self.subtabs_splitter.setOrientation(QtCore.Qt.Vertical)
##		self.subtabs_splitter.setSizes([100, 330])
##		#self.layout_center.addWidget(self.splitter)
##
##		frame = QtGui.QFrame()
##		frame.setLayout(self.view_mainLayout)
##		#self.layout_center.addWidget(frame)
##		self.splitter.addWidget(frame)

		import qshot.gui.pages.entity_tabs as entity_tabs
		self.sub_tabs = entity_tabs.EntityTabWidget(self.widget,
                self.projectname, self._app_id, self.globalGridConfig)

		#self.splitter.addWidget(self.sub_tabs)
		return self.sub_tabs


##	def build(self):
##
##		self.__critical('BUILD %sPage' % self.type)
##		self.main_layoutX = QtGui.QHBoxLayout(self.widget)
##		#self.main_layoutX.addWidget(QtGui.QLabel('main_layoutX'))
##		self.main_layoutX.setContentsMargins(0, 0, 10, 0) # ltrb
##		self.main_layoutX.setSpacing(0)
##
##		self._add_view()
##		subtabs_splitter = self.add_subtabs()
##		self.toolBar = self._set_toolbar()
##		self.sidebar = self.add_funky_sidebar()
##		self.sidebar_right = self.add_sidebar_right()
####
##		self.page_layout = ShotPageLayout(self.widget, self._widget_name,
##		                                  self.sidebar, self.sidebar_right)
##		self.main_layoutX.addWidget(self.page_layout)
##		#                                  view_controller=self.CONTROLLER)
####		self.parent_layout_YEAJ = QtGui.QHBoxLayout(self.widget)
####		self.parent_layout_YEAJ.addWidget(QtGui.QPushButton('kdkdkdk'))
####		self.parent_layout_YEAJ.addLayout(self.page_layout.main_layoutX)
####		#self.widget.setLayout(self.page_layout.main_layoutX)
##
##
##
##		self.page_layout._sidebar_layout.addWidget(
##		    self.sidebar)
##		#frame = QtGui.QFrame(self.widget)
##		#frame.setStyleSheet('background-color=blue')
##		self.page_layout._view_mainLayout = self.CONTROLLER.views.setupLayout(self.page_layout)
##
##		center_top = self.page_layout._splitter_center__top_frame
##		center_top.addWidget(self.toolBar)
##		center_top.addLayout(self.page_layout._view_mainLayout)
##
##		center_bottom = self.page_layout._splitter_center__bottom_frame
##		center_bottom.addWidget(subtabs_splitter)
##
##		self.page_layout._layout_left.insertWidget(2, self.sidebar_right)
##
##		self.details_pane = DetailsPane(self.widget)
##		self.page_layout._splitter_mainx.addWidget(self.details_pane)
##
##		#self.page_layout.main_layoutX.addWidget(frame)
##		#self.main_layout = self.page_layout.main_layoutX
##
##		#self.page_layout.self._splitter_center.addWidget(frame)
##
##		self._init_slots_after_build()
##		self._init_threads(self.main_layoutX)
##		self._after_build() # this must be last
##
##		self._built = True




	def _after_build(self):
		# GET SEQS *AFTER* BUILDING, SO THAT COMBO IS FILLED
		self.__debug('')
		print "_AFTER BUILD< NO AFTER SHOW!!!'"
		self.get_sequences(self.projectname)

		# set step (move this up)
		step = self.get_setting('step')
		self.set_step(step)

		# set the sequence if it has been stored in settings for current project.
		# before or after
		# todo: override by passing seqname (ie inside Maya)
		# todo: screw it sometimes?
		if self.projectname:
			seqname = self.get_setting('seqname')
			if seqname:
				self.__debug("Set seq to saved setting: '%s'" % seqname)
				self.set_sequence(seqname, update_combo=True)
			else:
				self.__debug('No seq saved; show nothing')

		super(ShotPage, self)._after_build()



	def _init_slots_after_build(self):
		self.__debug('')

		self.__signal('connect got_sequence_list > fill_seqlist')
		if hasattr(self, 'toolBar'):
			self.widget.got_sequence_list.connect(
		    self.toolBar.fill_seqlist)

			self.toolBar.toolbar_sequence_selected.connect(
			    lambda seqname: self.set_sequence(seqname, update_sidebar=True))

			self.toolBar.toolbar_step_selected.connect(self.set_step)

			if shot_toolbar.TASKFILTERS:
				self.toolBar.toolbar_filters_changed.connect(
					lambda: self.load('toolbar_filters_changed'))

		if hasattr(self, 'sidebar'):
			self.widget.got_sequence_list.connect(
		    self.sidebar.fill_seqlist)

			self.sidebar.sidebar_filters_changed.connect(
				lambda: self._on_sidebar_filters_changed())

		super(ShotPage, self)._init_slots_after_build()



	def _set_toolbar(self, width=None, height=None):
		self.__debug('')
		steps = qshot.config_tasks.get_steps('Shot', self.projectname)
		tb = shot_toolbar.ShotToolbar(self.widget, self,
		                              height = height,
		                              ENTITY_TYPE = self.type,
		                              PROJECTNAME = self.projectname,
		                              STEPS = steps,
		                              APP_ID = self._app_id,
		                              DADDY = self,
		                              view_controller = self.CONTROLLER) # todo: self.classes
		return tb

	def add_sidebar_right(self):
		self.__debug('')
		return shot_toolbar.ToolButtonBar(self.widget, DADDY=self)


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __navigation():pass


	def set_projectname(self, projectname):
		self.__debug('')
		projectname = str(projectname) # sip
		if 'projectname' in vars(self) and projectname==self.projectname:
			self.__debug('abort set_projectname - nothing to do')
			return

		# get the list of sequences. This will emit the got_sequence_list signal,
		# which fills the toolbar Sequence combo
		self.__debug('fill seq combo')
		self.get_sequences(projectname)

		# clear self.seqname, so that we don't get the same sequence as whichever
		# was loaded in previous project
		# todo: remember this
		self.__debug('self.seqname = ""')
		self.seqname = ''

		# project hack
		if self._built:
			self.__debug('show stepCombo')
			self.toolBar.stepCombo.setVisible(projectname=='pelle2')

		super(ShotPage, self).set_projectname(projectname)


	def set_sequence(self, seqname, update_combo=False, update_sidebar=None):
		'''Triggered when the sequence combo or sidebar.SeqList is changed.
		Can also be called manually. Sets the corresponding seqname in the combo
		and/or SeqList, then calls self.load().'''
		self.__debug('')
		seqname = str(seqname)

		if seqname==self.seqname:
			self.__debug('skip set_sequence - already set')
			return

		self.seqname = seqname

		self.sidebar.box_seqlist.content.blockSignals(True)
		self.toolBar.seqCombo.blockSignals(True)

##		if update_combo:
##			self.toolBar.set_seqname(seqname, blockSignals=True)
##			self.cockBlock = False
##
##		if update_sidebar:
##			self.sidebar.set_seqnames([seqname], blockSignals=True)

		if seqname=='':
			self.clear()
		else:
			self.load('set_sequence')

		self.sidebar.box_seqlist.content.blockSignals(False)
		self.toolBar.seqCombo.blockSignals(False)

		self.sub_tabs.load(None, self.projectname, seqname, what='seqdir')


	def set_sequence_prev(self):
		self.__debug('')
		for i, q in enumerate(self.sequences):
			if q==self.seqname and i != 0:
				print('set sequence %i: %s' % ((i-1), self.sequences[i-1]))
				self.set_sequence(self.sequences[i-1],
				                  update_combo=True, update_sidebar=True)
				break


	def set_sequence_next(self):
		self.__debug('')
		for i, q in enumerate(self.sequences):
			if q==self.seqname and i != len(self.sequences):
				print('set sequence %i: %s' % ((i+1), self.sequences[i+1]))
				self.set_sequence(self.sequences[i+1],
				                  update_combo=True, update_sidebar=True)
				break


	def _set_seq_combo_focus(self):
		self.__debug('')
		self.toolBar.seqCombo.combo.setFocus(Qt.ActiveWindowFocusReason)


	def switch_to(self, what):
		self.__debug('')
		shotnames = [s.code for s in self.get_selected_entities()]
		self.widget.switch_to.emit(what, shotnames)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __data():pass


##	def get_filters(self):
##		filters = {'seqname': self.seqname}
##		taskfilters = self.toolBar.taskfilters
##
##		for step in qshot.config_tasks.get_steps('Shot', self.projectname):
##			if step not in taskfilters.things:
##				continue
##			filters[step+'_artist'] = \
##		        taskfilters.things[step]['artist_combo'].get_value(shortname=False)
##
##			filters[step+'_status'] = \
##		        taskfilters.things[step]['status_combo'].get_valuex(code=True)
##
##		filters['comments'] = unicode(taskfilters.comments.text())
##
##		if hasattr(self.toolBar, 'elements'):
##			filters['elements'] = self.toolBar.elements.get_value()
##		if hasattr(self.toolBar.taskfilters, 'comments_editorial'):
##			filters['comments_editorial'] = self.toolBar.taskfilters.comments_editorial.isChecked()
##
##		return filters
##
##
	def _on_sidebar_filters_changed(self):
		self.__signal('')
		if not self.sidebar.has_filters():
			self.views().clear()
			self.set_sequence('', update_combo=True, update_sidebar=False)
		else:
			filters = self.sidebar.get_filters()
			if len(filters['seqnames'])==1:
				self.set_sequence(filters['seqnames'][0], update_combo=True,
					              update_sidebar=False)
			else:
				self.set_sequence('', update_combo=True, update_sidebar=False)
			self.load('_on_sidebar_filters_changed', filters)


##	def loadTHREADED(self, _caller, filters=None, clear=True, inject=None, maintain_selection=True):
##		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
##		if isinstance(filters, bool):
##			raise TypeError('filters shouldn't be bool')
##
##		# --- debug timing -----------------------------------------------------
##		if CONFIG.debug['print_load_time']:
##			print 'H28A %s - %s.load() - caller: %s' % (_now().strftime('%S:%f'),
##		                                            self.__class__.__name__, _caller)
##		tm = time.time()
##		CONFIG.debug['load_time_total'] = tm
##		# ----------------------------------------------------------------------
##
##		filters = filters or self.sidebar.get_filters()
##
##
##		self._before_load(clear=clear, maintain_selection=maintain_selection)
##
##		args = dict(
##		    entity_type = 'Shot',
##		    projectname = self.projectname,
##		    db_filters = filters,
##		    #seqname = self.seqname,
##		    step = self.step,
##		    datasource = 'sql',
##		    playback_source = self.playback_source,
##		    FUCK_YEAH = False,
##		    get_image_sequence = not CONFIG.IMSEQ_THREAD, # don't get right away; use thread > MOVE THREAD TO SHOTLIST?
##		    get_thumbnails = not self._use_thumbnailthread(),
##		    beta = self._beta
##	    )
##		from copy import deepcopy
##		args = deepcopy(args)
##
####		for t in self.threads.load_entities['threads'].values():
####			if t is not None and t.entity_type=='Shot':
####				t.DIE = True
##
##		self.threads.stop_thread('load_entities')
##
##		self.data().DIE = True
##		self.model().DIE = True
##		self.CONTROLLER.DIE = True
##
##		thread = self.threads.run_thread('load_entities', **args)
##		# this is emitted for each imseq found
##		thread.got_entity_list.connect(self._on_data_loaded)


	def load(self, _caller, filters=None, clear=True, force=False, inject=None, maintain_selection=True):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
		if isinstance(filters, bool):
			raise TypeError('filters shouldn\'t be bool')

		# --- debug timing -----------------------------------------------------
		if CONFIG.debug['print_load_time']:
			print 'H28A %s - %s.load() - caller: %s' % (_now().strftime('%S:%f'),
		                                            self.__class__.__name__, _caller)
		tm = time.time()
		CONFIG.debug['load_time_total'] = tm
		# ----------------------------------------------------------------------

		filters = filters or self.sidebar.get_filters()

		if filters == self.current_filters and not force:
			print '\n\nSAME SHIT\n\n'
			return
		self.current_filters = filters

		self.widget.set_url.emit(filters)

		self._before_load(clear=False, maintain_selection=maintain_selection)
		self.view().setDisabled(True)

		args = dict(
	          projectname = self.projectname,
	          db_filters = filters,
	          #seqname = self.seqname,
	          step = self.step,
	          datasource = 'sql',
	          playback_source = self.playback_source,
	          FUCK_YEAH = False,
	          get_image_sequence = not CONFIG.IMSEQ_THREAD, # don't get right away; use thread > MOVE THREAD TO SHOTLIST?
	          get_thumbnails = False,#not self._use_thumbnailthread(),
	          beta = self._beta
	    )
		args['_object_id'] = id(args)
		self._load_object_id = id(args)

		# todo: load exception handling everywhere
		entity_list = self._load_entitylist('Shot', **args)

		if inject:
			def inject_stuff(entity_list, inject):
				shots_by_id = dict((s.id, s) for s in entity_list)
				for id, data in inject.items():
					if id in shots_by_id:
						shots_by_id[id].data.update(data)

				return entity_list

			inject_stuff(entity_list, inject)

		print('H28A %s - load done: %s sec' % (_now().strftime('%S:%f'),
		                                       round(time.time()-tm,4)))

		self._on_data_loaded(entity_list)


	def  _on_data_loaded(self, entitylist=None, **kwargs):
		self.__critical('%s._on_data_loaded() - %s entities' % (self.__class__.__name__, len(entitylist)))

		# It is very important that EntityPage._on_data_loaded is called
		# by subclass versions of this method, as we need to hook up signals
		# from the model and shit.
		# TODO: Reuse model
		self.__debug('')

		if entitylist._object_id != self._load_object_id:
			# breakpoint here. don't know if this is still needed
			return
		self.view().setEnabled(True)

##		if CONFIG.QUBE_GROUPSHIT:
##			if self.model().modelGroupBy=='qube':
##				qube_jobs = self.fetch_qube_data()
##				self._on_qubeinfo_loaded(entitylist, qube_jobs, lazy=True)

		super(ShotPage, self)._on_data_loaded(entitylist, **kwargs)

		self.__debug('')

		if self.projectname=='pelle2':
			shotdir = Path('N:/pelle2/footage/%s/anim' % self.seqname)
			# todo: signal this
			self.sidebar_right.maya_scenes_menu.set_scenes(shotdir, [])

##		if CONFIG.QUBE_GROUPSHIT:
##			if not self.model().modelGroupBy=='qube':
##				qube_jobs = self._run_qube_thread()
##		else:
		self._run_imseq_thread()
		self._run_qube_thread()


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __qube(): pass

	def _run_qube_thread(self, lazy=True):
		if not CONFIG.RUN_QUBE_THREAD:
			return
		thread = self.threads.run_qube_query(self.seqname)
		thread.data_loaded.connect(lambda jobs:self._on_qubeinfo_loaded(None, jobs, lazy))


##	if CONFIG.QUBE_GROUPSHIT:
##		def fetch_qube_data(self):
##			self.__debug('')
##			import qshot.gui.datatypes
##			jobs = qshot.gui.datatypes.pelle_render_info(self.seqname)
##			return jobs
##
##		def _on_qubeinfo_loaded(self, entitylist, jobs, lazy=True):
##			entitylist = entitylist or self.SHOTLIST
##			for ent in entitylist:
##				code = ent.name
##				ent.qube = jobs.get(code, '')
##
##			if lazy:
##				for row in self.data():
##					code = row['name']['value']
##					# inject row.inject('qube', jobs[code]
##					celldata = self.data().set_qube(jobs.get(code))
##					row['qube'].update(celldata)
##				self._emit_layoutChanged()
##	else:
	def _on_qubeinfo_loaded(self, nada, jobs, fuck_off):
		for row in self.data():
			code = row['_SOURCE_DATA']['code']
			qube_info = jobs.get(code, '')

			if not qube_info:
				continue

			if 'qube' not in row:
				continue

			# INJECT
			row['_SOURCE_DATA']['qube'] = qube_info['info']

			for k in ('value', 'value_display', 'value_edit', 'value_sort'):
				row['qube'][k] = qube_info['info']
			row['qube']['tooltip'] = qube_info['tooltip']

			row['_SOURCE_DATA']['qube'] = qube_info['info']

			colors = {
		        'complete': (50,50,100),
		        'blocked': (100,100,40),
		        'failed': (100,50,50),
		        'killed': (75, 60, 40),
		        'running': (122,122,29),
		    }
			status = qube_info['info'].split('\n')[0].split(' ')[-1]

			color = colors.get(status, (123,123,123))
			qcolor = QtGui.QBrush(QtGui.QColor(*color))

			row['qube']['bgcolor_config'] = color
			row['qube']['backgroundColor'] = ([qcolor,qcolor],[qcolor,qcolor])

		self.model().layoutChanged.emit()

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __threads(): pass

	def _run_imseq_thread(self):
		if not CONFIG.RUN_IMSEQ_THREAD:
			return
		if not self.SHOTLIST:
			return
		if not self.step:
			raise ValueError('Pipeline step not set')

		args = dict(parent = None,
		            projectname = self.projectname,
		            step = self.step,
		            shotdata = self.SHOTLIST.extract(deepcopy=True))
		#def __init__(self, parent, projectname, step, shotdata, projectpaths=None):

		thread = self.run_thread(threads.ImseqThread, **args)

		# this is emitted for each imseq found
		thread.thread_found_imseq.connect(self._on_found_imseq)
		#thread.versions_found.connect(self._on_finished_imseq)

		# just some debug stuff
		self.widget.set_debug_text.emit('Running imseq thread %s' % id(thread))
		QtGui.QApplication.processEvents

		thread.thread_finished_YEAH.connect(self._on_finished_imseq_thread)

	def _on_finished_imseq_thread(self, versions):
		#print('Finished imseq thread')# %s' % id(thread))
		#self.widget.set_debug_text.emit('Finished imseq thread')# %s' % id(thread))
		QtGui.QApplication.processEvents()
		#self._emit_layoutChanged()

	def run_thread(self, class_, **args):
		thread = self.threads.run_thread(class_, **args)
		self.sidebar_right.spinner.on_thread_started(self.threads)
		return thread

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

##	def __view_slots():pass

##	def _on_selection_changed(self, rows):
####		sourcedata = []
####		for r in rows:
####			versions = r.sourcedata['versions']
####			for v in versions:
####				v.__SHOTNAME__X__ = r.sourcedata['code']
####				sourcedata.append(v)
##
##		self.sub_tabs.load([r.sourcedata for r in rows])

	def __misc(): pass


	def get_info(self, items=None):
		if not self.SHOTLIST:
			return ''
		count_all = len(self.SHOTLIST)
		items = items or []
		count_selected = len(items)

		text = '%i shots' % count_all
		if items and count_all!=count_selected:
			text = '%i/%s shots' % (count_selected, count_all)
			frames = [x.sourcedata['cut_duration'] for x in items]
			if frames==['']:
				self.__debug('FRAMES FUCKING BUG')
			elif not any([f in('', None) for f in frames]):
				frames = sum(frames)
				text += ' - %i frames' % frames
				text += ' / %s seconds' % round((frames/24))
		elif self.SHOTLIST:
			if all([s.get('cut_duration') not in('', None) for s in self.SHOTLIST]):
				try:
					frames = [s.duration for s in self.SHOTLIST]
					frames = sum(frames)
					text += ' - %i frames' % frames
					text += ' / %s seconds' % round((frames/24))
				except:
					pass
		else:
			text = ''
		if self.seqname:
			text = self.seqname + ' - ' + text
		self.__debug(text)
		return text


	def get_sequences(self, projectname, emit=True):
		'''Returns list of sequence names for current project.'''
		# Note: we end up here in a rather roundabout weay. Check the trace

		if not projectname:
			self.__debug('get_sequences > no projectname')
			return
		self.__debug('')

		import qshot.reader2
		self.sequences = qshot.reader2.get_seqnames(projectname, title=True, caller='Shotpage.get_sequences')

		if emit:
			self.__signal("ShotPage.get_sequences > emit got_sequences([%s])" \
			              % len(self.sequences))
			self.widget.got_sequence_list.emit(self.sequences)

		return self.sequences

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __settings(): pass

##	def settings_save(self):
##		if QtCore.PYSIDE:
##			return
##		settings = self._view_Qsettings()
##		#try:
##		if self.seqname and self.projectname:
##			prefix = self.type+':seqname:'+self.projectname
##			settings.setValue(prefix, self.seqname)
##			# PYSIDE self.__debug("    %s: '%s'" % (prefix , QtCore.toString(settings.value(prefix, ''))))
##			self.__debug("    %s: '%s'" % (prefix , settings.value(prefix, '')))
##		self.CONTROLLER.settingsSave()
##		super(ShotPage,self).settings_save()


##class LoadShots_db(object):
##
##	#found_records = pyqtSignal(list)
##	__logname = 'qgui.entitypage_seq_shot.LoadShots_db'
##	__debug = loggers.register_logger(__logname).debug
##	__signal = loggers.register_logger(__logname+'.signals').warn
##
##	def __init__(self, **kwargs):
##		self.__debug('')
##		self.__dict__.update(kwargs)
##
##
##	def load(self, seqname):
##		self.__critical("%s.load('%s')" % (self.__class__.__name__, seqname))
##
##		args = dict(
##	              projectname = self.projectname,
##	              seqname = self.seqname,
##	              step = self.step,
##	              datasource = 'sql',
##	              playback_source = self.playback_source,
##	              FUCK_YEAH = self.FUCK_YEAH,
##	              get_image_sequence = not(CONFIG.IMSEQ_THREAD), # don't get right away; use thread > MOVE THREAD TO SHOTLIST?
##	              get_thumbnails = not self._use_thumbnailthread(),
##		          beta = self.beta
##	    )
##		shotlist = qshot.shotlist.ShotList(**args)
##
##		self.entity_list = shotlist




##class ShotSubTabs(qshot.gui.settings.StatefulSplitter):
##	def __init__(self, parent, view_parent, layout_center, projectname, _app_id, globalGridConfig):
##		super(ShotSubTabs, self).__init__(parent)
##		#self.splitter = qshot.gui.settings.StatefulSplitter(
##		#    self.widget, self.widget._WIDGET_NAME+'/subtabs_splitter')
##		#self.splitter.setSizes([220, 330])
##
##		frame = QtGui.QFrame()
##		frame.setLayout(view_parent)
##		layout_center.addWidget(frame)
##		self.splitter.addWidget(frame)
##
##		import qshot.gui.pages.entity_tabs as entity_tabs
##		self.sub_tabs = entity_tabs.EntityTabWidget(
##            self.widget, self._widget_name+'/sub_tabs',
##            self.projectname, self._app_id, self.globalGridConfig)




class WEBTEST(EntityPage):
	def build(self):
		from PyQt4 import QtWebKit

		#super(WEBTEST,self).__init__(parent)
		#self.widget = self
		#self.setUrl(QtCore.QUrl('http://www.mrdoob.com/#/137/voxels_liquid'))
		layout = QtGui.QVBoxLayout(self.widget)
		self.widget.setLayout(layout)
		self.webview = QtWebKit.QWebView(self.widget)
		layout.addWidget(self.webview)
		self.load('build')

	def load(self, caller):
		if Path('S:/pipeline/').exists():
			self.webview.setUrl(QtCore.QUrl('file:///S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/web/solan_takes_example.htm'))
		else:
			self.webview.setUrl(QtCore.QUrl('file:///C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/web/solan_takes_example.htm'))


	def get_info(self, *x):
		return ''



##class ShotPageLayout(object):
##	def __init__(self, parent, view_controller):
##		self.parent = parent
##		self.view_controller = view_controller
##
##		self.main_layoutX = qHBoxLayout(parent.widget)
##from qshot.gui.widgets import RotatedLabel
##
##
###	def add_main_tabs(self):
##
##
####		self.toolBar = self.parent._set_toolbar()
####		if self.toolBar:
####			self.toolBar.setContentsMargins(0,7,0,0) # ltrb
####			self.view_mainLayout.insertWidget(0, self.toolBar)
####		frame.setLayout(self.view_mainLayout)


class DetailsPane(qshot.gui.settings.StatefulTabWidget):
	_name_ = 'DetailsPane'
	_WIDGET_NAME = 'DetailsPane'

	def __init__(self, parent):
		super(DetailsPane, self).__init__(parent)
		self.setTabPosition(QtGui.QTabWidget.East)
		self.setDocumentMode(True)
		self.setContentsMargins(10,7,0,0) # ltrb

		from qshot.qt import QtWebKit
		self.webview = QtWebKit.QWebView(self)
##		self.webview.setUrl(QtCore.QUrl(
##		        ('https://electricputty.shotgunstudio.com/page/4908')))

		if Path('C:/Users/joju/SkyDrive/').exists():
			self.webview.setUrl(QtCore.QUrl(
		        ('file:///C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/'
			     'qscripts/packages/qshot/web/notes.html')))
		else:
			self.webview.setUrl(QtCore.QUrl(
		        ('file:///C:/Users/joju/SkyDrive/pipeline/qscripts/'
		         'qscripts_jj2/qscripts/packages/qshot/web/notes.html')))

		self.addTab(self.webview, 'Notes')
		self.addTab(QtGui.QWidget(), 'Version Info')
		self.addTab(QtGui.QWidget(), 'File Info')
