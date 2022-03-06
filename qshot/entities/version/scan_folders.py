# -*- coding: utf-8-*-

"""Creates versions in Qshot by scanning a folder structure, looking for image sequneces.
This is fairly tied up to the Qvisten pipeline."""
from __future__ import print_function

SAVED_NEW = []
import os, sys, time
import datetime as dt
import socket
import warnings

if __name__=='__main__':
	import os, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del imp, startup

	import _qshot_bootstrap
	#_qshot_bootstrap.STDOUT_TO_LOGGING = True
	_qshot_bootstrap.setup_logging(level=20,
	                               add_socket_handler=True,
	                               add_stdout_handler=True,
	                               format_template='%(levelname)6s: %(funcName)s: %(message)s')

	import qshot
	if qshot.DEBUGMODE:
		try:
			import qshot.lib.debug as debug
			debug.wing()
		except:
			pass

import qshot
import _qshot_bootstrap
from qshot import Path
from qshot.sql.model import Version
import qshot.api._base as api
import qshot.entities.version.version as qversion
import qshot.lib.qpath.imseq_fast as qpath_imseq
from qshot.lib.qpath import scandir
import qshot.sql.model as m
import qshot.thumbnail

from qshot import loggers
LOG = loggers.getLogger(__name__)
LOG.info(__file__)
FILETYPES = ('exr', 'dpx', 'jpg', 'jpeg', 'png',
             'tga',  'cr2', 'nef', 'arw', 'tif', 'tiff') #  todo: move to config

EMPTY_DIRS = []
TOO_SHORT = []
TIMING = {}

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

print(sys.argv[1:])

def CODE(projectname, step, shotname, path):
	"""	Big and messy function that figures out the name, code and layer for given
	version. This contains a lot of obsolete code from Knutsen, and needs a
	big cleanup as soon as possible"""
	if step in ('cache_anim', 'assetsim', 'hairsim', 'clothsim', 'slap'):
		path = Path(path)
		version, name, layer = path.split('/')[-3], path.stem.split('.%0')[0], 'main'
		if step=='cache_anim' and 'spline' in path:
			name = name.replace('cache_anim',  'cache_anim-step_vs_spline')
			layer = 'step_vs_spline'
		return version, name, layer

	path = unicode(path.replace('\\','/'))
	if step=='[step]':
		path = path.split('.%')[0].split('_%')[0].split('%')[0]
		code = Path(path).name
		return code, code, ''

	path = Path(path)
	versiondir = path.fslash.split('/')[-2]

	layer = extract_layer_name(projectname, step, shotname, path, versiondir)

	if versiondir.startswith(step+'-v'):
		code = '%s_%s' % (shotname, versiondir)
	else:
		code = '%s_%s_%s' % (shotname, step, versiondir)
	return versiondir, code, layer

def extract_layer_name(projectname, step, shotname, path, versiondir):
	if step not in ('render','color2d') and versiondir.startswith('v') and len(versiondir)==4:
		# comp only has v00x as folder name
		# playblasts do too, but apperently that's set elsewhere as well
		return 'main'

	if versiondir.startswith('custom'):
		layer = versiondir.split('-v')[0] # breakpoint 2016-10-25
		# pretty sure we have a bug here - should be elif below
	if 'test' in versiondir.lower():
		layer = 'test'
	elif '-v'in versiondir:
		layer = versiondir[:versiondir.find('-v')]
	elif '_v'in versiondir:
		layer = versiondir[:versiondir.find('_v')]
	else:
		layer = versiondir

	for x,y in (('v001','main'),):
		if layer == x:
			layer = y

	for end in ('-layer', '-Layer', '-layer', '_v001'):
		if layer.endswith(end):
			layer = layer[:layer.find(end)]

	return layer


# -----------------------------------------------------------------------------
""" ::

   scan_shot > HackyPathCrappy (SF) > SF.run()
                                          SF.get_renderdir() > qversion.get_path_template() # returns render_dir
                                          SF.get_renderdir() > SF.get_subdirs(render_dir) #
                                          SF.run2() > find_versions_on_disk() |
                                                                              |
                                                <-----------------------------|
            find_versions_on_disk(subdirs)
                        get_subdir_files(subdir)
                              scandir(subdir)
						qpath_imseq.extract_sequences()
						extract_filesystem_version() - returns qversion.FileSystemVersion
"""

class UglyCodeNeedsToDie(object):
	EMPTY_DIRS = EMPTY_DIRS
	TOO_SHORT = TOO_SHORT
	TIMING = TIMING

	def __init__(self, step, shot,
	             projectdir='',
	             renderdir='',
	             path_template='',
	             subdirs=False,
	             metadata = None,
	             search_subdirs = True,
	             isDragNDropHack = False):
		self.step          = step
		self._shot          = shot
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
		self._subdirs       = subdirs
		self._metadata_qube = metadata
		self.search_subdirs = search_subdirs

		self.metadata = {'projectname':   self.projectname,
		                 'seqname':       self.seqname,
		                 'shotname':      self.shotname,
		                 'cut_in':        shot.cut_in,
		                 'cut_out':       shot.cut_out,
		                 'path_template': self.path_template,
		                 'step':          self.step}
if 1:
	def get_renderdir(projectname, seqname, shotname, projectdir, step,
					  path_template='', check_exists=True):
		self = qshot.sdict(**locals())
		self.metadata = {}

		if 1:
			if not self.path_template:
				# Use template system to get the render output path -
				# eg G:/hakkebakke/footage/q001.0/shots/q001.0_s004.0/output_comp/VERSION/q001.0_s004.0_comp_VERSION.%04d.jpeg

				step = 'render' if self.step=='preview' else self.step # cheap ugly hack
				tpl = qversion.get_path_template(self.projectname,
			                                     self.seqname,
			                                     self.shotname,
			                                     step,
			                                     projectdir=projectdir)

				#"N:\knutsen2 \output\assetsim\q015.0\shots\q015.0_s001.0\main-v001\preview\q015.0_s001.0-assetsim-main-v001.00976.jpg"
				# NEWSTRUCTURE Here we start switching over to the new system.# This is gonna be a mess
				if self.step in ('vfx', 'assetsim', 'hairsim', 'clothsim'):
					LOG.nag2('Cheap vfx/assetsim hack')
					tpl = tpl.replace('\\','/').split('/{layer}-VERSION')[0] # KILL ME!

				if self.step=='preview':
					# cheap hack, fix soon! (January 19, 2018)
					tpl = tpl.fslash.replace('\\','/').replace('/render/','/preview/')
				self.path_template = tpl

			renderdir = Path(self.path_template.replace('\\','/').split('/VERSION/')[0])
			self.metadata['path_template'] = self.path_template

		LOG.debug('Renderdir: %s' % renderdir)

		if check_exists and not renderdir.exists():
			# parent of version dir doesn't exist, abort
			return None
		else:
			return renderdir
"""
	def find_subdirs(self,
					 minimum_length = 1, # project config
					 get_dates=True,
					 get_size=True,
					 dirname_match=''):

		Search for render subfolders

		#if not self.search_subdirs: # knerten4 take hack, I think
		#	render_subdirs = self.get_renderdir()
		#	if not render_subdirs:
		#		return None
		#else:
		# 2022: This part is reeeeeally hacky and will be completely rewritten

		## Find children of the main render folder. This ought to be the versions
		#if not self.renderdir:
		#	self.get_renderdir()
		#if not renderdir:
		#	return None
		subdirs = get_subdirs(renderdir, dirname_match)
		#return self.find_versions_on_disk2(self._SUBDIRS)
		return renderdir, self._subdirs
"""
if 1:
	def get_subdirs(step, renderdir, dirname_match):
		# Splitting find_versions_on_disk() into several functions but doing it in
		# this ugly way to preserve diffing until refactor is done
		if 1:
			if step=='cache_anim':
				# damnit
				render_subdirs = [Path(renderdir, 'v001/preview')]

				# Also add Raymond's new spline thing (kardemomme 2021)
				render_subdirs.append(Path(renderdir, 'step_vs_spline/v001/preview'))

			else:
				render_subdirs = renderdir.dirs() # where exactly do we do name matching - maybe have project hooks

				# NEWSTRUCTURE
				if step in ('vfx', 'assetsim', 'clothsim', 'hairsim'): # dammit, need a config for this!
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
		return render_subdirs

##	def find_versions_on_disk2(self, render_subdirs):
##		args = locals().copy()
##		del(args['self'])
##		LOG.debug('Found %i render folders' % len(render_subdirs))
##		self.versions, self._FILES = \
##		    find_versions_on_disk(self.step, metadata=self._METADATA, **args)
##		return self.versions

@_timing
def	find_versions_on_disk(step,
                          render_subdirs,
                          metadata=None,
                          minimum_length = 1, # dbconfig
                          get_dates=True,
                          get_size=True,
                          exclude_filetypes=None):
	""" For example: ::

	  {'exclude_filetypes': None,
	   'get_dates': True,
	   'get_size': True,
	   'metadata': {'path_template': '',
		            'projectname': u'hakkebakke',
		            'seqname': u'q001.0',
		            'shotname': u'q001.0_s004.0',
		            'step': 'comp'},
		'minimum_length': 1,
		'render_subdirs': [Path(u'G:/hakkebakke/footage/q001.0/shots/q001.0_s004.0/output_comp/backup'),
		                  Path(u'G:/hakkebakke/footage/q001.0/shots/q001.0_s004.0/output_comp/v001'),
		                  Path(u'G:/hakkebakke/footage/q001.0/shots/q001.0_s004.0/output_comp/v001 - Copy')],
	   'step': 'comp'}
	"""
	if not render_subdirs:
		raise TypeError('render_subdirs')
	if isinstance(render_subdirs, basestring):
		render_subdirs = [render_subdirs]
	render_subdirs = map(Path, render_subdirs)

	fileversions, files = [], []
	for i, subdir in enumerate(render_subdirs):
##		# Loop through the renderdirs that were discovered by find_versiondirs()
		LOG.notice('Scanning %i of %i subdirs: %s' % (i+1, len(render_subdirs), subdir))

		if not subdir.exists():
			LOG.warn('Missing folder: %s' % subdir)
			continue

		scanner = scandir(subdir)
		files = [x for x in scanner]

		if not files:
			# Add to list of empty folders. This isnt't returned - handle it however you like
			LOG.info('empty subdir: '+subdir)
			EMPTY_DIRS.append(subdir)
			continue

		# Suddenly the server started returning files in none-alphabetical order!
		# This has been fixed, but just in case...
		files = sorted(files, key=lambda f: unicode(f))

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
			##_check_version_errors(fileversion, step)
			fileversions.append(fileversion)
			LOG.info(('Found %i files - fullres: %i, proxy: %i' \
			          % (len(files),
			             fileversion._fullres and len(fileversion._fullres[0].files) or 0,
			             fileversion._proxy   and len(fileversion._proxy[0].files)   or 0)))
	LOG.important('Found %i fileversions: %s'
	              % (len(fileversions), ', '.join([Path(x.path_base).stem for x in fileversions])))
	return fileversions, files

def extract_filesystem_version(imseqs, step='',
                               metadata=None,
                               version_class=None, extract_passes=True):
	'''Extracts version from a list of image sequences (``qpath.imseq.Imseq``),
	or a list of files.

	Returns a list of `qpath.imseq.FileSystemVersion`` objects, unless an alternate
	``version_class`` is passed.

	NOTE: We are assuming that the current folder only contains ONE version for ONE shot
	'''
	# TODO: Handle multiple versions per folder?
	# TODO: ImSeq, this and FileSystemVersion need merging 2019-04-24

	if not imseqs:
		raise ValueError('no imseqs')

	if not isinstance(imseqs, (list,tuple)):
		raise TypeError('imseqs')

	# Make sure that all passed file belong to the same folder
	parentdirs = [os.path.dirname(imq.files[0]) for imq in imseqs]

	if len(set(parentdirs))>1:
		raise ValueError('All image sequences must belong to the same folder')
	del(parentdirs, imq)

	# User must have passed list of files, not list of Imseqs
	if isinstance(imseqs[0], basestring):
		raise TypeError('Expected list of image sequences; got list of strings')

	name = os.path.basename(os.path.dirname(imseqs[0].files[0]))

	if step in ('light', 'render', 'preview'):
		if extract_passes:
			# Qvisten specific - extract render passes based on file name
			imseqsss = imseqs[:]
			render_passes, beauty = extract_render_passes(imseqs)
		else:
			render_passes, beauty = None, None, imseqs

		if not beauty:
			# probably some strangely named shot, so use whichever files were found
			beauty = [imseqs[0]]
		version = qversion.FileSystemVersion('code', 'name',
		                                     beauty, render_passes,
		                                     metadata = metadata)

	else:
		version = qversion.FileSystemVersion('CODE', name, imseqs,
		                                     metadata=metadata)


	return version

def extract_render_passes(imseqs):
	"""Extract passes (beauty, zdepth, etc) from a list of image sequence"""
	render_passes, beauty = None, None
	#2015-11-30 - extract passes no matter what? Here we're checking if a beauty exists first. Not sure
	# temp fix for outline
	if any(['beauty' in imq.name for imq in imseqs])\
	   or any(['outline' in imq.name for imq in imseqs]):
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

	elif qshot.DEV:
		# Let's see if we ever hit this
		# Well, we finally did on N:\elias\footage\q061.0\shots\q061.0_s034.0\output_render\custom_normal-v002
		# Folder contains q061.0_s034.0-custom_normal-v002.8501.exr - no beauty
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

	return render_passes, beauty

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
                  rotate = 0,
                  commit = True,
                  isDragNDropHack = False):
	args = locals().copy()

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
		qshot.wing()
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

			LOG.important(("CREATE VERSION: code='{code}', layer='{layer}', step='{step}',"
			               " project='{project.code}', shot='{shot.code}', take={take}")
			              .format(**db_version_args))
			del(db_version_args)

			if commit:
				Version.session.add(db_version)

		else:
			LOG.important('Update version %s' % db_version)
			db_version.__NEW__ = False
			db_versions_updated.append(db_version)

		version_args = dict(
						source_out   = v.end,
						_errors      = v.errors,
						_filetypes   = v.filetypes,
						length       = v.length,
						missing_frameranges = v.missing_frameranges,
						path_root    = v.path_root,
						path_base    = v.path_base,
						source_in    = v.start,
						size         = v.size,
						rotate       = rotate
						)
		if db_version.path_movie and 'mov' not in version_args['_filetypes']:
			version_args['_filetypes'].append('mov')

		UPDATES = []
		if not sequence and shot:
			if db_version.sequence_id != shot.sequence_id:
				version_args['sequence_id'] = shot.sequence_id
				UPDATES.append(['sequence_id', shot.sequence_id])

		if 'sequence' in version_args and 'sequence_id' in version_args and not sequence:
			# old bugfix - what the hell is this for
			del(version_args['sequence'])

		if v.dates['newest']: # str(v.dates['newest']).split('.')[0], str(db_version.newest)
			if not db_version.newest \
			   or (v.dates['newest'].strftime('%Y-%m-%d %H.%M.%S')\
				   != db_version.newest.strftime('%Y-%m-%d %H.%M.%S')):
				db_version.newest = v.dates['newest']
				UPDATES.append(('newest', v.dates['newest']))

		if v.dates['oldest']: # str(v.dates['oldest']).split('.')[0], str(db_version.oldest)
			if not db_version.oldest \
			   or (v.dates['oldest'].strftime('%Y-%m-%d %H.%M.%S')\
				   != db_version.oldest.strftime('%Y-%m-%d %H.%M.%S')):
				db_version.oldest = v.dates['oldest']
				UPDATES.append(('oldest', v.dates['oldest']))

		if 1:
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

	versions_wo_dimensions = [v for v in versions if not v.width]
	from qshot.entities.version.mediainfo import set_version_info
	for v in versions_wo_dimensions:
		set_version_info(v)

	if commit:
		Version.session.commit()
	if db_versions_new:
		SAVED_NEW.extend(db_versions_new)

##		LOG.info('\n'.join(['[SCAN_VERSIONS] Created %s' % v for v in db_versions_new]))

	return db_versions_new, db_versions_updated

def set_master(versions, step, take=None, commit=False):
	shot_ids = [v.shot_id for v in versions]
	shot_ids = [v.shot_id for v in versions if v.shot_id is not None]
	if len(set(shot_ids)) > 1:
		raise qshot.exc.ArgumentError('Versions belong to more than one shot')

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
	else:
		if versions[0].project.technique.lower() == 'stop motion' and take:
			# Always set master version to the main take.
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

@_timing
def scan_shot(project,
              shot,
              step,
              create_thumbnails=False,
              refresh_thumbnail=False,
              callback_before=None,
              callback_after=None,
              metadata = None,
			  dirname_match = '',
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
	if 0:
		paths = HackyPathCrappy(step, shot, metadata=metadata,
								renderdir = renderdir,
								search_subdirs = search_subdirs,
								isDragNDropHack = isDragNDropHack)
		paths.run()

	if not renderdir:
		renderdir = get_renderdir(projectname = shot.project.code,
								  seqname = shot.sequence.code,
								  shotname = shot.code,
								  projectdir = shot.project.path_root,
								  step = step)
	if search_subdirs:
		search_dirs = get_subdirs(step, renderdir, dirname_match)

	if not search_dirs:
		return []

	metadata = {
		'project':  qshot._entity_hash(shot.project),
		'sequence': qshot._entity_hash(shot.sequence, include_projectname=False),
		'shot':     qshot._entity_hash(shot, include_projectname=False,
										extra_columns=['cut_in', 'cut_out']),
		'step':     step
	}

	versions_on_disk, files = find_versions_on_disk(step,
													render_subdirs=search_dirs,
													metadata=metadata)

	sys.stdout.flush()

	if not versions_on_disk:
		LOG.info('No %s versions on %s' % (step, shot))
		return []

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
		callback_after(shot, db_versions_new + db_versions_updated)

	if create_thumbnails or refresh_thumbnail:
		import qshot.thumbnail as thumbnail_party
		for version in db_versions_new + db_versions_updated:
			LOG.debug('Call create_filmstrip')
			try:
				# Damnit - some bug with having function in thumbnail/__init__.py
				# with same name as module (create_filmstrip)
				thumbnail_party.create_filmstrip2([version],
												  refresh=refresh_thumbnail)
			except Exception as err:
				print(repr(err))
				# report_+exception here!
			sys.stdout.flush()

	return db_versions_new + db_versions_updated

def _VERSION_DROP_HACK_(shot, dropped):
	scan_shot(project=shot['project'], shot=shot,
	          step=None, create_thumbnails=True,
	          renderdir = dropped,
	          search_subdirs=False, # hm - maybe a gui option for this, or a separate batch function
	          isDragNDropHack=True)

if __name__=='__main__':
	print('"' + '"'.join(sys.argv) + '"')
	print('-' * 100)
	args = sys.argv
	print('"' + '" "'.join(sys.argv) + '"')
	print('-' * 100)


	def str_to_list(value):
		if value:
			if value.endswith(','):
				value = value[:-1]
			if all([x.isdigit() for x in value]):
				return int(value)
		return value

	# -project heltsuper -shots q001.0_s006.0 q001.0_s007.0 -steps render
	parser = _qshot_bootstrap.global_argparse(['database', 'logging'])
	parser.add_argument('-project', type=str)
	parser.add_argument('-shots', nargs='*', type=str_to_list)
	#parser.add_argument('-versions', nargs='*', type=str_to_list)
	parser.add_argument('-steps', nargs='*', type=str_to_list, required=True)
	parser.add_argument('-refresh_thumnbnails', action='store_true')
	parser.add_argument('-refresh_filmstrip', action='store_true')
	parser.add_argument('-metadata', type=str)
	args = parser.parse_args()

	project = api.resolve('Project', args.project)
	shots, versions = None, None
	if args.shots:
		shots = api.resolve_entities('Shot', args.shots, project=project,
									 joinedload=['versions','sequence'])
	else:
		shots = [s for s in project.shots if not s.retired]
	#if args.versions:
	#	versions = api.resolve('Versions', args.versions, project=project)
	found_versions = []
	for shot in shots:
		for step in args.steps:
			result = scan_shot(project, shot, step, metadata=args.metadata)
			found_versions.extend(result)
	found_versions