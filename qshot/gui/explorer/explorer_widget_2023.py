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
from qshot.config import drives
from qshot import filesys
import qshot.filesys.path_template
import qshot.filesys.version_path as vp
from qshot import loggers
from qshot import api
from qshot.filesys import constants as ppk

import qshot.gui.explorer as ex
_log = loggers.getLogger(__name__+'.scratch')

if qshot.TYPE_CHECKING:
	from qshot.gui.explorer.explorer_widget import ExplorerWidget


SHITBALL_REFACTOR = True
if 1:
	def __set_shitfucker(self, entity_type, what, data, step='', **kwargs):
		msg = "set_shitfucker('%s', '%s', data[len(%s)], '%s', %s" \
		      % (entity_type, what, len(data), step, kwargs)
		_log.debug(msg);

		if entity_type=='Slate':
			import qshot.sm.slatepaths as slatepaths
			slp = slatepaths.get_paths(data[0])
			return self.chdir(slp.scene_dir,
			                  showHideWidgets=False,
			                  go_up_to_existing_parent=False)

		if entity_type=='Asset': # horrible, disgusting mess!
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
			#elif entity_type=='PlayItem':
			#	set_thing = set_version(self, what, [x['version'] for x in data])
			else:
				self.hide_widgets()
			return

		set_thing = False
		if not step: # @09340
			if what and what.lower() not in ('asset',):
				step = what
##				print("Explorer, set step to '%s'" % step)
##		else:
##			print("Explorer, step already set to '%s'" % step)

		if entity_type=='Project':
			set_thing = set_project(self, what, data)
		elif entity_type=='Asset':
			set_thing = set_asset(self, what, dev, data, step=step)
		elif entity_type=='Sequence':
			set_thing = set_sequence(self, what, data, step=-1, **kwargs)
		elif entity_type=='Shot':
			if 'project' in data[0]:
				project = data[0]['project']
			else:
				# tasks dont have project entry. why?
				project = api.ProjectCache.get(data[0]['projectname'])
			try:
				path_template = float(project['path_template'])
			except:
				path_template = 2023
			if path_template >= 2023:
				from qshot.gui.explorer import explorer_widget_2023
				set_thing = explorer_widget_2023.set_shot(self, what, data, step=step, **kwargs)
			else:
				set_thing = set_shot(self, what, data, step=step, **kwargs)
		elif entity_type=='Take':
			set_thing = set_take(self, what, data, step=step, **kwargs)
		elif entity_type==qshot.constants.GALLERY:
			set_thing = set_assetfile(self, what, data, step=step, **kwargs)
		elif entity_type=='Movie':
			set_thing = set_movie(self, what, data)
		elif entity_type=='Version':
			set_thing = set_version(self, what, data)
		elif entity_type=='PlayItem':
			set_thing = set_version(self, what, [data[0]['version']])

		if set_thing:
			self.show_widgets()
		else:
			self.hide_widgets()

	def __set_project(self, what, data):
		_log.debug(what)
		what = what or 'root'
		if not data[0]['path_root']:
			self.show_message('Project root folder not defined', timeout=2000)
		else:
			return self.chdir(data[0]['path_root'],
			                  showHideWidgets=False,
			                  go_up_to_existing_parent=False)

	def __set_asset(self, what, dev, data, step=''):
		_log.debug(what)
		path = filesys.path_from_entity(data[0], step, db=False)
		return self.chdir(path, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def __set_sequence(self, what, data, projectname='', seqname='', shotname='',
	                 change_shot=True, step='', caller=''):
		from qshot.filesys import PROJECTPATHS_NEEDFIX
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

	def __set_take(self, what, data, step='', caller='', **swallow):
		_log.debug(what)
		import qshot.sm.takepaths as take_paths
		paths = take_paths.get_paths(**data[0])
		paths.update({
		    'test_dir': paths['scene_dir'] + '/tests',
		    'x1': paths['exposure_dir_x'] % 1,
		    'x2': paths['exposure_dir_x'] % 2,
		    'x3': paths['exposure_dir_x'] % 3})
		what = what or 'take_dir'
		return self.chdir(paths[what], showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def __set_assetfile(self, what, data, step=''):
		_log.debug(what)
		path = Path(data[0]['path_origin']).parent
		return self.chdir(path, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def __set_version(self, what, data):
		_log.debug(what)
		if what:
			movie = what=='movie'
		else:
			# I dont remember how the system for passing and storing the buttons
			# on the toolbar work, so just query the gui here
			movie = self.toolbar.buttons2['Version']['movie'].isChecked()

		# stupid goddamn kardemomme movie hackfix
		if not movie and not any([x['path_base'] for x in data]):
			movie = True

		paths = []
		all_paths = sorted(set([vp.extract_path(x, movie=movie) for x in data]))

		for path in all_paths:
			if path:
				if movie:
					paths.append(path)
				else:
					paths.append(path)

		if not paths:
			# Nothing found. Get the default path instead
			for x in data:
				if (x['path_base'] and not movie) or (x['path_movie'] and movie):
					pth = vp.get_path(x, movie=movie)
					if pth:
						paths.append(pth)

		if len(paths) > 1:
			path = Path(os.path.commonprefix(paths))
		else:
			path = paths[0]
		if path.endswith('.mov'):
			path = path.parent # kardemomme haha

		return self.chdir(path, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def __set_movie(self, what, data):# 2.4 only
		_log.debug(what)
		path = data[0]['path_base']
		self.treewidget.selectionModel()
		return self.chdir(Path(path).parent, showHideWidgets=False,
		                  go_up_to_existing_parent=True)

	def set_shot(
		    self, # type: ExplorerWidget
		    what, # type: str
		    shot, # type: list[dict]
		    project, #seqname='', shotname='',
		    change_shot=True, step='', caller='', **swallow
		):
		if 0:
			if projectname in ('solan2','solan3','hakkebakke'):
				path = set_shot_sm(
					self, what, projectname, seqname, shotname,
					data[0]['project']['path_root'], change_shot, step
				)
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
					##print("self.what:'%s', what:'%s'" % (self.what, what))
					self.what = what

				# oh but VATT the fuck - should we pass project/seq/shot at all or always extract from data?
				if not projectname:
					projectname = data[0]['projectname']
				if not seqname:
					seqname = data[0]['seqname']
				if not shotname:
					# oh but VATT the fuck
					shotname = data[0]['code']

		getpaths = SpaghettiHorror(
			'self.what', what, shot, shot['projectname'], shot['seqname'], shot['code'],
			change_shot, step, caller
		)

		do_set_folder_refactoring(self, getpaths.shotpath)

		if self.tab_debug:
			set_shotpath_debugdata(self, getpaths.shotpath, shot, change_shot, caller)

		"""
		if change_shot:
			self.toolbar.set_shot_enabled(shot['code'] not in (None,''))
			if self.toolbar.buttons:
				if getpaths.whawhawhat.startswith('output'):
					buttAction = self.toolbar.buttons['output']
				else:
					buttAction = self.toolbar.buttons[getpaths.whawhawhat]
				self.toolbar.setCheckState(buttAction)

		if (projectname or self.projectname) in ('pelle','pelle2') \
		   and (seqname or (self.seqname and not change_shot)):
			self.toolbar.buttons['animdir'].setEnabled(True)
		"""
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
			self.chdir(
				self.requested_path, showHideWidgets=False, go_up_to_existing_parent=False
			)
		elif self.nearest_parent_exists:
			self.chdir(
				self.nearest_parent,
				showHideWidgets=False,
				go_up_to_existing_parent=False,
			)
			if show_warning:
				if not warning_text:
					warning_text = (
						'  Missing folder: <b>%s</b><br>'
						'(Showing nearest existing parent)'
						% self.requested_path
					)
					if show_create_dir:
						warning_text += u' - <a href="%s">Create Folder</a>'% self.requested_path
				self.show_message(warning_text, timeout=4000)
		else:
			self.chdir(
				'N:/', showHideWidgets=False, go_up_to_existing_parent=False
			)
			qshot.RAISE_HELL('no path')

		if self.requested_path_exists and select_file:
			select_file = Path(select_file)

		# 2018-10-04:
		# Getting an error in Pyside2/Maya when selecting something in QLoad and
		# having Explorer visible:
		# NotImplementedError: pure virtual method 'QAbstractItemModel.index()' not implemented.
		# https://bugreports.qt.io/browse/PYSIDE-570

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

"""
HACK_WHAT = []
HACK_STEP = []
"""
class SpaghettiHorror(object):
	def __init__(self, self_what, VATT, data, projectname='', seqname='', shotname='',
		         change_shot=True, step='', caller=''):
		"""This code is insane. But it's worked sicne 2014, so not cahing it any time soon"""
		_log.debug(VATT)
		if VATT=='shotdir':
			# 2024-04: shotdir removed, so just avoid errors here by selecting
			# new default if shotdir has been saved to preferences
			VATT = 'seqdir'
		shot = data
		"""
		if VATT not in HACK_WHAT:
			HACK_WHAT.append(VATT)
		if VATT not in HACK_STEP:
			HACK_STEP.append(step)
		HACK_STEP.append(step)
		"""
		_log.debug(str([VATT, projectname, seqname, shotname, change_shot, step, caller]))


		self.what = self_what
		self.projectname = projectname
		self.seqname     = seqname
		self.shotname    = shotname
		self.step        = step
		"""
		same = False
		if (projectname, seqname, shotname) == ('','','')\
		   or all([projectname==self.projectname, seqname==self.seqname, shotname==self.shotname]):
			same = True
		"""

		if VATT in ('current_version', 'output_current_version'):
			version_path = shot['version_latest']['path_proxy'].parent
			self.whawhawhat = 'output_current_version'
			self.shotpath = version_path
			return
		"""
		# todo: need access to sequence? seqdir
		if 'project' in data[0]:
			project = data[0]['project']
		else:
			# tasks dont have project entry. why?
			project = api.ProjectCache.get(data[0]['projectname'])
		"""
		project = shot['project']
		from qshot.lib.qtemplates.pathobject import PathTemplate
		tpl = PathTemplate(
			project['path_root'], seq=shot['seqname'], shot=shot['code']
		)
		if VATT in ('animdir', 'lightdir', 'cfxsimdir', 'compdir'):# in ('block', 'anim', 'layout'):
			self.shotpath = tpl.shot_workdir(step=VATT.replace('dir', ''))
		elif VATT=='seqdir':
			self.shotpath = tpl.sequencedir()

		if VATT=='dingaDangDong':
			VATT = ppk.OUTPUT_ANIMCACHE_FILES
		if VATT in (
			ppk.OUTPUT_ANIMCACHE_FILES,
			ppk.OUTPUT_CFXSIM_FILES,
			ppk.OUTPUT_SLAPRENDER_FILES,
			ppk.OUTPUT_VFX_FILES
		):
			self.shotpath = tpl.cache(
				step=VATT.replace('output_', '').replace('_files', ''),
				version='latest',
				folder=True
			)
			if not self.shotpath.exists():
				# Possibly not a main folder
				self.shotpath = self.shotpath.up(2)
		elif VATT in ('output_animcache_render',):
			self.shotpath = tpl.output(step='animcache', version='latest', folder=True)
		elif VATT.startswith('output_'):
			self.shotpath = tpl.output(step=VATT[7:], version='latest', folder=True)
			if not self.shotpath.exists() and self.shotpath.parent.exists():
				self.shotpath = self.shotpath.parent


		return

		"""
		_prpaths_args = {
	        'projectname': self.projectname,
	        'seqname': self.seqname,
	        'shotname': self.shotname,
	        'projectdir': project['path_root']
		}
		prpaths = qshot.filesys.path_template.PathTemplate(**_prpaths_args)
		"""
		if step:
			if step in ('layout', 'block', 'anim', 'vfx', 'sim'):
				self.what = ppk.ANIMDIR
			elif step in ('light', 'render'):
				self.what = ppk.LIGHTDIR
			elif step == 'comp':
				self.what = ppk.COMPDIR
			elif step == 'comp':
				self.what = ppk.COMPDIR
			else:
				self.what = ppk.SHOTDIR

		if change_shot:
			if not shotname:
				if seqname:
					# too much trouble for now: maintain anim as selection when selecting new seq
					# maybe we should always auto select the first row?
					if self.what=='anim' \
					   and (projectname or self.projectname) in ('pelle','pelle2'):
						VATT = 'anim'
					else:
						VATT = ppk.SEQDIR
				else:
					raise ValueError('seqname/shotname')
			else:
				VATT = self.what or ppk.SHOTDIR

			if not VATT:
				if shotname:
					VATT = ppk.SHOTDIR
				elif seqname:
					if self.what=='anim' and (projectname or self.projectname) in ('pelle','pelle2'):
						VATT = 'anim'
					else:
						VATT = ppk.SEQDIR
				else:
					raise ValueError('VATT')

		else:
			self.what = VATT
		"""
		if projectname in ('hakkebakke','solan2','solan3'):
			# difference between dragon paths and normal paths keys, damnit
			if VATT == 'shot_dir':
				VATT = ppk.SHOTDIR
			if VATT == 'seq_dir':
				VATT = ppk.SEQDIR
			if VATT == 'comp_dir':
				VATT = ppk.COMPDIR
		"""

		if VATT=='animdir':# and project['project_type']=='Commercial':
			# use dbconfig for this: Whether shit is seq or shot based
			path = tpl.sequence_workdir(step='anim')
			#path = prpaths._ppget(ppk.SHOTDIR)+'/anim'
			#if not path.exists() and (prpaths._ppget(ppk.SEQDIR)+'/anim').exists():
			#	path = prpaths._ppget(ppk.SEQDIR)+'/anim'
		elif VATT=='shotdir':
			path = tpl.sequencedir()
			"""
			path = tpl.shotdir()
			if VATT=='shotdir':
				try:
					path = prpaths._ppget('shotdir')
				except:
					path = prpaths._ppget('seqdir')
			else:
				path = prpaths._ppget(VATT)

		if 'solan2' in self.projectname:
			path = Path(drives.feature+'solan2_animatic2/FooTagE/%s/anim'%shotname)
			if not path.exists():
				path = Path(drives.feature+'solan2_animatic2/FooTagE/%s'%shotname)

		# more and more hacking shit
		if step=='plate_root':
			path = prpaths._ppget(ppk.SHOTDIR)+'/plate'
		elif step=='sim':
			path = prpaths._ppget(ppk.ANIMDIR)+'/cache'
		elif step=='edit':
			path = prpaths._ppget(ppk.EDITORIAL)
		elif step=='vfx':
			path = prpaths._ppget(ppk.SHOTDIR)+'/vfx'
	"""

		self.whawhawhat = VATT
##		self.projectpaths = prpaths
		self.shotpath = path
		self.VATT = VATT



def __set_shot_sm(self, VATT='', projectname='', seqname='', shotname='',
				projectdir='', change_shot=True, step=''):
	_log.debug(VATT)
	import qshot.sm.takepaths
	VATT = VATT or self.what
	self.what = VATT or 'shot_dir'
	paths = qshot.sm.takepaths.get_paths(
		projectname, seqname, shotname, projectdir=projectdir
	)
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
	self.shotpath = path
	self.VATT = VATT
	return Path(path)
