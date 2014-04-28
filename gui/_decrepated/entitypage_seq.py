from qshot.gui.pages.entitypage_seq_shot import *

class SeqPage(SeqShotPage_Base):
	type = 'Sequence'
	icon = ''#qicons.shotgun.Sequence
	project_specific = True

	__logname = 'qgui.entitypage_seq_shot.Seq'
	__debug = loggers.register_logger(__logname).debug
	__critical = loggers.register_logger(__logname).debug

	def __init__(self, parent, app_id, datasource='', *args, **kwargs):
		self.__debug('')

##		datasource = datasource or self._defaults['datasource']
##		if datasource not in ('sql', 'shotgun', 'google'):
##			raise ValueError('datasource')
##
##		self.step = ''
##
##		if datasource=='shotgun': # hey guys! lemonade for everyone!
##			cols = columnconfig.SeqColumns_shotgun().columns
##		else:
		cols = columnconfig.SeqColumns_google().columns

		kwargs['columnConfig'] = cols
		super(SeqPage, self).__init__(parent,
		                              app_id=app_id,
		                              datasource=datasource,
		                              **kwargs)


	def _set_toolbar(self):
		self.__debug('')
		tb = self.toolBar = toolbar.SequenceToolbar(None,
		                            etype=self.type, projectname=self.projectname) # todo: self.classes
		super(SeqPage, self)._set_toolbar()
		return tb


	def load(self, _caller, maintain_selection=False):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))

		if not hasattr(self, 'projectname'):
			return

		# --- debug timing -----------------------------------------------------
		if CONFIG.debug['print_load_time']:
			print 'H28A %s - %s.load() - caller: %s' % (_now().strftime('%S:%f'),
		                                            self.__class__.__name__, _caller)
		tm = time.time()
		CONFIG.debug['load_time_total'] = tm
		# ----------------------------------------------------------------------


		self._before_load(maintain_selection=maintain_selection)

		if self.projectname=='solan':
			from qshot.lib.qpath import Path
			self.data = Path(Path(__file__).parent, 'cache/solan_seq.pcl').read(pickle=1)
			self._on_data_loaded(self.data)
		else:
			data = self._load_entitylist('Sequence', projectname=self.projectname)
			self._on_data_loaded(data)


	def get_shotlist(self, seqname='', get_imseqs=False):
		self.__debug('')
		if not seqname:
			selected_rows = self.view2().getSelected() # refactor to use whatever
			if not selected_rows:
				self.show_error("Nothing selected")
				return
			if self.projectname=='solan':
				seqname = selected_rows[0].treeItemx.get('Name')['value']
			else:
				seqname = selected_rows[0].treeItemx.get('Seq')['value']

		shotlist = qshot.shotlist.ShotList(
		    projectname = self.projectname,
		    seqname = seqname,
		    get_image_sequence = get_imseqs,
		    step = 'light', # self.step!
		    datasource = 'maya',
		    beta = self._beta
		)

		return shotlist


	def cmd_play(self, *x):
		self.__debug('PLAY')
		if self.projectname=='solan':
			import qshot.scratch as scratch
			reload(scratch)
			shotlist = scratch.solan_get_shotlist('q002.0')
		else:
			shotlist = self.get_shotlist(get_imseqs=True)
		if not shotlist:
			self.show_error("Could not find shots for sequence '%s'" % seqname)
			return
		shotlist.play()


	def cmd_export(self, *x):
		self.__debug('')
		shotlist = self.get_shotlist(get_imseqs=True)
		if not shotlist:
			self.show_error("Could not find shots for sequence '%s'" % seqname)
			return
		import qshot.scratch as scratch
		if CONFIG.reload_scripts: reload(scratch)

		scratch.SeqShotPage__cmd_export(self, shotlist.shots) #W ugly bugly



class SeqPage_pelle2(SeqPage):
	_column_config = columnconfig.SeqColumns_google()
	_defaults = {
	    'datasource': 'google'
	}
	__logname = 'qgui.entitypage_misc.SeqPage_pelle2'
	__debug = loggers.register_logger(__logname).debug

	def _after_build(self): # signal? no, class pref
		self.__debug('')
		self.load('_after_build')



class SeqPage_solan(SeqPage):
	_column_config = columnconfig.SeqColumns_shotgun()
	_defaults = {
	    'datasource': 'shotgun',
	    'sort_by': 'Name',
	    'has_thumbnails': False
	    }

	__logname = 'qgui.entitypage_seq_shot.SeqPage_solan'
	__debug = loggers.register_logger(__logname).debug

	def _after_build(self): # signal?
		self.__debug('')
		self.load('_after_build')