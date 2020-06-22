# -*- coding: utf-8-*-
'''
"""Creates versions in Qshot by scanning a folder structure, looking for image sequneces.
This is fairly tied up to the Qvisten pipeline."""
SAVED_NEW = []
import os, sys, time
import datetime as dt
import socket
import warnings

if __name__=='__main__':
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot
from qshot.lib.qpath import Path
from qshot.sql.model import Version
import qshot.api._base as api
import qshot.entities.version.version as qversion
import qshot.lib.qpath.imseq_fast as qpath_imseq
import qshot.sql.model as m
import qshot.thumbnail

from qshot.loggers import register_logger, get_logname
#LOG = register_logger(get_logname(__file__))
PRINT = qshot.PRINT # lambda *x: x

class PrintLogger(object):
	def debug(self, x):
		print('[debug %s]: %s' % (dt.datetime.now(), x))
	def critical(self, x):
		print('[critical %s]: %s' % (dt.datetime.now(), x))
	def error(self, x):
		print('[error %s]: %s' % (dt.datetime.now(), x))
	def info(self, x):
		print('[info %s]: %s' % (dt.datetime.now(), x))
	def important(self, x):
		print('[important %s]: %s' % (dt.datetime.now(), x))
	def warn(self, x):
		print('[warn %s]: %s' % (dt.datetime.now(), x))
	def warning(self, x):
		print('[warning %s]: %s' % (dt.datetime.now(), x))
	def nag(self, x):
		print('[nag %s]: %s' % (dt.datetime.now(), x))
	def nag2(self, x):
		print('[nag2 %s]: %s' % (dt.datetime.now(), x))
LOG = PrintLogger()

for k, v in sorted(os.environ.items()):
	if k.startswith('QB'):
		print('%s: %s' % (k,v))

FILETYPES = ('exr', 'dpx', 'jpg', 'jpeg', 'png',
             'tga',  'cr2', 'nef', 'tif', 'tiff') #  todo: move to config

EMPTY_DIRS = []
TOO_SHORT = []
TIMING = {}
NEW_FUCKSHITTERS = []

def _timing(func):
	def wrapper(*args, **kwargs):
		funcname = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		TIMING.setdefault(funcname, {'calls': 0, 'time': 0})
		TIMING[funcname]['calls'] += 1
		TIMING[funcname]['time'] += time.time()-tm
		return result
	return wrapper

print(__file__)
sys.stdout.flush()

def _debug_raise(message):
	#raise DeprecationWarning(message)
	warnings.warn(message)

#@_timing
def CODE(projectname, step, shotname, path):
	"""	Big and messy function that figures out the name, code and layer for given
	version. This contains a lot of obsolete code from Knutsen, and needs a
	big cleanup as soon as possible"""
	if step in ('cache_anim', 'assetsim', 'hairsim', 'clothsim', 'slap'):
		path = Path(path)
		return path.split('/')[-3], path.stem.split('.%0')[0], 'main'
	elif '/preview/' in path:
		LOG.warn('Path contains /preview/')


	path = unicode(path.replace('\\','/'))
	if step=='[step]':
		path = path.split('.%')[0].split('_%')[0].split('%')[0]
		code = Path(path).name
		return code, code, ''

	if projectname=='knerten4' and step=='shoot': # temp knerten4 takes hack
		tokens = path.split('/')
		name = '{2}_{4}'.format(*tokens)
		return name, name, 'master'

	path = Path(path)
	#version, rendername = path.parent.stem, path.stem
	versiondir = path.split('/')[-2]

	# projectconfig NEW LAYER NAME STYLE
	if projectname=='knerten4' and step=='shoot': # temp knerten4 takes hack
		layer = 'master'
		code = name # preview
	elif projectname == 'hakkebakke':
		# old school layer naming - pre-knutsen
		layer = 'main'
		if '_' in versiondir: # todo 2015-11-30: split '-v00'
			layer = '_'.join(versiondir.split('_')[1:])
	else:
		layer = extract_layer_name(projectname, step, shotname, path, versiondir)

	if versiondir.startswith(step+'-v'):
		code = '%s_%s' % (shotname, versiondir)
	else:
		code = '%s_%s_%s' % (shotname, step, versiondir)

##		if layer=='main' and not versiondir[-1].isdigit()\
##		   and not any([versiondir.endswith(x) for x in ('beauty','day')]):
##			pr int  "%s %s %s" % (layer.upper().ljust(10),versiondir.ljust(20),code)

	return versiondir, code, layer

#@_timing
def extract_layer_name(projectname, step, shotname, path, versiondir):
	"""
	Big and messy function that figures out the layer name for given version -
	usually by parsing the name of the parent folder. This contains a lot of
	obsolete code from Knutsen, and needs a big cleanup as soon as possible"""
	if step not in ('render','color2d') and versiondir.startswith('v') and len(versiondir)==4:
		# comp only has v00x as folder name
		# playblasts do too, but apperently that's set elsewhere as well
		return 'main'

	if versiondir.startswith('custom'):
		layer = versiondir.split('-v')[0] # breakpoint 2016-10-25
		# pretty sure we have a bug here - should be elif below
	if step=='water'\
	   or versiondir.startswith('fx_') \
	   or versiondir.startswith('fix_'):
		layer = versiondir.split('-v')[0]
	elif versiondir.startswith('main-custom'):
		layer = versiondir.split('main-')[1].split('-v')[0]
	elif 'fog'in versiondir.lower():
		layer = 'fog'
	elif 'cloud' in versiondir.lower():
		layer = 'cloud'
	elif 'rain'in versiondir.lower():
		layer = 'rain'
	elif 'splash'in versiondir.lower():
		layer = 'splash'
	elif 'main-bg'in versiondir.lower():
		layer = 'bg'
	elif 'volum'in versiondir.lower():
		layer = 'volume'
	elif 'smoke'in versiondir.lower():
		layer = 'smoke'
	elif 'preview' in versiondir.lower():
		layer = 'test'
	elif 'test' in versiondir.lower():
		layer = 'test'
	elif 'part' in versiondir.lower():
		layer = 'test'
	elif 'xray' in versiondir.lower():
		layer = 'xRay'
	elif 'rgb_lights' in versiondir.lower():
		layer = 'RGB_lights'
	elif 'info_graphics_2' in versiondir.lower():
		layer = 'Info_graphics_2'
	elif 'info_graphics' in versiondir.lower():
		layer = 'Info_graphics'
	elif versiondir.startswith('main-fix_'):
		layer = versiondir.split('main-')[1].split('-v')[0]
	elif '-v'in versiondir:
		layer = versiondir[:versiondir.find('-v')]
	elif '_v'in versiondir:
		layer = versiondir[:versiondir.find('_v')]
	else:
		layer = versiondir

	# Only used once or twice on Knutsen:
	for x,y in (('Vol','volume'),('old','test'),('main_v011','main'),('final','main'),
	            ('lightElement','custom_lightElement'),('amandaPass','fix_amandaPass'),
	            ('tankPass','fix_tankPass'), ('v002-main','main'),
	            ('fix_tie_and_west','fix_west_and_tie')):
		if versiondir.endswith(x):
			layer = y
	for x,y in (('v001','main'),):
		if layer == x:
			layer = y

	for end in ('-layer', '-Layer', '-layer', '_v001'):
		if layer.endswith(end):
			layer = layer[:layer.find(end)]

	return layer


# ------------------------------------------------------------------------------
class SearchShotFolder(object):
	EMPTY_DIRS = EMPTY_DIRS
	TOO_SHORT = TOO_SHORT
	TIMING = TIMING
	NEW_FUCKSHITTERS = NEW_FUCKSHITTERS

	def __init__(self, step, shot,
	             projectdir='',
	             renderdir='',
	             path_template='',
	             subdirs=False,
	             metadata = None,
	             search_subdirs = True,
	             isDragNDropHack = False):
		self.step          = step
		self.shot          = shot
		self.shotname      = shot.code
		self.project       = shot.project
		self.projectname   = shot.project.code
		self.seqname       = shot.seqname
		self.versions      = []
		if not isDragNDropHack \
		   and (renderdir or path_template) and 'knerten4' not in renderdir:
			raise Exception('renderdir/path_template')
		self.renderdir     = renderdir
		self.path_template = path_template
		self.subdirs       = subdirs
		self.metadata_qube = metadata
		self.search_subdirs = search_subdirs

		self.metadata = {'projectname':   self.projectname,
		                 'seqname':       self.seqname,
		                 'shotname':      self.shotname,
		                 'cut_in':        shot.cut_in,
		                 'cut_out':       shot.cut_out,
		                 'path_template': self.path_template,
		                 'step':          self.step}


	def get_renderdir(self):
		if self.renderdir:
			LOG.debug('Renderdir: %s' % self.renderdir)
			return self.renderdir
		else:
			if getattr(self.shot, 'path_root', None):
				# TODO: Should we have an option to set the root directly on shots?
				# Only in use on knerten, but expected by shot_menu.setup_path_actions
				LOG.critical('NotImplementedError: Shot.path_root') # breakpoint 2015-12
			else:
				if not self.path_template:
					# Use template system to get the render output path -
					# eg G:/hakkebakke/footage/q001.0/shots/q001.0_s004.0/output_comp/VERSION/q001.0_s004.0_comp_VERSION.%04d.jpeg

					step = 'render' if self.step=='preview' else self.step # cheap ugly hack
					tpl = qversion.get_path_template(self.projectname,
					                                 self.seqname,
					                                 self.shotname,
					                                 step,
					                                 projectdir=self.project.path_root)

					# NEWSTRUCTURE Here we start switching over to the new system.
					# This is gonna be a mess
					if self.step in ('vfx', 'assetsim', 'hairsim'):
						LOG.nag2('Cheap vfx/assetsim hack')
						tpl = tpl.split('/{layer}-VERSION')[0]

					if self.step=='preview':
						# cheap hack, fix soon!
						tpl = tpl.replace('/render/','/preview/')
					self.path_template = tpl

				renderdir = Path(self.path_template.replace('\\','/').split('/VERSION/')[0])
				self.metadata['path_template'] = self.path_template
				#if self.step == 'light': renderdir = renderdir.replace('output_render','output_light')

		LOG.debug('Renderdir: %s' % renderdir)

		if not renderdir.exists():
			# parent of version dir doesn't exist, abort
			LOG.debug('renderdir missing - abort')
			return None
		else:
			return renderdir


##	def find_versiondirs(self):
##		"""Finds all renderdirs for given shot on disk."""
##		# get renderdir template - expected file/dir name, vith VERSION as placeholder
##		# todo: refactor use of project/self.projectdir
##		# eg ...q001.0/shots/q001.0_s004.0/output_render/VERSION/q001.0_s004.0-beauty.%04d.png
##		renderdir = self.get_renderdir()
##		if not renderdir:
##			return None, []
##		subdirs = renderdir.dirs() #[x for x in renderdir.dirs() if 'outline' in x.lower()]
##		return renderdir, subdirs


	def find_versions_on_disk(self,
	                          minimum_length = 1, # project config
	                          get_dates=True,
	                          get_size=True,
	                          dirname_match=''):
		if not self.search_subdirs: # knerten4 take hack, I think
			render_subdirs = self.get_renderdir()
			if not render_subdirs:
				return None
		else:
			# Find children of the main render folder. This ought to be the versions
			if self.step=='water' and self.projectname=='elias':
				elias_water_hack = Path(r'N:\elias\output\water\{0}\shots\{1}'
					            .format(self.seqname, self.shotname))
				if elias_water_hack.exists():
					render_subdirs = Path(elias_water_hack).dirs('preview*')
				else:
					render_subdirs = []
			else:
				renderdir = self.get_renderdir()
				if not renderdir:
					return None
				if self.step=='cache_anim':
					# damnit
					render_subdirs = [Path(renderdir, 'v001/preview')]
				else:
					render_subdirs = renderdir.dirs() # where exactly do we do name matching - maybe have project hooks

					# NEWSTRUCTURE
					if self.step in ('vfx', 'assetsim', 'clothsim', 'hairsim'): # dammit, need a config for this!
						subdirs2 = []
						for subdir in render_subdirs:
							if (subdir / 'preview').exists():
								subdirs2.append(subdir / 'preview')
						render_subdirs = subdirs2
						LOG.nag2('Cheap vfx/assetsim hack 2 - subirs: %s' % ', '.join(render_subdirs))

		if dirname_match:
			if '*' not in dirname_match:
				LOG.warn('dirname_match argument has no wildcards')
			from fnmatch import fnmatch
			matched_dirs = []
			for subdir in render_subdirs:
				if fnmatch(subdir, dirname_match):
					LOG.debug('Matched render folder by name: %s' % subdir.name)
					matched_dirs.append(subdir)
			render_subdirs = matched_dirs

		args = locals().copy()
		del(args['self'])
		LOG.debug('Found %i render folders' % len(render_subdirs))
		self.versions, self.files = \
		    find_versions_on_disk(self.step, metadata=self.metadata, **args)
		return self.versions


@_timing
def	find_versions_on_disk(step,
                          render_subdirs,
                          metadata=None,
                          minimum_length = 1, # dbconfig
                          get_dates=True,
                          get_size=True,
                          exclude_filetypes=None,
                          **swallow):
	""" For example: ::

	  {'exclude_filetypes': None,
	   'get_dates': True,
	   'get_size': True,
	   'metadata': {'cut_in': 1562,
	  	            'cut_out': 1650,
	  	            'path_template': '',
	  	            'projectname': u'hakkebakke',
	  	            'seqname': u'q001.0',
	  	            'shotname': u'q001.0_s004.0',
	  	            'step': 'comp'},
	   'minimum_length': 1,
	   'prnt': True, # not in use
	   'render_subdirs': [Path(u'G:/hakkebakke/footage/q001.0/shots/q001.0_s004.0/output_comp/backup'),
	  	                  Path(u'G:/hakkebakke/footage/q001.0/shots/q001.0_s004.0/output_comp/v001'),
	  	                  Path(u'G:/hakkebakke/footage/q001.0/shots/q001.0_s004.0/output_comp/v001 - Copy')],
	   'step': 'comp'}
	"""
	for k in ('cut_in','cut_out','prnt'):
		if swallow.get(k):
			_debug_raise('Deprecated argument to find_versions_on_disk: %s' % k)

	if not render_subdirs:
		return [], []
	if isinstance(render_subdirs, basestring):
		render_subdirs = [render_subdirs]
	render_subdirs = map(Path, render_subdirs)
	LOG.debug('find_versions_on_disk (%s)' % step)

	fileversions = []
	for i, subdir in enumerate(render_subdirs):
		# Loop through the renderdirs that were discovered by find_versiondirs()
		LOG.info('Scanning %i of %i subdirs: %s' % (i+1, len(render_subdirs), subdir))

		if not subdir.exists():
			LOG.warn('Missing folder: %s' % subdir)
			continue

		tm = time.time()
		files = get_subdir_files(subdir)

		if not files:
			# Add to list of empty folders. This isnt't returned - handle it however you like
			LOG.info('empty subdir: '+subdir)
			EMPTY_DIRS.append(subdir)
			continue

		# extract image sequences from list of files
		imseqs = qpath_imseq.extract_sequences(files,
		                                       minimum_length = minimum_length,
		                                       get_size = get_size,
		                                       get_date = get_dates,
		                                       exclude_filetypes = exclude_filetypes)

		if not imseqs:
			#PR INT('no imseqs found (%i files)'  % len(files)flush=)
			continue
		fileversion = extract_filesystem_version(imseqs, step, metadata)

		if fileversion:
##			_check_version_errors(fileversion, step)
			fileversions.append(fileversion)
			LOG.info(('Found %i files - fullres: %i, proxy: %i' \
			          % (len(files),
			             fileversion._fullres and len(fileversion._fullres[0].files) or 0,
			             fileversion._proxy   and len(fileversion._proxy[0].files)   or 0)))

##		check_errors = [v for v in fileversions \
##	                    if not any([x in v.code.lower() for x in ('error','x00','test','trash')])]
##		for v in check_errors:
##			while '#2:Missing fullres' in v.errors and self.step in ('animatic','layout','block','anim'):
##				v.errors.pop(v.errors.index('#2:Missing fullres'))

##		# DEPRECATE? Assert fileversions are alphabetical/chronologically the same. This byust be done within each layer
##		#versions_by_name = sorted(check_errors, key=lambda v: v.code)
##		#versions_by_name.reverse()
##		versions_by_date = sorted(check_errors, key=lambda v: v.dates['newest'])
####		if versions_by_name != versions_by_date:
####			for v in fileversions:
####				v.errors.insert(0, '#1:Alphabetical/chronological order mismatch')

	LOG.important('Found %i fileversions: %s'
	              % (len(fileversions), ', '.join([Path(x.path_base).stem for x in fileversions])))
	return fileversions, files

@_timing
def get_subdir_files(subdir):
	import qshot.lib.qpath._scandir.scandir as scandir
	scanner = scandir.scandir(subdir)
	files = [x for x in scanner]
	return files

##@_timing
def extract_filesystem_version(imseqs, step='',
                               metadata=None,
                               version_class=None, extract_passes=True):
	"""Extracts version from a list of image sequences (``qpath.imseq.Imseq``),
	or a list of files.

	Returns a list of `qpath.imseq.FileSystemVersion`` objects, unless an alternate
	``version_class`` is passed.

	NOTE: We are assuming that the current folder only contains ONE version for ONE shot
	"""
	# TODO: Handle multiple versions per folder?

##	LOG.debug(str(locals())) unicode!
	if not imseqs:
		raise ValueError('no imseqs')

	if not isinstance(imseqs, (list,tuple)):
		raise TypeError('imseqs')

	# Make sure that all passed file belong to the same folder
	parentdirs = [os.path.dirname(imq.files[0].path) for imq in imseqs]

	if len(set(parentdirs))>1:
		raise ValueError('All image sequences must belong to the same folder')
	del(parentdirs, imq)

	# User must have passed list of files, not list of Imseqs
	if isinstance(imseqs[0], basestring):
		raise TypeError('Expected list of image sequences; got list of strings')

	name = os.path.basename(os.path.dirname(imseqs[0].files[0].path))

	if step in ('light', 'render', 'preview'):
		if extract_passes:
			# Qvisten specific - extract render passes based on file name
			imseqsss = imseqs[:]
			render_passes, beauty = extract_render_passes(imseqs)
		else:
			render_passes, beauty = None, None, imseqs

		if not beauty:
			# Probably some strangely named shot, so use whichever files were found
			# N:\elias\footage\q061.0\shots\q061.0_s034.0\output_render\custom_normal-v002
			# only filename: q061.0_s034.0-custom_normal-v002.8501.exr
			beauty = [imseqs[0]] # damnit
		version = qversion.FileSystemVersion('code', 'name',
		                                     beauty, render_passes,
		                                     metadata = metadata)
	else:
		version = qversion.FileSystemVersion('CODE', name, imseqs,
		                                     metadata=metadata)

	return version

##def _check_version_errors(version, step):
##	"""Collect SOME of the errors on the ImSeq instance. This Is a mess"""
##	if not version.equal_length: # all imseqs inside folder are same length
##		# TODO: Missing frames when length mismatch
##		version.errors.append('#1:Fullres/proxy different length')
##
####	if version.missing_frames:
####		version.errors.append('#1:Missing %i frames' % len(version.missing_frames))
##
##	# version.overshoot tells us imseq is longer than length specified in metadata,
##	# but that's just gonna give too many errors due to handles etc, so skip it
####	if version.overshoot and 'animatic' not in step:
####		version.errors.append('#2:Too many frames')
##
##	if version.metadata['projectname']=='hakkebakke' and step=='comp':
##		# hakkebakke hack
##		if 'exr' not in version.filetypes:
##			version.errors.append('#5:Missing exr')
##	else:
##		# solan/pelle hack
##		for i, e in enumerate(version.errors):
##			if e == '#2:Missing proxy':
##				if version.filetypes==['png']:
##					version.errors[i] = '#5:Missing fullres'

@_timing
def extract_render_passes(imseqs):
	"""Extract passes (beauty, zdepth, etc) from a list of image sequence"""
	id_passes, render_passes, beauty = None, None, None
	#2015-11-30 - extract passes no matter what? Here we're checking if a beauty exists first. Not sure
	# temp fix for outline
	if any(['beauty' in imq['name'] for imq in imseqs])\
	   or any(['outline' in imq['name'] for imq in imseqs]):
		id_passes = {}
		render_passes = {}
		beauty = []

		for imq in imseqs:
			chunks = imq['files'][0].name.split('.')
			passname = chunks[-3].split('-')[-1]
			if passname=='beauty':
				beauty.append(imq)
			else:
				render_passes.setdefault(passname, [])
				render_passes[passname].append(imq)

	elif 'qshot-dev' in __file__:
		# Let's see if we ever hit this
		# Well, we finally did on N:\elias\footage\q061.0\shots\q061.0_s034.0\output_render\custom_normal-v002
		# Folder contains q061.0_s034.0-custom_normal-v002.8501.exr - no beauty
		id_passes = {}
		render_passes = {}
		beauty = []

		for imq in imseqs:
			chunks = imq['files'][0].name.split('.')
			passname = chunks[-3].split('-')[-1]
			if passname=='beauty':
				beauty.append(imq)
			else:
				render_passes.setdefault(passname, [])
				render_passes[passname].append(imq)
		#if render_passes:
		#	raise Exception('render_passes')

	return render_passes, beauty

##if __name__=='__main__':
##	imseqs = [
##	    {'name': 'render_v001-beauty',
##	     'files': [('/project/render-beauty.%04d.exr' % i) for i in range(20)]},
##	    {'name': 'render_v001-zdepth',
##	     'files': [('/project/render-zdepth.%04d.exr' % i) for i in range(20)]},
##	    {'name': 'render_v001-aov',
##	     'files': [('/project/render-aov.%04d.exr' % i) for i in range(20)]},
##	]
##	render_passes, beauty = extract_render_passes(imseqs)
##	assert len(render_passes)==2
##	assert len(beauty)==1


##		# TODO: Total change how to set path_root, path_full. Just chipping off drive is meaningless
##		v.path_root, v.path_base = path_rot_hackySchmacky(v.path_root, v.path_base)


##@_timing
def _make_path_relative(projectdir, path_full):
	path_root = projectdir
	path_full = path_full.replace('\\','/')
	if path_root not in path_full:
		path_root = ''
		path_base = path_full
	else:
		path_base = path_full.replace(projectdir, '')
		if path_root.endswith('/'):
			path_root = path_root[:-1]
		if path_base.startswith('/'):
			path_base = path_base[1:]

	# oh but what the FUCK, man. Fix this bug. Using path_full above, and that HAS extension
	for ext in FILETYPES:
		path_base = path_base.replace('.'+ext, '.%s')
	return path_root, path_base

RENAME_VERSIONS = False
@_timing
def save_versions(projectdir,
                  versions_on_disk,
                  db_versions = None,
                  code = None,
                  name = None,
                  layer = None,
                  step = None,
                  project = None,
                  sequence = None,
                  shot = None,
                  take = None,
                  master = False,
                  commit = True,
                  isDragNDropHack = False):
	# pr int '\n'.join(v.path_full for v in versions_on_disk)
	args = locals().copy()


##	LOG.info(u'save_versions(**'+unicode(locals())+')',
##          error_text='save_versions(**UNICODE ERROR)',
##          flush=True)

	db_versions_new = []
	db_versions_updated = []

	if not isinstance(db_versions, dict):
		# todo 2014-10-03 normalize, use some qpath.compare function?
		# fixed Alvaro bug (orphan versions)
		db_version_dict = {}
		for v in db_versions:
			if not v.path_base:
				LOG.warn('VERSION ERROR: %s' % v)
			else:
				db_version_dict[v.path_base.lower()] = v
		#dict((v.path_base.lower(), v) for v in db_versions)
	else:
		db_version_dict = db_versions
	del(db_versions)

	for v in versions_on_disk:
		v.path_root, v.path_base = _make_path_relative(projectdir, v.path_full)

		# todo 2014-10-03 normalize, use some qpath.compare function?
		db_version = db_version_dict.get(v.path_base.lower())
		if not step:
			# pretty sure FileSystemVersion no longer has step attr
			step = getattr(v, 'step', 'STEP')
		if step == 'light':
			step = 'render'

		if db_version is None:
			LOG.important('Create new version')
			# 2015-02-27: only set code,layer,step,project shot etc on NEW versions
			if isDragNDropHack:
				code = Path(versions_on_disk[0].files[0]).splitnum('%', True).name
				name = code
				layer = 'unknown'
			name, code, layer = args['name'],args['code'],args['layer']
			if (name,code,layer) == (None, None, None):
				name, code, layer = CODE(v.metadata['projectname'], step,
				                         v.metadata['shotname'], v.path_base)
			db_version_args = dict(code = code,
			                       name = name,
			                       layer = layer,
			                       step = step,
			                       project = project,
			                       sequence = sequence,
			                       shot = shot,
			                       take = take)
			db_version = Version(**db_version_args)
			db_version.__NEW__ = True
			db_versions_new.append(db_version)
			NEW_FUCKSHITTERS.append(db_version)

			LOG.important(("CREATE VERSION: code='{code}', layer='{layer}', step='{step}',"
			               " project='{project.code}', shot='{shot.code}', take={take}")
			              .format(**db_version_args))
			del(db_version_args)

			if commit:
				Version.session.add(db_version)
		else:
			LOG.important('Update version %s' % db_version)
			if RENAME_VERSIONS \
			   and any([x in db_version.code for x in ('assetsim', 'clothsim', 'hairsim')]):
				name, code, layer = CODE(v.metadata['projectname'], step,
				                         v.metadata['shotname'], v.path_base)
				db_version.code = code

			# solan 5k version name fix
			if '5k' in db_version.code and '5k' not in v.path_base:
				db_version.code = db_version.code.replace('_5k','')

			db_version.__NEW__ = False
			db_versions_updated.append(db_version)

			# hackety splat - still fixing water
			if step=='water':
				db_version.name, db_version.code, db_version.layer = \
				    CODE(v.metadata['projectname'], 'water', v.metadata['shotname'], v.path_base)

		version_args = dict(days         = len(v.dates['days']),
		                    source_out   = v.end, # clean up!
		                    #equal_length = v.equal_length,
		                    _errors      = v.errors,
		                    _filetypes   = v.filetypes, #!!!
		                    length       = v.length, #!
		                    missing_frameranges = v.missing_frameranges,
		                    path_root    = v.path_root,
		                    path_base    = v.path_base,
		                    source_in    = v.start,
		                    size         = v.size,
		                    # why did I do this
		                    #master       = [False, True][master is True],
		                    age_difference = v.dates['age_difference'].seconds)

		UPDATES = []
		if not sequence and shot:
			if db_version.sequence_id != shot.sequence_id:
				version_args['sequence_id'] = shot.sequence_id
				UPDATES.append(['sequence_id', shot.sequence_id])

		if os.getenv('QBJOBID'):
			if db_version.comment:
				comments = db_version.comment.split(';')
			else:
				comments = []
			comments.append('job:%s' % os.getenv('QBJOBID'))
			version_args['comment'] = ';'.join(sorted(set(comments)))

		if 'sequence' in version_args and 'sequence_id' in version_args and not sequence:
			# old bugfix - what the hell is this for
			del(version_args['sequence'])

		if v.dates['newest']: # str(v.dates['newest']).split('.')[0], str(db_version.newest)
			if not db_version.__NEW__\
			   and project.code=='elias'\
			   and v.dates['newest'].date() in (dt.date(2016, 9, 26), dt.date(2016, 9, 27)):
				if '#6:Wrong Date' not in version_args['_errors']:
					version_args['_errors'].append('#6:Wrong Date')
			elif not db_version.newest \
			     or (v.dates['newest'].strftime('%Y-%m-%d %H.%M.%S')\
			         != db_version.newest.strftime('%Y-%m-%d %H.%M.%S')):
				db_version.newest = v.dates['newest']
				UPDATES.append(('newest', v.dates['newest']))

		if v.dates['oldest']: # str(v.dates['oldest']).split('.')[0], str(db_version.oldest)
			if not db_version.__NEW__\
			   and project.code=='elias'\
			   and v.dates['oldest'].date() in (dt.date(2016, 9, 26), dt.date(2016, 9, 27)):
				if '#6:Wrong Date' not in version_args['_errors']:
					version_args['_errors'].append('#6:Wrong Date')
			elif not db_version.oldest \
			     or (v.dates['oldest'].strftime('%Y-%m-%d %H.%M.%S')\
			         != db_version.oldest.strftime('%Y-%m-%d %H.%M.%S')):
				db_version.oldest = v.dates['oldest']
				UPDATES.append(('oldest', v.dates['oldest']))

		if 'solan2' not in v.path_base:
			if v.render_passes:
				passes = ','.join(sorted(v.render_passes.keys()))
			else:
				passes = ''
			if db_version._render_passes != passes:
				# todo: Something has changed with sm render passes (X1, X2)
				if not (str(db_version._render_passes).startswith('X')\
				        and passes in ('',None)):
					if db_version._render_passes not in (None,'') \
					   or passes not in ('',None):
						UPDATES.append(('render_passes', passes))
						db_version._render_passes = passes

		for key, value in version_args.items():
			if key in ('_errors', '_filetypes'):
				#if value:
				if db_version[key] != ','.join(value)\
				   and not (not db_version[key] and not value):
					db_version[key] = value
				#elif db_version[key] is not None:
				#	db_version[key] = None
			else:
				value_db = db_version[key];SARDIN=key,value
				if value_db != value:
					db_version[key] = value
					if key != 'master'\
					   and (value not in (None,'') or value_db not in (None,'')):
						UPDATES.append((key,value))

		if UPDATES and db_version.id:
			keys_values = ['%s=%s' % (key,value) for (key,value) in sorted(UPDATES)]
			if not db_version.__NEW__:
				LOG.important('UPDATED %s' % db_version)
			LOG.info('    %s' % ', '.join(keys_values))

	versions = db_versions_new + db_versions_updated
	if not versions:
		return [],[]
	set_master(versions, step, take)

	if commit:
		Version.session.commit()
	if db_versions_new:
		SAVED_NEW.extend(db_versions_new)

##		LOG.info('\n'.join(['[SCAN_VERSIONS] Created %s' % v for v in db_versions_new]))

	return db_versions_new, db_versions_updated

@_timing
def set_master(versions, step, take=None, commit=False):
	if step=='water': # project specific hack - elias
		layers_high = sorted([v for v in versions if v.layer=='preview_high'])
		layers_low  = sorted([v for v in versions if v.layer=='preview_low'])
		for v in layers_high:
			v.master = False
		for v in layers_low:
			v.master = False
		if layers_high:
			layers_high[-1].master = True
		elif layers_low:
			layers_low[-1].master = True
		return

	shot_ids = [v.shot_id for v in versions]
	shot_ids = [v.shot_id for v in versions if v.shot_id is not None]
	if len(set(shot_ids)) > 1:
		raise qshot.ArgumentError('Versions belong to more than one shot')

	versions = sorted(versions, key=lambda x: x.code)
	versions.reverse()

	if step == 'render':
		exclude = ('purge','purged','omt','missing')
		# todo, master per layer
		found_master = False
		current_master = None
		main_versions = [v for v in versions if v.layer == 'main']
		extra_layers = [v for v in versions if v.layer != 'main']

		if any([v.master is True for v in extra_layers]):
			for v in extra_layers:
				LOG.info('set_master: Version is master, but is not master layer: %s' % v)
				v.master = False

##		real_versions = [v for v in main_versions
##		                 if v.status not in exclude]
##		if real_versions and not real_versions[0].master:
##			print 'Last not master',v
##			v
##		del(real_versions)

		if all([v.status in ('purge','purged','omt','missing') for v in main_versions])\
		   and not any([v.master for v in main_versions]):
			if main_versions:
				LOG.info('set_master: All master layer versions are purge/omit; use last one: %s' % v)
				# silly man, maybe there ISNT any main folder - knutsen q087.0_s029.0
				main_versions[0].master = True
				if commit:
					Version.commit()
			else:
				LOG.info('set_master: Found no master versions on shot %s' % versions[0].shot_id)

			return

		for v in main_versions:
			if v.layer == 'main':
				if v.status in ('purge','purged','omt','missing'):
					if v.master:
						LOG.info('set_master: Unset master on version with status %s: %s)' % (v.status,v))
				else:
					if found_master:
						if v.master is True:
							LOG.info('set_master: Unset old master on %s; new master is %s' % (v, current_master))
							v.master = False
					else:
						# first decent version
						# todo: check length
						if v.master in (False, None):
							LOG.info('set_master: Set MASTER: %s' % v)
							v.master = True
						found_master = True
						current_master = v
##			elif v.master is True:
##				print 'not main:   %s (status/master: %s/%s>False)' % (v, v.status,v.master)
##				v.master = False
	else:
		if versions[0].project.technique.lower() == 'stop motion' and take:
			# Always set master version to the main take.
			# Bug on solan3/q001.0_s004.7: anim2 was main but omitted
			try:
				versions[0].master = take.main
			except:
				LOG.info('set_master: Failed to set version.master to Take.main (%s)' % take.main)
			#if 'anim1' in versions[0].code or step=='comp':
			#	versions[0].master = True
		elif v.step=='sim':
			versions[0].master = None
		else:
			if not versions[0].master:
				versions[0].master = True # hnggggh, takes
	if commit:
		Version.commit()



@_timing
def scan_sequence(projectname, step='', seqname='', shotnames=None, callback=None):
	# find given project in db
	project = api.resolve('Project', projectname)

	if shotnames and isinstance(shotnames, basestring):
		shotnames = [shotnames]
	if shotnames == ['']:
		shotnames = []

	# find ALL versions belonging to project. TODO: Restrict to given shots

	db_versions = m.Version.query().filter(m.Version.project==project,
	                                       m.Version.step==step)

	if shotnames:
		shot_ids = m.Shot.query(m.Shot.id).filter(m.Shot.project==project,
		                                          m.Shot.code.in_(shotnames))
		shot_ids = [s[0] for s in shot_ids]
		db_versions.filter(m.Version.shot_id.in_(shot_ids))
	db_versions = dict((v.path_base, v) for v in db_versions.all())

	# find ALL seqs belonging to project. TODO: Restrict to given shots
	seqs = m.Sequence.query(joinedload=['shots'])\
	    .filter(m.Sequence.project==project)
	if seqname:
		seqs = seqs.filter(m.Sequence.code==seqname)
	# todo: limit seq query if shotnames

	seqs = seqs.order_by(m.Sequence.code).all()

	found_versions = [] # only used for return
	for seq in seqs:
		# run scan_sequence on each seq
		updated_and_new_versions = scan_sequence(project, step, seq,
		                                         db_versions, shotnames,
		                                         callback=None)
		if updated_and_new_versions:
			found_versions.extend(updated_and_new_versions)

	return found_versions

MORE_THAN_ONE = []

@_timing
def scan_shot(project,
              shot,
              step,
              create_thumbnails=False,
              refresh_thumbnail=False,
              callback_before=None,
              callback_after=None,
              metadata = None,

              # only tested with knerten4 takes
              renderdir = r'',
              search_subdirs = True,
              isDragNDropHack = False):
	"""Search a single shot for new versions of given step (anim, render, comp) etc"""
	printdata = locals().copy()
	for k in ('project', 'shot'):
		printdata[k] = printdata[k]['code'] \
	        if (printdata[k] and not isinstance(printdata[k], basestring)) else project
	msg = (u"scan_shot(project='{project}', shot='{shot}, step={step}),"
           u" renderdir='{renderdir}'").format(**printdata)
	LOG.important(msg)
	del(printdata, msg)

	# --------------------------------------------------------------------------
	tm = time.time()

	# Resolve name strings, id ints, dicts to db_records, or use given db_record
	project = api.resolve('Project', project)
	shot = api.resolve('Shot', shot,
	                   project=project, joinedload=['versions'])
	if not project:
		project = shot.project


	if callable(callback_before):
		callback_before(shot)
	LOG.info('Resolved project: %s' % project)
	LOG.info('Resolved shot: %s' % shot)

	# do the scan
	scanner = SearchShotFolder(step, shot, metadata=metadata,
                               renderdir = renderdir,
                               search_subdirs = search_subdirs,
                               isDragNDropHack = isDragNDropHack)

	versions_on_disk = scanner.find_versions_on_disk()#dirname_match='*main-v013')
	sys.stdout.flush()

	if not versions_on_disk:
		LOG.info('No versions on %s' % shot)
		return []

	if len(versions_on_disk)>1:
		MORE_THAN_ONE.append((shot, versions_on_disk))

	# save versions on current shot
	db_versions_new, db_versions_updated = \
	    save_versions(projectdir = project.path_root,
	                  versions_on_disk = versions_on_disk,
	                  db_versions = shot.versions,
	                  step = step,
	                  project = project,
	                  sequence = shot.sequence,
	                  shot = shot,
	                  isDragNDropHack = isDragNDropHack)
	sys.stdout.flush()
##	for v in db_versions_new + db_versions_updated:
##		LOG.info('%s %s, %s files' % (v, v.newest, v.length))
##
##	LOG.info('Updated Qshot versions on %s %s in %s seconds' \
##	      % (shot.code, step, round(time.time()-tm,1)))

	if callable(callback_after):
		callback_after(shot, db_versions)

	if create_thumbnails or refresh_thumbnail:
		import qshot.thumbnail_party as thumbnail_party
		for version in db_versions:
			LOG.debug('Call create_filmstrip')
			thumbnail_party.create_filmstrip([version],
				                             refresh=refresh_thumbnail)
			sys.stdout.flush()

	return db_versions_new + db_versions_updated

def _VERSION_DROP_HACK_(shot, dropped):
	scan_shot(project=shot['project'], shot=shot,
	          step=None, create_thumbnails=True,
	          renderdir = dropped,
	          search_subdirs=False, # hm - maybe a gui option for this, or a separate batch function
	          isDragNDropHack=True)

if __name__=='__main__':
	LOG.info('scan_shot start')
	scan_shot(*sys.argv[1:])
'''
import sys, time
# Ugly ass brute-force hack. Just use Qshot 3

sys.path.insert(0, r'C:\qvisten_pipeline\qshot\qshot-3.5-alpha')
import qshot35.entities.version.scan_folders4 as qs3_scan_folders4

if __name__=='__main__':
	qs3_scan_folders4.scan_shot(*sys.argv[1:])
