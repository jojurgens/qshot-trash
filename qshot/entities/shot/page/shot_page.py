import time
from warnings import warn

import qshot
import qshot.config as CONFIG
import qshot.config.tasks as config_tasks
import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
import qshot.entities.shot.page.shot_menu as shot_menu

import qshot.loggers2 as _loggers
_LOGNAME = _loggers.getLogName(__file__)


class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Shot'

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
	_log = _loggers.getLogger(_LOGNAME+'.ShotPage')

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
			self._log.error('Page has no saved settings')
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
		if hotkey in ('Ctrl+Left', 'Ctrl+Right') and self.detailsTabActive():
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
		if what in ('export_selected_mov', 'export_all_mov'):
			if what == 'export_all_mov':
				entities = self.ENTITY_LIST2
			else:
				entities = self.selectedEntities()
			super(Page, self)._command_delegator('export_movies',
												 {'entities': entities})
		elif what == 'export_single_mov':
			import qshot.apps.export_versions_to_mov.gui as gui
			dlg = gui.SubmitDialog(self.widget, self)
			dlg.submitSessionDialogAccepted.connect(lambda x: exportMovie(self, **x))
			dlg.show()
		else:
			super(Page, self)._command_delegator(what, args)

def exportMovie(self, what, codec, outputdir, filename, run_where):
	from qshot import Path
	import qshot.apps.export_versions_to_mov.submit_rv_session as sub

	rv, session = self.getRvSession(slectedOnly=what=='selected')
	shotcount = len(self.ENTITY_LIST2 if what=='all' else self.selectedEntities())

	if run_where=='deadline':
		jobname = ('%s - %s (Qshot Rvio - %i shot%s)'
				   % (self.projectname, filename,
					  shotcount, 's' if shotcount>1 else ''))
		job = sub.submit_deadline(session,
								  Path(outputdir, filename.replace('.mov', '')+'.mov'),
								  jobname=jobname, codec=codec, fps=self.project.fps)

		import qshot.qt.widgets.dialogs as dlgs
		dlg = dlgs.TextDialog2(self.widget,
							   text=('Submitted Deadline job<br>'
									 '<font color=lightblue>%s</font>'
									 '<br>Job id: <font color=lightblue>%s</font>'
									 '<br><br>Saved Rv session file <font color=lightblue>%s</font>'
									 % (jobname, job['_id'], session)),
							   html=True, width=450, height=230)
		dlg.exec_()
	else:
		sub.run_local(session,
					  Path(outputdir, filename.replace('.mov', '')+'.mov'),
					  codec=codec, fps=self.project.fps)
