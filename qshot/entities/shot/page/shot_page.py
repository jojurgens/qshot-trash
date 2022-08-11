import time
from warnings import warn

import qshot
from qshot import Path
from qshot import constants as c
from qshot.lib.qdebug import widgets as qdebug_widgets
import qshot.config as CONFIG
import qshot.config.tasks as config_tasks
import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
import qshot.entities.shot.page.shot_menu as shot_menu

from qshot import loggers
from qshot.qsix import basestring


class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Shot'

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: shot_menu.ViewContextMenu
	    },
	    'pageConfig2017': {
	        'sidebar_width': 300
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'seqname'
	    }
	}
	_log = loggers.getLogger(__name__+'.ShotPage')

	def __init__(self, *args, **kwargs):
		self._log.info('Init %s page' % self.page_type)
		self.step = None
		self.pageType = self.page_type
		super(Page, self).__init__(*args, **kwargs)

	def __build(self): pass

	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()
		if self.toolBar:
			self.toolBar.toolbar_step_selected.connect(self.set_step)

	def _afterBuild(self):
		# GET SEQS *AFTER* BUILDING, SO THAT COMBO IS FILLED
		self._log.debug('')
		super(Page, self)._afterBuild()

		page_settings = self.config_global.savedQsettings\
		    ['pages']['Shot'].get(self.projectname)
		if not page_settings:
			self._log.warn('Page has no saved settings')
			step = ''
		else:
			step = page_settings['step']

		if page_settings:
			self.set_step(step)
		else:
			self.set_step()

		### Not totally sure what this is
		##bloodySaveStepFail = {
		##    'kutoppen': 'layout',
		##    'sabeltann': 'date',
		##    'solan3': 'shoot',
		##    'elias': 'step',
		##    'knerten4': 'track',
		##    'olsenbanden_2017': 'light'
		##}
		##if self.projectname in bloodySaveStepFail and bloodySaveStepFail[self.projectname] != STEP:
		##	qshot.RAISE_HELL('Step save fail (%s/%s)' % (bloodySaveStepFail[self.projectname], STEP))
	#---------------------------------------------------------------------------

	def __misc(self): pass

	def receivedDrop(self, view, receivingRow, dropped):
		if dropped['entity_type']=='Asset':
			import qshot.entities.shot.page.shot_actions as shot_actions
			shot_actions.addAssets(self, receivingRow,
								   self.selectedEntities(), dropped['droppedEntities'])

	def set_step(self, step='date'):
		self._log.debug(step)
		if not step:
			step = 'date'
		if '{' in step:
			qshot.RAISE_HELL('step')
			# some range bug that suddenly appeared 2014-05-06
			try:
				qshot.RAISE_HELL('step')
				step = eval(step)
				step = step['code']
			except:
				step = 'date'

		if not isinstance(step, basestring):
			qshot.RAISE_HELL('Step isnt string: %s/%s' % (step, type(step)))
			step = 'date'
		if step != str(step).lower().replace(' ','_'):
			qshot.RAISE_HELL('step name mismatch')
		step = str(step).lower().replace(' ','_')# just to be on the safe side

		if step != self.step:
			self.step = step

		if self.toolBar:
			self.toolBar.set_step(step, blockSignals=True)

			if not self.ENTITY_LIST2:
				self._log.debug('no shotlist; abort')
			else:
				self.pageGrid.LOADER.reload17('set_step')

	def _on_hotkey_pressed(self, hotkey):
		if hotkey in ('Ctrl+Left', 'Ctrl+Right') and self.gui.detailsTabActive():
			self.detailsTab()._on_hotkey_pressed(hotkey)
		else:
			super(Page, self)._on_hotkey_pressed(hotkey)

	def cmd_create(self):
		if self.page_type == 'Shot': # also used by Sequence page etc
			def after_save(records):
				ids = [r.id for r in records]
				try:
					self.reloadGridFromPage('cmd_create', filters=qshot._NO_VALUE,
					                        force_load=ids, select_rows=ids)
				except:
					# seems this fails if sequence has no shots already
					cond = { # Idiotic condition formattting
						'conditions': {
					        'conditions': {
					            'conditions': [['id', 'is', ids]],
					            'operator': 'and'},
					        'operator': 'and'}}

					self.loadManager.gigaLoad(cond)
			import qshot.gui.create_entities as cr

			slected_seq = self.sidebar.boxes['seqlist'].content.selectedEntities()
			if len(slected_seq) == 0:
				self.app18.gui.show_error('No sequence selected')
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

	def __commands(self): pass

	def _command_delegator(self, what, args):
		if what == c.SUBMIT_CACHE:
			import qshot # stupid python
			import qshot.actions.submit_cache as sub
			if Path(qshot.ROOT, 'actions/submit_cache.pyc').exists():
				Path(qshot.ROOT, 'actions/submit_cache.pyc').remove()

			entities = args.pop('entities', self._pageSelectedEntities())
			try:
				import qshot.actions.submit_cache as sub
				sub.submit_cache(entities, widget=self.widget, **args)
			except Exception as err:
				self.app18.window.show_traceback(err, raise_exception=True)

		elif what == c.SUBMIT_CACHE_BETA:
			entities = args.pop('entities', self._pageSelectedEntities())
			try:
				import qshot.actions.submit_cache as sub
				sub.submit_cache_beta(entities, widget=self.widget)
			except Exception as err:
				dlg = qdebug_widgets.showTracebackDialog(self.widget)

		elif what == c.EXPORT_EDL:
			entities = args.pop('entities', self._pageSelectedEntities())
			try:
				import qshot.commands
				edlpath = qshot.commands.export_edl(entities)
				self.showAppMessage('popup', '',
				    ' Exported EDL of currently displayed shots to\n%s ' % edlpath)
			except Exception as err:
				dlg = qdebug_widgets.showTracebackDialog(self.widget)

		else:
			super(Page, self)._command_delegator(what, args)