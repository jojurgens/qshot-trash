from qshot import Path
import qshot.config as CONFIG
from qshot.config import FEATURE, COMMERCIAL
import qshot.projectpaths

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
DEBUG = register_logger(_LOGNAME).debug

if 1:
	def fix_stupid_buttons(self, entity_type, what, data, set_button=False, **kwargs):
##		if 'Task' in daddy._WIDGETNAMEX:
##			# hack hack hack 2014-11-11
##			if what:
##				self.WHAT_HACK_2 = what
##			else:
##				what = self.WHAT_HACK_2
		if not what:
			what = self.what
			if not what:
				what='shot_dir'
		if what=='shot_dir' and what not in self.toolbar.buttons and 'shotdir' in self.toolbar.buttons:
			what = 'shotdir'
		self.toolbar.buttons[what].setChecked(True)

	def set_shitfucker(self, entity_type, what, data, step='', **kwargs):
		#prinxt 'set_shitfucker', (entity_type, what, len(data), kwargs)
		DEBUG (str([entity_type, what]))
		if entity_type=='Asset':
			if what in ('',None,'root'):
				what = self.toolbar.buttonGroup.checkedAction()
				if what:
					what = what.text().lower()
				else:
					what = 'asset'
			dev = self.toolbar.dev_checkBox.isChecked()
			if what=='assetdir':
				what = 'asset'

		if data:
			# CLEAN UP THIS: toolbar cant know what data is loaded,
			# but needs to call set_shitfucker
			self.entities = data
		else:
			data = self.entities

		if data and not isinstance(data, (list, tuple)):
			data = [data]

		if not data or len(data)>1:
			# why the hell do we call with LIST of selected shots?
			# aw yeah, cause we still want sequence
			if entity_type=='Shot':
				set_shot(self, what, data, **kwargs)
##				self.spacer.hide()
				self.show_widgets()
			else:
				self.hide_widgets()
##				self.treewidget.hide()
##				self.spacer.show()
			return

		if entity_type=='Project':
			set_thing = set_project(self, what, data)
		elif entity_type=='Asset':
			set_thing = set_asset(self, what, dev, data, step=step)
		elif entity_type=='Sequence':
			set_thing = set_sequence(self, what, data, step=-1, **kwargs)
		elif entity_type=='Shot':
			set_thing = set_shot(self, what, data, step=step, **kwargs)
		elif entity_type=='Take':
			set_thing = set_take(self, what, data, step=step, **kwargs)
		elif entity_type=='Assetfile':
			set_thing = set_assetfile(self, what, data, step=step, **kwargs)
		elif entity_type=='Movie': # 2.4 only
			set_thing = set_movie(self, what, data)
		elif entity_type=='Version': # 2.4 only
			set_thing = set_version(self, what, data)

		if set_thing:
			self.show_widgets()
##			self.treewidget.show()
##			self.spacer.hide()
		else:
			self.hide_widgets()
##			self.treewidget.hide()
##			self.spacer.show()


	def set_project(self, what, data):
		what = what or 'root'
		if not data[0]['path_root']:
			self.show_message('Project root folder not defined', timeout=2000)
			self.hide_widgets()
##			self.treewidget.hide()
##			self.spacer.show()
			return
		set_dir = self.chdir(data[0]['path_root'])
		return (False, True)[set_dir]


	def set_asset(self, what, dev, data, step=''):
		d = data[0]
		if d['project']['code'] not in ('rulletrappen', 'knutsen', 'kongsberg_uae'):
			return self.chdir(d['path_root'])
		root = d['path_root']#'%s/asset/%s/%s' % (d['project']['path_root'], d['type'], d['code'])

		dev = ['','/dev'][dev]

		if what in ('design','output'):
			dev = ''

		if what in ('asset','root'):
			if step:
				if step in ('fur','hair','cloth','sim','shading'):
					step = 'look'
				if step=='proxy':
					step = 'model'
				return self.chdir(root+'/'+step+dev)
			return self.chdir(root)
		else:
			return self.chdir(root+'/'+what+dev)


	def set_sequence(self, what, data, projectname='', seqname='', shotname='',
	                 projectpaths=None, change_shot=True, step='', called_from=''):
		d = data[0]
		if d['path_root']:
			return self.chdir(d['path_root'])
		path = '%s/footage/%s' % (d['project']['path_root'], d['code'])
		return self.chdir(path)

	def set_take(self, what, data, step=''):
		import qshot.programs.dragon.paths as take_paths
		paths = take_paths.get_paths(**data[0])
		return self.chdir(paths['take_dir'])

	def set_assetfile(self, what, data, step=''):
		path = Path(data[0]['path_origin']).parent
		return self.chdir(path)

	def set_version(self, what, data):
		path = data[0]['path_base']
		if ':' not in path:
			path = '%s/%s' % (data[0]['path_root'], data[0]['path_base'])
			path = Path(path).parent
			#if path.exists():
			return self.chdir(path)

	def set_movie(self, what, data):# 2.4 only
		path = data[0]['path_base']
		self.treewidget.selectionModel()
		#self.s
		return self.chdir(Path(path).parent)

		#index = self.treewidget.get_index(path) # fix this later, gater

	def set_shot(self, what, data, projectname='', seqname='', shotname='',
	             projectpaths=None, change_shot=True, step='', called_from=''):
		if not projectname:
			projectname = data[0]['projectname']
		if not seqname:
			# oh but what the fuck
			seqname = data[0]['seqname']
		if not shotname:
			# oh but what the fuck
			shotname = data[0]['code']
		if projectname=='solan2':
##			if not what:
##				what = self.WHAT_HACK
##				if not what or what=='shotdir':
##					what = 'shot_dir'
			return set_shot_solan2(self, what, data, projectname, seqname, shotname,
			                       projectpaths, change_shot, step, called_from)
		len_data = len(data)
		DEBUG(str([what, projectname, seqname, shotname, change_shot, step, called_from]))

		debug_message = (
		    "set_shot('{what}', [{len_data}], projectname='{projectname}', seqname='{seqname}',\n"
		    "         shotname='{shotname}', change_shot={change_shot}, step='{step}', called_from='{called_from}')\n").format(**locals())
		debug_message += "self.what/projectname/seqname/shotname = '{what}'/'{projectname}'/'{seqname}'/'{shotname}'".format(**self.__dict__)

		#if projectname=='
		del(len_data)
		self.load_debug_tab(debug_message)

		import time
		TM = tm = time.time()

		whatHACK = what

		same = False
		if (projectname, seqname, shotname) == ('','','')\
		   or all([projectname==self.projectname, seqname==self.seqname, shotname==self.shotname]):
			same = True

		self.projectname = projectname or self.projectname
		self.seqname     = seqname     or self.seqname
		self.shotname    = shotname    or self.shotname

		if step:# and not self.what:
			if step in ('layout','block','anim','vfx','sim'):
				self.what = 'animdir'
			elif step in ('light','render'):
				self.what = 'lightdir'
			elif step == 'comp':
				self.what = 'compdir'
			else:
				self.what = 'shotdir'
		#if step in ('layout', 'block', 'anim'):
		#		what = 'animdir'

		wwhat = what
		if change_shot:
			if not shotname:
				if seqname:
					# too much trouble for now: maintain anim as selection when selecting new seq
					# maybe we should always auto select the first row?
					if self.what=='anim' and (projectname or self.projectname) in ('pelle','pelle2'):
						what = 'anim'
					else:
						what = 'seqdir'
				else:
					raise ValueError('seqname/shotname')
			else:
				what = self.what or 'shotdir'

			if not what:
				if shotname:
					what = 'shotdir'
				elif seqname:
					if self.what=='anim' and (projectname or self.projectname) in ('pelle','pelle2'):
						what = 'anim'
					else:
						what = 'seqdir'
				else:
					raise ValueError('what')
			setCheckState(self.toolbar, self.toolbar.buttons[what], True)

		else:
			self.what = what

		if projectpaths:
			self.projectpaths = projectpaths
		elif not same or not self.projectpaths:
			# todo: need access to sequence? seqdir
			args = {
			    'projectname': projectname,
			    'seqname': seqname,
			    'shotname': shotname,
			    'projectdir': data[0]['project']['path_root'],
			    'shotdir': data[0]['path_root']
			}
			if CONFIG.debug['reload_projectpaths']:
				reload(qshot.projectpaths)#
			self.projectpaths = qshot.projectpaths.ProjectPaths(**args)

		if self.popup:
			self.popup.hide()

		tm1 = time.time()-tm
		tm = time.time()
		#try:
		# temp hackshitfuck
		if what=='animdir' and data[0]['project']['project_type']=='Commercial':
			path = self.projectpaths.get('shotdir')+'/anim'
		else:
			path = self.projectpaths.get(what)
		if projectname == 'solan':
			if self.what == 'plate':
				path = path + '/plate'
			elif self.what == 'grExports':
				path = (r'GREXPORTS HAS BEEN DELETED'
					    r'\vfx\solan\footage\%s\shots\%s\plate'%(self.seqname, self.shotname))
			elif self.what == 'grShots':
				path = (r'N:\solan_askim\grShots'
					    r'\%s\%s'%(self.seqname, self.shotname))
			elif self.what == 'movie_shotdir':
				path = FEATURE+'editorial/reel/assets'

		if 'solan2' in self.projectname:
			path = Path(FEATURE+'solan2_animatic2/footage/%s/anim'%shotname)
			if not path.exists():
				path = Path(FEATURE+'solan2_animatic2/footage/%s'%shotname)

		# more and mor e hacking shit
		if step=='sim':
			path = self.projectpaths.get('animdir')+'/cache'
		elif step=='vfx':
			path = self.projectpaths.get('shotdir')+'/vfx'

		tm2 = time.time()-tm
		tm = time.time()

		#self.__debug('Set folder: '+ path)
		set_dir = self.chdir(path)
		if not set_dir:
			return False

		tm3 = time.time()-tm

		if whatHACK=='movie_shotdir':
			self.treewidget.set_name_filters('*comp.mov')
		else:
			self.treewidget.set_name_filters('')

		if change_shot:
			self.toolbar.set_shot_enabled(shotname not in (None,''))
		if (projectname or self.projectname) in ('pelle','pelle2') \
		   and (seqname or (self.seqname and not change_shot)):
			# if project.sequence_based
			self.toolbar.buttons['animdir'].setEnabled(True)

		#self.show_message('%s/%s' % (what, self.what))
		return True


	def set_shot_solan2(self, what, data, projectname='', seqname='', shotname='',
	                    projectpaths=None, change_shot=True, step='', called_from=''):
		import qshot.programs.dragon.paths
		reload(qshot.programs.dragon.paths)
		what = what or self.what
		self.what = what or 'shot_dir'
		paths = qshot.programs.dragon.paths.get_paths(projectname=projectname,
		                                              seqname=seqname,
		                                              shotname=shotname)
		path = ''
		if step:
			if step in ('animatic','editorial'):
				path = paths['editorial_dir']
			if step=='shoot':
				path = paths['scene_dir']
			if step=='xsheet':
				path = paths['xsheet_dir']
			if step == 'denoise':
				path = paths['plate_dir']
			if step in ('cleanup','comp'):
				path = paths['comp_dir']
		else:
			#if what=='editorial':
			what = self.what
			if what=='shotdir':
				what = 'shot_dir'
			if what=='compdir':
				what = 'comp_dir'
			if what=='seqdir':
				what = 'seq_dir'
			if what=='editorial_sequence':
				what = 'editorial_dir'
			path = paths[what]
			if what=='output_comp':
				path  = Path(path).parent
		if path:
			return self.chdir(path)


def set_button_visibility(self, entity_type):
	for k, thing in self.buttons.items():
		thing.setVisible(thing.entity_type==entity_type)

	if entity_type == 'Asset':
		self.dev_checkBox.setEnabled(True)
		self.dev_checkBox.setText('dev')
		self.dev_checkBox.setMaximumHeight(22)
		self.dev_checkBox.setMaximumWidth(222)
	elif entity_type=='Shot':
		self.dev_checkBox.setEnabled(False)
		self.dev_checkBox.setText('')
		self.dev_checkBox.setMaximumHeight(1)
		self.dev_checkBox.setMaximumWidth(1)
	else:
		return

	select = self.selected_buttons[entity_type]
	try:
		setCheckState(self, self.buttons2[entity_type][select], True)
	except Exception as err:
		print 'Failed to set button checkState:',err

def setCheckState(self, checked_button, True):
	# set check state on all buttons (we have buttons for all entity_types, with
	# the ones for the active type currently visible, so we need to make sure
	# that none of the none-visible ones is selected)
	self
	for butt in self.buttons.values():
		if butt is not checked_button:
			butt.blockSignals(True)
			butt.setChecked(False)
			butt.blockSignals(False)

		checked_button.blockSignals(True)
		checked_button.setChecked(True)
		checked_button.blockSignals(False)