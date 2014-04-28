import qshot.config as CONFIG
import qshot.projectpaths
	
if 1:
	def set_shitfucker(self, entity_type, what, data, **kwargs):
		if data:
			# CLEAN UP THIS: toolbar cant know what data is loaded, but eeds to call set_shitfucker
			self.entities = data
		else:
			data = self.entities

		if not data or len(data)>1:
			if entity_type=='Shot':
				set_shot(self, what, data, **kwargs)
				self.spacer.hide()
			else:
				self.treewidget.hide()
				self.spacer.show()
			return

		if entity_type=='Project':
			set_thing = set_project(self, what, data)
		elif entity_type=='Asset':
			set_thing = set_asset(self, what, data)
		elif entity_type=='Shot':
			set_thing = set_shot(self, what, data, **kwargs)

		if set_thing:
			self.treewidget.show()
			self.spacer.hide()
		else:
			self.treewidget.hide()
			self.spacer.show()


	def set_project(self, what, data):
		what = what or 'root'
		if not data[0]['path_root']:
			self.show_message('Project root folder not defined', timeout=2000)
			self.treewidget.hide()
			self.spacer.show()
			return
		set_dir = self.chdir(data[0]['path_root'])
		return (False, True)[set_dir]


	def set_asset(self, what, data):
		what = what or 'root'
		if not data[0]['path_root']:
			self.show_message('Project root folder not defined', timeout=2000)
			self.treewidget.hide()
			self.spacer.show()
			return		

		if CONFIG.debug['reload_projectpaths']:
			print 'reload(qshot.gui.explorer_widget_scratch)'
			reload(qshot.projectpaths)
	
		#path = qshot.projectpaths.projectpaths.assetdir(data[0])
		set_dir = self.chdir(data[0]['path_root'])
		return (False, True)[set_dir]


	def set_shot(self, what, data, projectname='', seqname='', shotname='',
	             projectpaths=None, change_shot=True):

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
			self.toolbar.buttons[what].setChecked(True)
		else:
			self.what = what


##		if not self.shotname:
##			if self.seqname:
##				self.what =
##				if not what and not self.what:
##			if self.shotname:
##				self.what = 'shotdir'
##			elif seqname:
##				self.what = 'seqdir'
##			else:
##				raise ValueError('what')
##		#else:
		#	what = self.what
		#	self.what = what
		#if not shotname and seqname:
		#	what = 'seqdir'
##		elif not what:
##			what = self.what or ('shotdir', 'seqdir')[not self.shotname]
##		else:
##			self.what = what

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
				print 'reload(qshot.gui.explorer_widget_scratch)'
				reload(qshot.projectpaths)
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
				path = 'N:/editorial/reel/assets'


##		except Exception as err:
##			self.show_message('Python projectpaths error:<br>'+unicode(err))
##			self.treewidget.hide()
##			return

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