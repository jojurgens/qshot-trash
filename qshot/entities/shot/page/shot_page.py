import time
import imp
import pprint

import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
import qshot.entities.shot.page.shot_menu as shot_menu

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)

class Page(qshot.gui.pages.entity_page.EntityPage2,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Shot'
	_refactor_page_constructor = True

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': shot_menu.ViewContextMenu,
	        'GridContextMenuX_module': shot_menu
	    },
	    'pageConfig2017': {
	        'sidebar_width': 300
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'seqname'
	    }
	}
	__log = _loggers.register_logger(_LOGNAME+'.EntityPage2')

	def __init__(self, *args, **kwargs):
		self.__log.info('%s.__init__()' % self.__class__.__name__)
		self.step = None
		self.pageType = self.page_type
		super(Page, self).__init__(*args, **kwargs)


	def __build(): pass

	def _afterBuild(self):
		# GET SEQS *AFTER* BUILDING, SO THAT COMBO IS FILLED
		self.__log.debug('')
		super(Page, self)._afterBuild()

		page_settings = self.config_global.savedQsettings\
		    ['pages']['Shot'].get(self.projectname)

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
		if self.toolBar:
			self.toolBar.toolbar_step_selected.connect(self.set_step)
	#---------------------------------------------------------------------------

	def __misc(): pass


	def set_step(self, step):
		self.__log.debug(step)
		if not step:
			step = 'date'
		if '{' in step:
			# some srange bug that suddenly appeared 2014-05-06
			try:
				step = eval(step)
				step = step['code']
			except:
				step = 'date'

##		if step=='date' and self.projectname=='hakkebakke':
##			msg = ("Don't use 'date' as playback step on Hakkebakke.\nOnly 'step' can be trusted for "
##			       "anything rendered before September 13")
##			QtGui.QMessageBox.information(self.widget, 'Warning', msg, QtGui.QMessageBox.Ok)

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
			self.__log.debug('no shotlist; abort')
			return

		self.pageGrid.LOADER.reload17('set_step')


	def getInfoText(self, selectedRowsData, length_key=''):
		if not selectedRowsData:
			return ''
		if not length_key:
			# cheap Shot/Take page hack
			length_key = ['cut_duration', 'length_real'][self.page_type=='Take']
		if self.page_type=='Shot':
			# New style shot info with subshot support
			import qshot.entities.shot.page.shot_sidebar_scratch as scr
			return scr.getInfoText(self, selectedRowsData, length_key)
		else:
			# Old style info
			tm = time.time()
			what = self.page_type.lower() + 's'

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
			if self.pageType=='Shot':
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
			self.__log.debug(text)

			if CONFIG.IS_DEV:
				return str(round(time.time()-tm,2)) + 's ' + text
			return text

	def _on_hotkey_pressed(self, hotkey):
		if hotkey == 'Ctrl+E':
			self._command_delegator('export_selected_mov', {})
		if hotkey in ('Ctrl+Left', 'Ctrl+Right') and self.detailsTabActive():
			self.detailsTab()._on_hotkey_pressed(hotkey)
		else:
			super(Page, self)._on_hotkey_pressed(hotkey)
##				import qshot.entities.shot.shot_commands as sc
##				gui = sc.exportMovieWindow(self.ENTITY_LIST2, self)
##				#import weakref
##				#gui = weakref.proxy(gui)
##				w = self.widget.topLevelWidget()
##				w.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT['exportMovieWindow'].append(gui)


	def cmd_create(self):
		if self.page_type == 'Shot': # also used by Sequence page etc
			def after_save(records):
				ids = [r.id for r in records]
				self.reloadGridFromPage('cmd_create', filters=qshot.NO_VALUE,
				                        force_load=ids, select_rows=ids)
			import qshot.gui.create_entities as cr

			slected_seq = self.sidebar.boxes['seqlist'].content.selectedEntities()
			if len(slected_seq) == 0:
				self.show_error('No sequence selected')
				return
			if len(slected_seq) > 1:
				self.showAppMessage('error','','More than one sequence loaded')
				return
			gui = cr.show_dialog(self.widget, self.app18, self.page_type,
				                 project = self.projectname,
				                 sequence = slected_seq[0])
			gui.after_save.connect(after_save)
		else:
			super(Page, self).cmd_create()


	def set_task_value(self, args):
		if self.page_type=='Shot' and args['step']=='shoot'\
		   and args['value'] in ('apr','fin'):
			self._set_shoot_finished(args['value'])
			return
		super(Page, self).set_task_value(args)

	def __commands(): pass

	def _command_delegator(self, what, args):
		if what == 'ROTATE:180':
			import qshot.entities.shot.shot_commands as shtcmd

			shtcmd.rotate_shots(self.get_selected_entities())
			self.reloadGridFromPage('ROTATE:180', emit_selection_changed=True)

		elif what=='finish_shoot_command':
			self._set_shoot_finished('fin')

		elif what=='approve_shoot_command':
			self._set_shoot_finished('apr')

		elif what in ('export_selected_mov', 'export_all_mov'):
			if what == 'export_all_mov':
				entities = self.ENTITY_LIST2
			else:
				entities = self.selectedEntities()
			super(Page, self)._command_delegator('export_movies',
			                                     {'entities': entities})

##			import qshot.entities.shot.page.shot_actions as shot_actions
##			shot_actions.showExportMovieWindow2016(self, what)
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
			def errorcallback(*x, **xx):
				self.widget.signal_command.emit('after_shoot_finished',{})
			save = take_commands.FinishShoot(slected[0],
			                                 widget=self.widget,
			                                 error_callback=errorcallback)

		if save.saved:
			self.widget.signal_command.emit('after_shoot_finished',{})
##			try:
##				# need to clear saved filters on Take tab in order to force reload to happen
##				self.sub_tabs.tabs['Take'].content.pageGrid._curr ent_filters = None
##			except:
##				print 'FAIL need to clear saved filters on Take ta in order to force reload to happen'
##			self.reloadGridFromPage('after shoot fin',
##		                             busyCursor=False,
##		                             include _ids = [slected[0]['id']],
##		                             emit_selection_changed=True)


# Special page for embedding in other guis, or showing in a popup.
# Only has main grid and toolbar, while sidebar, navbar and subtabs aren't built
##class EmbeddedPage_LoadManager(qshot.gui.pages.entity_page.LoadManager):
##	def megaLoad(self, *args, **kwargs):
##		super(EmbeddedPage_LoadManager, self).megaLoad(*args, **kwargs)
##	def load(self, *args, **kwargs):
##		super(EmbeddedPage_LoadManager, self).load(*args, **kwargs)
##
##class EmbeddedPage(Page):
##	"""Special page for embedding in other guis, or showing in a popup.
##	Only has main grid and toolbar, while sidebar, navbar and subtabs aren't built"""
##
##	_loadManagerClass = EmbeddedPage_LoadManager
##
##	def get_info(self, length_key=''):
##		return ''
##
##	def bu ild(self):
##		self.GUI = self._guiClass(self)
##		self.GUI.buildGui()
##		self.GR___ID = self.GUI.guiGrid
##		self.CO___NTROLLER = self.guiGrid
##		self.to___olBar = self.GUI.toolBar
##		self.su___b_tabs = None #self.GUI.sub_tabs
##		self.si___debar = None #self.GUI.sidebar
##		self.de___tails = None #self.GUI.details
##		self.pa___nels = None #self.GUI.panels
##		self._i___nit_slots_after_build()
##		self._a___fterBuild()
##		self._i___nternal['built'] = True
##
##	def _after_grid_selection_changed_DATA(self, view, rows):
##		#if self.config_page['main_area_tabs_for_fucks_sake']:
##		#	raise Exception('main_area_tabs_for_fucks_sake')
##		import qshot.sm.gui.shotform_scratch as details_scratch
##		details_scratch._after_grid_selection_changed(self, view, rows)
##
##if __name__=='__main__':
##	qapp = QtGui.QApplication([])
##	widget = EmbeddedPage(None, 'odd')
##	widget.show()
##	qapp.exec_()
