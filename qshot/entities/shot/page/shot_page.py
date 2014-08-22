import time
import imp
import pprint
from qshot.qt import QtCore
import qshot
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
import qshot.entities.shot.page.shot_menu as shot_menu
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)


def get_entities(filters=None, load_id=None, projectname=''):
	#_debug('')
	tm = time.time()
	import qshot.sql.model as m
	query = m.Shot.query().filter(m.Shot.projectname==projectname)\
	    .order_by(m.Shot.projectname, m.Shot.type, m.Shot.subtype, m.Shot.code)
	result = query.all()
	print 'ASSET QUERY - %s items in %s seconds' % (len(result), round(time.time()-tm, 4))
	result = [r.extract() for r in result]
	return result, load_id


class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Shot'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': shot_menu.ViewContextMenu,
	        'GridContextMenuX_module': shot_menu
	    },
	    'config': {
	        'viewLayout_box': True,
	        'viewLayout_card': True,
	        'has_toolbar': True,
	        'has_sidebar': True,
	        'has_details': False,
	        'has_subtabs': True,
	        'config overrides hello': __file__,
	        'sidebar_width': 280,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__critical = register_logger(_LOGNAME+'.Page').critical
	__signal = register_logger(_LOGNAME+'.Page.signals').warn

	def __init__(self, parent, projectname, **kwargs):
		self.__critical('%s.__init__()' % self.__class__.__name__)

		# a whole bunch of stuff that should be decrepated
		self._override_modules = {} # NOT IN USE, but it should befor project specific pages perhaps
		self.seqname = ''
		self.sequences = []
		self.step = None
		super(Page, self).__init__(parent, projectname=projectname, **kwargs)


	def _on_sidebar_filters_changed(self):
		self.__debug('')
		# Set self._is_loading to True, to avoid multiple loads. Use a timer to
		# reset this, in case something goes wrong.
		# TODO: This is used on task_sidebar AND shot_page, needs to be cleaned up a bit
		if self._is_loading:
			return
		self._is_loading = True
		def self_loading_false():
			self._is_loading = False
		QtCore.QTimer.singleShot(1000, self_loading_false)

		super(Page, self)._on_sidebar_filters_changed()
		self._is_loading = False

	def __build(): pass


	def _after_build(self):
		# GET SEQS *AFTER* BUILDING, SO THAT COMBO IS FILLED
		self.__debug('')
		self.get_sequences(self.projectname)

		# set step (move this up)
		#step = 'comp'
		# Temp hack for Martin: setting default step to comp
		#self.get_setting('step')
		# temp hack: bad default
		#if not step or step=='block':
		#step = 'comp'

		qsettings = QtCore.QSettings(*qshot.__id__)
		settings = dict((k, qsettings.value(k)) for k in qsettings.allKeys())

		page_settings = self.config_global.pages['Shot']
		page_settings = page_settings.get(self.projectname)
		#

		if page_settings:
			if self.projectname=='solan2' and page_settings['step']=='anim':
				self.set_step('animatic2')
			else:
				self.set_step(page_settings['step'])
		else:
			steps = config_tasks.get_steps3('Shot', self.projectname, playable=True)
			if steps:
				self.set_step(steps[0])


# DECREPATED
##		# set the sequence if it has been stored in settings for current project.
##		# before or after
##		# todo: override by passing seqname (ie inside Maya)
##		# todo: screw it sometimes?
##		if self.projectname:
##			seqname = self.get_setting('seqname')
##			if seqname:
##				self.__debug("Set seq to saved setting: '%s'" % seqname)
##				self.set_sequence(seqname, update_combo=True)
##			else:
##				self.__debug('No seq saved; show nothing')


	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()
		if self.toolBar:
			# decrepated seqCombo
##			self.widget.got_sequence_list.connect(
##		    self.toolBar.fill_seqlist)
##
##			self.toolBar.toolbar_sequence_selected.connect(
##			    lambda seqname: self.set_sequence(seqname, update_sidebar=True))

			self.toolBar.toolbar_step_selected.connect(self.set_step)

##			if shot_toolbar.TASKFILTERS:
##				self.toolBar.toolbar_filters_changed.connect(
##					lambda: self.load('toolbar_filters_changed'))



#		#self.sidebar.sidebar_filters_changed.connect(
#	    #    lambda: self._on_sidebar_filters_changed())
##
##		self._mixin__init_slots_after_build()
##		super(Page, self)._init_slots_after_build()

##	def _on_show_contextmenu(self, menu):
##		self.__signal('')
##		super(Page, self)._on_show_contextmenu(menu)
##		self._mixin__on_show_contextmenu(menu)

##	def on_double_clicked(self, view, index):
##		self.__signal('')
##		super(Page, self).on_double_clicked(view, index)
##		self._mixin__on_double_clicked(view, index)



##	def add_sidebar_right(self):
##		self.__debug('')
##		toolbar_module = get_page_module(self.page_type, self.projectname, 'toolbar')
##		return toolbar_module.ToolButtonBar(self.widget, DADDY=self)

	def _auto0000_lo00000ad(self):
		'''Load data unless we have *a lot* of sequences (feature film)'''
		self.__debug('')
		if not self.sidebar.boxes: # delayed load
			self.sidebar.CALLBACK_WHEN_BUILT = self._auto0000_lo00000ad
			return
		box = self.sidebar.boxes['seqlist']
		seqs = box.get_sequences()
		if len(seqs) < 15:
			box.select_all()
			self.load(_caller='_auto_load')
		elif seqs:
			if not hasattr(box.content, '_shit_has_been_selected_hack'):
				box.content.select_items([seqs[0]['code']])
			self.load(_caller='_auto_load')
##		if self.config_page['auto_load']:
##			self.load(None, _caller='_after_page_selected()')
##			self.config_page['auto_load'] = -1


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

##		# clear self.seqname, so that we don't get the same sequence as whichever
##		# was loaded in previous project
##		# todo: remember this
##		self.__debug('self.seqname = ""')
##		self.seqname = ''

##		# project hack
##		if self._built:
##			self.__debug('show stepCombo')
##			self.toolBar.stepCombo.setVisible(projectname=='pelle2')

		super(Page, self).set_projectname(projectname)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __misc(): pass


	def set_step(self, step):
		self.__debug(step)
		if not step:
			step = 'date'
		if '{' in step:
			# some srange bug that suddenly appeared 2014-05-06
			try:
				step = eval(step)
				step = step['code']
			except:
				step = 'date'
		if self.projectname in ('solan', 'hakkebakke_pilot'):
			step = 'comp'
		if not isinstance(step, basestring):
			print 'Step isnt string', step, type(step)
			step = 'date'
		#	try:
		#		step = eval(step)['code']
##		if isinstance(step, int):
##			raise TypeError('passing step as int is decrepated')
##			if self.projectname=='pelle2':
##				step = {1: 'block', 2: 'light', 3: 'comp'}[step]
##			else:
##				if step==3:
##					return
##				step = {1: 'take', 2: 'comp'}[step]

		step = str(step).lower().replace(' ','_')# just to be on the safe side

##		if not step:# and self.projectname=='pelle2':
##			# totally new bug, wtf
##			# todo: Does this still apply?
##			prinxt 'step not set'
##			step = 'comp'

		if self.toolBar:
			self.toolBar.set_step(step, blockSignals=True)

		if step==self.step:
			return

		self.step = step

		if not self.ENTITY_LIST2:
			self.__debug('no shotlist; abort')
			return

		self.GRID.reload('set_step')


	def get_info(self):
		tm = time.time()

		if not self.ENTITY_LIST2:
			return ''
		count_all = len(self.ENTITY_LIST2)
		items = self.get_selected_entities()
		count_selected = len(items)

		def sec_or_min(frames, fps=24):
			if frames > 86400:#(fps*60*60)  bug: 24fps, wont work w frames > 2 hours
				frames -= 86400
				seconds = round((frames/fps))

				import datetime as dt
				sec = dt.timedelta(seconds=seconds)
				d = dt.datetime(1,1,1) + sec
				return '1hr, %i min, %i sec' % (d.minute, d.second)
			else:
				seconds = round((frames/fps))
				if seconds > 120:
					import datetime as dt
					sec = dt.timedelta(seconds=seconds)
					d = dt.datetime(1,1,1) + sec
					return '%i min, %i sec' % (d.minute, d.second)
				return '%i sec' % seconds

		text = '%i shots' % count_all
		approx = ''
		if items and count_all!=count_selected:
			text = '%i/%s shots' % (count_selected, count_all)
			frames = 0
			for x in items:
				if x['cut_duration']:
					frames += x['cut_duration']
				else:
					approx = 'At least '
			if frames >  0:
				seconds = sec_or_min(frames)
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)

		elif self.ENTITY_LIST2:
			frames = 0
			for x in self.ENTITY_LIST2:
				if x['cut_duration']:
					frames += x['cut_duration']
				else:
					approx = 'At least '
			if frames >  0:
				seconds = sec_or_min(frames)
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)
		else:
			text = 'xxx'
		self.__debug(text)

		if CONFIG.IS_DEV:
			return str(round(time.time()-tm,2)) + 's ' + text
		else:
			return text


	def _on_hotkey_pressed(self, hotkey):
		if hotkey == 'Ctrl+E':
			import qshot.gui.thumbnail.thumbnail as thumb
			reload(thumb)
			thumb.SHOT_export_quciktime(self, self.get_selected_entities())
		if hotkey == 'Ctrl+Alt+E':
			import qshot.gui.thumbnail.thumbnail as thumb
			reload(thumb)
			print 'START thumb.SHOT_export_quciktime'
			thumb.SHOT_export_quciktime(self, self.ENTITY_LIST2)
			print 'END thumb.SHOT_export_quciktime'


	def cmd_create(self):
		if self.page_type == 'Shot':# also used by Sequence page etc
			def after_save(records):
				ids = [r.id for r in records]
				self.GRID.reload(filters=-1, force_load=ids, select_rows=ids)
			import qshot.gui.create_entities as cr
			reload(cr)
			slected_seq = self.sidebar.boxes['seqlist'].content.selected_entities()
			if len(slected_seq) != 1:
				self.show_error2('Error', 'More than one sequence selected')
				return


			gui = cr.show_dialog(self.widget, self.page_type,
				                 project = self.projectname,
				                 sequence = slected_seq[0])
			gui.after_save.connect(after_save)
		else:
			super(Page, self).cmd_create()


class DetailsPane(qshot.qt.widgets.stateful.StatefulTabWidget):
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