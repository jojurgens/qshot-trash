import time
import imp
import pprint
from qshot.qt import QtCore, QtGui
import qshot
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
import qshot.entities.shot.page.shot_menu as shot_menu
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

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

		# a whole bunch of stuff that should be deprecated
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
		try:
			self.widget.setTabOrder(self.sidebar.SEARCH_FIELD_UGLY_HACK,
			                        self.sidebar.boxes['seqlist'].content)
			self.widget.setTabOrder(self.sidebar.boxes['seqlist'].content,
				                    self.GRID.view())
			self.widget.setTabOrder(self.GRID.view(),
				                   self.sub_tabs)
			#self.widget.setTabOrder(self.GRID.view(),
			#                        self.sidebar.SEARCH_FIELD_UGLY_HACK)
		except:
			pass

##		from random import randint
##		def recurseWidgets(topWidget):
##			try:
##				for c in topWidget.children():
##					try:
##						if isinstance(c, QtGui.QWidget):
##							if c.focusPolicy() != QtCore.Qt.NoFocus:
##								c.setFocusPolicy(QtCore.Qt.NoFocus)
##								#c.setStyleSheet('background-color:rgb(%i,%i,%i)' \
##								#	            % (randint(0,255),randint(0,255),randint(0,255)))
##					except:
##						pass
##					recurseWidgets(c)
##			except:
##				pass
##		recurseWidgets(self.widget)


	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()
		if self.toolBar:
			self.toolBar.toolbar_step_selected.connect(self.set_step)


	def _initial_load(self):
		self.__debug('')
		box = self.sidebar.boxes['seqlist']
		seqs = box.get_sequences()

		# @29393: This doesnt work with restoring previous filters if SeqList was
		# NOT selected last time and other filters were active.
		if not not hasattr(box.content, '_shit_has_been_selected_hack'):
			if len(seqs) < 15:
				box.select_all(blockSignals=True)
				self.load(_caller='_auto_load')
			elif seqs:
				if not hasattr(box.content, '_shit_has_been_selected_hack'):
					box.content.select_items([seqs[0]['code']])
				self.load(_caller='_auto_load')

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

		if self.projectname == 'hakkebakke_pilot':
			step = 'comp'

		if not isinstance(step, basestring):
			print 'Step isnt string', step, type(step)
			step = 'date'
		step = str(step).lower().replace(' ','_')# just to be on the safe side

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
		what = self.page_type.lower() + 's'
		# cheap Shot/Take page hack
		length_key = ['cut_duration', 'length_real'][self.page_type=='Take']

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

		text = '%i %s' % (count_all, what)
		approx = ''
		if items and count_all!=count_selected:
			text = '%i/%s %s' % (count_selected, count_all, what)
			frames = 0
			for x in items:
				if x[length_key]:
					frames += x[length_key]
				else:
					approx = 'At least '
			if frames >  0:
				seconds = sec_or_min(frames)
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)

		elif self.ENTITY_LIST2:
			frames = 0
			for x in self.ENTITY_LIST2:
				if x[length_key]:
					frames += x[length_key]
				else:
					approx = 'At least '
			if frames >  0:
				seconds = sec_or_min(frames)
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)
		else:
			text = 'xxx'
		self.__debug(text)

##		if CONFIG.IS_DEV:
##			return str(round(time.time()-tm,2)) + 's ' + text
		return text


	def _on_hotkey_pressed(self, hotkey):
		super(Page, self)._on_hotkey_pressed(hotkey)
		if hotkey == 'Ctrl+E':
			#import qshot.gui.thumbnail.thumbnail as thumb
			#reload(thumb)
			#thumb.SHOT_export_quciktime(self, self.get_selected_entities())
			import qshot.gui.pages.playback as playback
			reload(playback)
			def error_callback(text):
				self.show_error(text)
			playback.export_quicktime_command('Shot',
			                                  self.get_selected_entities(),
			                                  self.config_global['playback'],
			                                  error_callback)
		if hotkey == 'Ctrl+Alt+E':
			import qshot.gui.thumbnail.thumbnail as thumb
			reload(thumb)
			print 'START thumb.SHOT_export_quciktime'
			thumb.SHOT_export_quciktime(self, self.ENTITY_LIST2)
			print 'END thumb.SHOT_export_quciktime'


	def cmd_create(self):
		if self.page_type == 'Shot': # also used by Sequence page etc
			def after_save(records):
				ids = [r.id for r in records]
				self.GRID.reload(filters=qshot.NO_VALUE, force_load=ids, select_rows=ids)
			import qshot.gui.create_entities as cr
			reload(cr)
			slected_seq = self.sidebar.boxes['seqlist'].content.selected_entities()
			if len(slected_seq) != 1:
				self.show_error2('Error', 'More than one sequence loaded')
				return


			gui = cr.show_dialog(self.widget, self.page_type,
				                 project = self.projectname,
				                 sequence = slected_seq[0])
			gui.after_save.connect(after_save)
		else:
			super(Page, self).cmd_create()


	def set_task_value(self, entities, step, key, value):

		import qshot.api.task as task
		kwargs = {str(key): value}

		if self.page_type=='Shot' and step=='shoot'\
		   and value in ('apr','fin'):
			self._set_shoot_finished(value)
			return
		super(Page, self).set_task_value(entities, step, key, value)

	def __commands(): pass

	def _command_delegator(self, what, args):
		if what == 'ROTATE:180':
			import qshot.scratch
			reload(qshot.scratch)
			qshot.scratch.rotate_shots(self.get_selected_entities())
			self.GRID.reload(emit_selection_changed=True)
		elif what=='finish_shoot_command':
			self._set_shoot_finished('fin')
		elif what=='approve_shoot_command':
			self._set_shoot_finished('apr')
		else:
			super(Page, self)._command_delegator(what, args)

	def _set_shoot_finished(self, value):
		slected = self.get_selected_entities() # if not slected
		if len(slected)>1:
			what = ['approved','finished'][value=='fin']
			QtGui.QMessageBox.warning(self.widget, 'Easy there, tiger',
		                              'Can only set one shoot to %s at a time' % what,
		                              QtGui.QMessageBox.Ok)
		import qshot.programs.dragon.commands as take_commands
		if value=='apr':
			save = take_commands.ApproveShoot(slected[0],
			                                  widget=self.widget)
		elif value=='fin':
			save = take_commands.FinishShoot(slected[0],
			                                 widget=self.widget)

		if save.saved:
			self.widget.signal_command.emit('after_shoot_finished',{})
##			try:
##				# need to clear saved filters on Take tab in order to force reload to happen
##				self.sub_tabs.tabs['Take'].content.GRID._curr ent_filters = None
##			except:
##				print 'FAIL need to clear saved filters on Take ta in order to force reload to happen'
##			self.GRID.reload('after shoot fin',
##		                     busyCursor=False,
##		                     include_ids = [slected[0]['id']],
##		                     emit_selection_changed=True)
