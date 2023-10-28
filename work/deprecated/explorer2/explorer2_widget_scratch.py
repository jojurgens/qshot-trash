"""
Figure out which folder to load, based on grid selection and selected link
button (if any). This is a horrible, disgusting mess that needs to be
completely rewritten."""
from __future__ import print_function

# BUGS 2018
# When folder is selected, and NEXT one does not exist, view doens't change
# Should show the Create Folder popup anbd go to nearest existing parent

import os
import warnings
import qshot
from qshot import Path
import qshot.config as CONFIG
from qshot.config import drives
import qshot.projectpaths
from qshot import loggers

import qshot.gui.explorer as ex
_log = loggers.getLogger(ex._LOGNAME+'.scratch')

if 1:
	def set_shitfucker(self, entity_type, what, data, step='', **kwargs):
		msg = "set_shitfucker('%s', '%s', data[len(%s)], '%s', %s" \
		      % (entity_type, what, len(data), step, kwargs)
		_log.debug(msg);
		if entity_type=='Slate':
			import qshot.apps.sm.slatepaths as slatepaths
			slp = slatepaths.get_paths(data[0])
			return self.chdir(slp.scene_dir,
			                  showHideWidgets=False,
			                  go_up_to_existing_parent=False)

		if what=='ThisIsTheTaskPageDamnit':
			dev = True
			what = step
		elif entity_type=='Asset': # horrible, disgusting mess!
			if what in ('',None,'root'):
				# Hm, if dev is True, then step isn't passed properly here,
				# so we need to check the gui. Nor sure why; fix later
				if hasattr(self.toolbar, 'buttonGroup'):
					what = self.toolbar.buttonGroup.checkedAction()
				else:
					warnings.warn('Explorer toolbar hasno buttonGroup')

				if what:
					what = what.text().lower()
				else:
					what = 'asset'
			dev = hasattr(self.toolbar, 'dev_checkBox') \
			    and self.toolbar.dev_checkBox.isChecked()
			if what=='assetdir':
				what = 'asset'

		if data:
			# CLEAN UP THIS: toolbar can't know what data is loaded,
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
				set_thing = set_shot(self, what, data, **kwargs)
				#self.show_widgets()
			elif entity_type=='Version':
				# Version supports common prefix.Should do this on all types
				set_thing = set_version(self, what, data)
			else:
				self.hide_widgets()
			return

		set_thing = False
		if not step: # @09340
			if what and what.lower() not in ('asset',):
				step = what
				print("Explorer, set step to '%s'" % step)
		else:
			print("Explorer, step already set to '%s'" % step)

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
		elif entity_type==qshot.constants.GALLERY:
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
		_log.debug(what)
		what = what or 'root'
		if not data[0]['path_root']:
			self.show_message('Project root folder not defined', timeout=2000)
		else:
			return self.chdir(data[0]['path_root'],
			                  showHideWidgets=False,
			                  go_up_to_existing_parent=False)


	def set_asset(self, what, dev, data, step=''):
		_log.debug(what)
		import qshot.projectpaths.assetpath2 as ap2
		path = ap2.ap2_assetdir_from_entity(data[0], step, db=False)
		return self.chdir(path, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def set_sequence(self, what, data, projectname='', seqname='', shotname='',
	                 projectpaths=None, change_shot=True, step='', caller=''):
		_log.debug(what)
		d = data[0]
		if 'path_root' not in d:
			warnings.warn('path_root')
			return
		if d['path_root']:
			return self.chdir(d['path_root'], False)
		path = '%s/footage/%s' % (d['project']['path_root'], d['code'])
		return self.chdir(path, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def set_take(self, what, data, step='', caller='', **swallow):
		_log.debug(what)
		import qshot.apps.sm.takepaths as take_paths
		paths = take_paths.get_paths(**data[0])
		"""
		(('.dgn','root'),
		('Tests','test_dir'),
		('Take','take_dir'),
		('Backup','backup_dir'),
		('Hq','hq_dir'),
		('X1','x1'),
		('X2','x2'),
		('X3','x3'))
		"""
##		              'root': paths['root'],
##		              'take_dir': paths['take_dir'],
##		              'backup_dir': paths['backup_dir'],
##		              'hq_dir': paths['hq_dir'],
		paths.update({
		    'test_dir': paths['scene_dir'] + '/tests',
		    'x1': paths['exposure_dir_x'] % 1,
		    'x2': paths['exposure_dir_x'] % 2,
		    'x3': paths['exposure_dir_x'] % 3})
		what = what or 'take_dir'
		return self.chdir(paths[what], showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def set_assetfile(self, what, data, step=''):
		_log.debug(what)
		path = Path(data[0]['path_origin']).parent
		return self.chdir(path, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def set_version(self, what, data):
		_log.debug(what)
		import qshot.projectpaths.version_path as vp
		if len(data)>1:
			paths = [vp.get_path(x) for x in data]
			path = Path(os.path.commonprefix(paths))
			if path not in paths[0] and path+ '/' not in paths[0] and path.parent in paths[0]:
				path = path.parent
		else:
			path = vp.get_path(data[0])
		path = path.parent
		return self.chdir(path, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def set_movie(self, what, data):# 2.4 only
		_log.debug(what)
		path = data[0]['path_base']
		self.treewidget.selectionModel()
		#self.s
		return self.chdir(Path(path).parent, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

		#index = self.treewidget.get_index(path) # fix this later, gater

	def set_shot(self, what, data, projectname='', seqname='', shotname='',
	             projectpaths=None, change_shot=True, step='', caller=''):
		if projectpaths:
			raise Exception('projectpaths fuck you')

		# Oh my GOD:
		##if projectname=='solan3':
		##	return

		if projectname in ('solan2','solan3','hakkebakke'): #if data[0]['project']['technique'] == 'Stop Motion':
			path = set_shot_sm(self, what, data, projectname, seqname, shotname,
			                   projectpaths, change_shot, step, caller)
			do_set_folder_refactoring(self, path)
			return path
		else:
			if not what:
				what = self.what
			elif what != self.what:
				# ugly legacy stuff - should have spent a bit more time on this back in
				# the day
				# I think self.what remembers what folders to select - like if you click
				# a button in Explorer toolbar, this is called with a specific what,
				# whereas rest of the time, when called by clikcing shit in grid, we
				# reuse self.what. Which is probably stupid and we should just query the
				# gui each time
				print("self.what:'%s', what:'%s'" % (self.what, what))
				self.what = what

			# oh but VATT the fuck - should we pass project/seq/shot at all or always extract from data?
			if not projectname:
				projectname = data[0]['projectname']
			if not seqname:
				seqname = data[0]['seqname']
			if not shotname:
				# oh but VATT the fuck
				shotname = data[0]['code']

			getpaths = GetShotPath(self.what, what, data, projectname, seqname, shotname,
				                   projectpaths, change_shot, step, caller)
			do_set_folder_refactoring(self, getpaths.shotpath)
			if self.tab_debug:
				set_shotpath_debugdata(self, getpaths, data, change_shot, caller)

			if change_shot:
				self.toolbar.set_shot_enabled(shotname not in (None,''))
				if self.toolbar.buttons:
					self.toolbar.setCheckState(self.toolbar.buttons[getpaths.whawhawhat], True)
			if (projectname or self.projectname) in ('pelle','pelle2') \
			   and (seqname or (self.seqname and not change_shot)):
				# if project.sequence_based
				self.toolbar.buttons['animdir'].setEnabled(True)

##		if not set_dir:
##			return False

##		if what=='movie_shotdir':
##			self.treewidget.set_name_filters('*comp.mov')
##		else:
##			self.treewidget.set_name_filters('')
##
##			#self.show_message('%s/%s' % (what, self.what))
			return getpaths.shotpath



	def do_set_folder_refactoring(self, dirpath, select_file='',
	                              show_warning=True, show_create_dir=True,
	                              warning_text = ''):
		print('do_set_folder_refactoring', dirpath)
		self.requested_path = dirpath = Path(dirpath)
		self.requested_path_exists = True
		self.nearest_parent = ''
		self.nearest_parent_exists = False

		if not dirpath.exists():
			self.requested_path_exists = False
			self.nearest_parent = dirpath
			# walk up to nearest existing
			i = 0
			while i < 20:
				i += 1
				self.nearest_parent = self.nearest_parent.parent
				if self.nearest_parent.exists():
					self.nearest_parent_exists = True
					break

		if self.requested_path_exists:
			set_dir = self.chdir(self.requested_path,
			                    showHideWidgets=False,
			                    go_up_to_existing_parent=False)
		elif self.nearest_parent_exists:
			set_dir = self.chdir(self.nearest_parent,
			                    showHideWidgets=False,
			                    go_up_to_existing_parent=False)
			if show_warning:
				if not warning_text:
					warning_text = ('  Missing folder: <b>%s</b><br>'
						            '(Showing nearest existing parent)') % self.requested_path
					if show_create_dir:
						warning_text += u' - <a href="%s">Create Folder</a>'% self.requested_path
				self.show_message(warning_text, timeout=4000)
		else:
			print(OSError(self.requested_path))
			set_dir = self.chdir('N:/sabeltann',
			                    showHideWidgets=False,
			                    go_up_to_existing_parent=False)

		if self.requested_path_exists and select_file:
			select_file = Path(select_file)

		# The remainder seems to serve no purpose - mnost of it has been commented
		# out. Let's just leave and hope for the best at this point

		# Getting an error in Pyside2/Maya when selecting something in QLoad and
		# having Explorer visible:
		# NotImplementedError: pure virtual method 'QAbstractItemModel.index()' not implemented.
		# https://bugreports.qt.io/browse/PYSIDE-570
		"""
		    if select_file.exists():
				tree = self.treewidget
				model = tree.model()
				# The following failed in Maya (xyz_model.ma):
				# NotImplementedError: pure virtual method 'QAbstractItemModel.index()' not implemented.
				# https://bugreports.qt.io/browse/PYSIDE-570
				for i in range(model.rowCount()):
					index = model.index(i, 0)
					print index.data(), '-', select_file

##				import qshot.qgrid.methods as methods
##				indexes = methods.getViewIndexes(self.treewidget)
##				items = [x.internalPointer() for x in indexes]
##				items


##			# merge this with similar in self.chdir
##			self.show_message((u'  Missing folder: <b>{0}</b> '
##		                       u' - <a href="{0}">Create Folder</a>').format(getpaths.shotpath), timeout=4000)
##
##			self.show_message(u'<b>  Missing folder:</b> {0} -  <a href="{0}">Create</a>'.format(getpaths.shotpath), timeout=4000)
##			#self.hide_widgets(showHideWidgets)
##			self.set_url_field(dirpath)
##			set_dir = False
##		elif not dirpath_exists and nearest_existing_parent:
##			# DO IT!
##			set_dir = self.chdir(nearest_existing_parent)
##
##			self.show_message((u'  Missing folder: <b>{0}</b> '
##		                       u' (Showing nearest existing parent)'
##		                       u' - <a href="{0}">Create Folder</a>').format(getpaths.requested_path), timeout=4000)
		"""
	def set_shotpath_debugdata(self, getpaths, data, change_shot, caller):
		# debugga bugga --------------------------------------------------------
		debugdata = getpaths.__dict__.copy()
		debugdata.update({'len_data': len(data), 'change_shot': change_shot,
		                  'caller': caller, 'parent_what': self.what,
		                  'exists': getpaths.shotpath.exists()})
		debug_message = """
set_shot('{VATT}', [{len_data}],
         '{projectname}', '{seqname}' '{shotname}',
         change_shot={change_shot}, step='{step}', caller='{caller}')

EXISTS      = {exists}
what        = '{VATT}'
self.what   = '{what}'
parent.what = '{parent_what}'
projectname/seqname/shotname = {projectname}/{seqname}/{shotname}

{shotpath}
""".format(**debugdata)
		self.load_debug_tab(debug_message)
		print(debug_message)
		# ----------------------------------------------------------------------


HACK_WHAT = []
HACK_STEP = []
class GetShotPath(object):
	def __init__(self, self_what, VATT, data, projectname='', seqname='', shotname='',
		         projectpaths=None, change_shot=True, step='', caller=''):
		_log.debug(VATT)
		if VATT not in HACK_WHAT:
			HACK_WHAT.append(VATT)
		if VATT not in HACK_STEP:
			HACK_STEP.append(step)
		HACK_STEP.append(step)
##		len_data = len(data)

		_log.debug(str([VATT, projectname, seqname, shotname, change_shot, step, caller]))

		self.what = self_what
		self.projectname = projectname
		self.seqname     = seqname
		self.shotname    = shotname
		self.step        = step
##		del(len_data)
##		self.load_debug_tab(debug_message)
##
##		import time
##		TM = tm = time.time()

		same = False
		if (projectname, seqname, shotname) == ('','','')\
		   or all([projectname==self.projectname, seqname==self.seqname, shotname==self.shotname]):
			same = True

##		if projectpaths:
##			prpaths = projectpaths
##		elif not same or not prpaths:
		# todo: need access to sequence? seqdir
		projectdir = ''
		if 'project' in data[0]:
			project = data[0]['project']
		else:
			# tasks dont have project entry. why?
			project = api.ProjectCache.get(data[0]['projectname'])
		_prpaths_args = {
	        'projectname': self.projectname,
	        'seqname': self.seqname,
	        'shotname': self.shotname,
	        'projectdir': data[0]['project']['path_root'],
	        #'custom_shotdir': data[0].get('path_root') # 39265 custom_shotdir - deprecated in sql.model)
		}
		prpaths = qshot.projectpaths.ProjectPaths(**_prpaths_args)

		if step:# and not self.what:
			if step in ('layout','block','anim','vfx','sim'):
				self.what = 'animdir'
			elif step in ('light','render'):
				self.what = 'lightdir'
			elif step == 'comp':
				self.what = 'compdir'
			elif step == 'comp':
				self.what = 'compdir'
			else:
				self.what = 'shotdir'

		wwhat = VATT
		if change_shot:
			if not shotname:
				if seqname:
					# too much trouble for now: maintain anim as selection when selecting new seq
					# maybe we should always auto select the first row?
					if self.what=='anim' \
					   and (projectname or self.projectname) in ('pelle','pelle2'):
						VATT = 'anim'
					else:
						VATT = 'seqdir'
				else:
					raise ValueError('seqname/shotname')
			else:
				VATT = self.what or 'shotdir'

			if not VATT:
				if shotname:
					VATT = 'shotdir'
				elif seqname:
					if self.what=='anim' and (projectname or self.projectname) in ('pelle','pelle2'):
						VATT = 'anim'
					else:
						VATT = 'seqdir'
				else:
					raise ValueError('VATT')

		else:
			self.what = VATT

		if projectname in ('hakkebakke','solan2','solan3'):
			# difference between dragon paths and normal paths keys, damnit
			if VATT == 'shot_dir':
				VATT = 'shotdir'
			if VATT == 'seq_dir':
				VATT = 'seqdir'
			if VATT == 'comp_dir':
				VATT = 'compdir'

		if VATT=='animdir' and project['project_type']=='Commercial':
			# use dbconfig for this: Whether shit is seq or shot based
			path = prpaths.get('shotdir')+'/anim'
			if not path.exists() and (prpaths.get('seqdir')+'/anim').exists():
				path = prpaths.get('seqdir')+'/anim'
		else:
			path = prpaths.get(VATT)

		if 'solan2' in self.projectname:
			path = Path(drives.feature+'solan2_animatic2/footage/%s/anim'%shotname)
			if not path.exists():
				path = Path(drives.feature+'solan2_animatic2/footage/%s'%shotname)

		# more and more hacking shit
		if step=='plate_root':
			path = prpaths.get('shot')+'/plate'
		elif step=='sim':
			path = prpaths.get('animdir')+'/cache'
		elif step=='edit':
			path = prpaths.get('editorial')
		elif step=='vfx':
			path = prpaths.get('shotdir')+'/vfx'

		self.whawhawhat = VATT
		self.projectpaths = prpaths
		self.shotpath = path
		self.VATT = VATT

if 1:
	def set_shot_sm(self, VATT, data, projectname='', seqname='', shotname='',
	                    projectpaths=None, change_shot=True, step='', caller=''):
		_log.debug(VATT)
		import qshot.apps.sm.takepaths
		VATT = VATT or self.what
		self.what = VATT or 'shot_dir'
		paths = qshot.apps.sm.takepaths.get_paths(projectname=projectname,
		                                              seqname=seqname,
		                                              shotname=shotname)
		path = ''
		VATT = self.what
		if step:
			VATT = step

		if VATT=='shoot':
			VATT = 'scene_dir'
		if VATT in ('animatic','editorial','editorial_sequence','editorial_dir'):
			path = paths['editorial_dir']
		if VATT=='shoot':
			path = paths['scene_dir']
		if VATT=='xsheet':
			path = paths['xsheet_dir']
		if VATT == 'denoise':
			path = paths['plate_dir']
		if VATT in ('cleanup','comp'):
			path = paths['comp_dir']

		if VATT == 'shotdir':
			VATT = 'shot_dir'
		if VATT in ('denoise','cleanup'):
			VATT = 'plate_dir'
		if VATT in ('comp','compdir'):
			VATT = 'comp_dir'
		if VATT == 'seqdir':
			VATT = 'seq_dir'
		if VATT in ('animatic','editorial','editorial_sequence','editorial_dir'):
			VATT = 'editorial_dir'
		if VATT == 'cleanup':
			VATT = 'plate_root'
		path = paths.get(VATT)
		if VATT == 'output_comp':
			path  = Path(path).parent

		self.whawhawhat = VATT
		# self.projectpaths = prpaths
		self.shotpath = path
		self.VATT = VATT
		return path

##		if path:
##			return self.chdir(path, False)