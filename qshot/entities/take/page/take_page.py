import time
import imp
import pprint
#from qshot.gui.pages.page_mixins import *
from qshot.qt import QtCore
import qshot
import qshot.config_tasks as config_tasks
import qshot.gui.pages.entity_page
import qshot.gui.pages.page_mixins
import qshot.entities.shot.page.shot_menu as shot_menu
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)


class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.page_mixins.PlaybackMixin):
	page_type = 'Take'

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
	        #'main_area_tabs': True,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__debug = register_logger(_LOGNAME+'Page').debug
	__critical = register_logger(_LOGNAME+'Page').critical
	__signal = register_logger(_LOGNAME+'Page.signals').warn

	def __init__(self, parent, projectname, **kwargs):
		self.__critical('%s.__init__()' % self.__class__.__name__)

		# a whole bunch of stuff that should be decrepated
		self._override_modules = {} # NOT IN USE, but it should befor project specific pages perhaps
		self.seqname = ''
		self.sequences = []
		self.step = None
		super(Page, self).__init__(parent, projectname=projectname, **kwargs)
		#  {u'solan': {u'step': 'cleanup'}, u'pelle2': {'step': 'anim'}, u'rulletrappen': {'step': 'render'}}

	def _get_module(self, projectname, what):
		#if what in self._override_modules: # NOT IN USE, but it should befor project specific pages perhaps
		#	return self._override_modules
		return qshot._get_page_module(self.page_type, projectname, what)

	def _on_sidebar_filters_changed(self):
		self.__debug('')
		if self._is_loading:
			return
		self._is_loading = True
		#seqlist = self.sidebar.boxes['seqlist']
		#seqlist.blockSignals(True)
		super(Page, self)._on_sidebar_filters_changed()
		self._is_loading = False

	def __build(): pass


	def _after_build(self):
		# GET SEQS *AFTER* BUILDING, SO THAT COMBO IS FILLED
		self.__debug('')
		self.get_sequences(self.projectname)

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


	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()
##		if self.toolBar:
##			self.toolBar.toolbar_step_selected.connect(self.set_step)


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
			box.content.select_items([seqs[0]['code']])
			self.load(_caller='_auto_load')
##		if self.config_page['auto_load']:
##			self.load(None, _caller='_after_page_selected()')
##			self.config_page['auto_load'] = -1


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __navigation():pass

	def __misc(): pass


	def set_step(self, step):
		self.__debug(step)
##		if self.projectname in ('solan', 'hakkebakke_pilot'):
##			step = 'comp'
##		if not isinstance(step, basestring):
##			print 'Status isnt string', step, type(step)
##		step = str(step).lower().replace(' ','_')# just to be on the safe side
##
##		if self.toolBar:
##			self.toolBar.set_step(step, blockSignals=True)
##
##		if step==self.step:
##			return
##
##		self.step = step
##
##		if not self.ENTITY_LIST2:
##			self.__debug('no shotlist; abort')
##			return
##
##		self.GRID.reload('set_step')


	def get_info(self):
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