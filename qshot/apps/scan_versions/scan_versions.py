# -*- coding: utf-8-*-

"""
Creates versions in Qshot by scanning a folder structure, looking for image sequneces.
This is fairly tied up to the Qvisten pipeline.
"""

# *
#   **
#      ***
#         HERE BE DRAGONS!
#            This code is ugly as sin because we're in the middle of a refactor here.
#               This will be cleaned up once we know it's stable - but keeping uglinness
#            for now in order to make diffing and blame easier
#         (the BLAME part is partcularly important)
#      ***
#   **
# *

from __future__ import print_function, absolute_import, division

SAVED_NEW = []
import os, sys, time
import datetime # need this for eval
import socket
import warnings

import qshot
import _qshot_bootstrap
from qshot import Path
from qshot.sql.model import Version
import qshot.api._base as api
from qshot.lib.qpath import scandir
import qshot.sql.model as m
import qshot.thumbnail

import qshot.lib.qpath.file_sequence as file_sequence
from . filesystem_version import FileSystemVersion, get_path_template
from .find_versions import get_render_rootdir, find_filesystem_versions
from .helpers import CODE, handle_error, _make_path_relative, FILETYPES, _timing
from .save_versions import save_versions

from qshot import loggers
LOG = loggers.getLogger(__name__)
LOG._important = LOG.info # temp hack
LOG._notice = LOG.info

"""
EMPTY_DIRS = []
TOO_SHORT = []
TIMING = {}

"""

class ExtractAovError(Exception):
	pass
'''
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
'''

# -----------------------------------------------------------------------------
'''
if 1:
	def get_render_rootdir(projectname, seqname, shotname, projectdir, step,
	                       path_template='', check_exists=True):
		self = qshot.sdict(**locals())
		self.metadata = {}

		if 1:
			if not self.path_template:
				# Use template system to get the render output path -
				# eg G:/hakkebakke/footage/q001.0/shots/q001.0_s004.0/output_comp/VERSION/q001.0_s004.0_comp_VERSION.%04d.jpeg

				step = 'render' if self.step=='preview' else self.step # cheap ugly hack
				tpl = get_path_template(self.projectname,
										self.seqname,
										self.shotname,
										step,
										projectdir=projectdir)

				#"N:\knutsen2 \output\assetsim\q015.0\shots\q015.0_s001.0\main-v001\preview\q015.0_s001.0-assetsim-main-v001.00976.jpg"
				# NEWSTRUCTURE Here we start switching over to the new system.# This is gonna be a mess
				if self.step in ('vfx', 'assetsim', 'hairsim', 'clothsim', 'anim2d'):
					LOG.nag2('Cheap vfx/assetsim hack')
					tpl = tpl.replace('\\','/').split('/{layer}-VERSION')[0] # KILL ME!

				if self.step=='preview':
					# cheap hack, fix soon! (January 19, 2018)
					tpl = tpl.fslash.replace('\\','/').replace('/render/','/preview/')
				self.path_template = tpl

			renderdir = Path(self.path_template.replace('\\','/').split('/VERSION/')[0])
			self.metadata['path_template'] = self.path_template

		LOG.debug('Renderdir: %s' % renderdir)
		#if PURGE_HACK:
		#	renderdir = renderdir.replace('N:/', '//qfile01/storage/purgatory/')
		#	if renderdir.exists():
		#		return renderdir
		#	return None

		if check_exists and not renderdir.exists():
			# parent of version dir doesn't exist, abort
			return None
		else:
			return renderdir

	def get_subdirs(step, renderdir, dirname_match):
		# Splitting find_filesystem_versions() into several functions but doing it in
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
						else:
							subdirs2.append(subdir)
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
		LOG.debug('Found %i render subdirs to scan' % len(render_subdirs))
		return render_subdirs

#@_timing
def	find_filesystem_versions(step,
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
		# Loop through the renderdirs that were discovered by find_versiondirs()
		LOG.debug('Scanning %i of %i subdirs: %s' % (i+1, len(render_subdirs), subdir))

		if not subdir.exists():
			LOG.warn('Missing folder: %s' % subdir)
			continue

		scanner = scandir(subdir)
		files = [x for x in scanner]
		LOG.debug('Found %i files' % len(files))

		if not files:
			# Add to list of empty folders. This isnt't returned - handle it however you like
			LOG.info('empty subdir: '+subdir)
			EMPTY_DIRS.append(subdir)
			continue

		# Suddenly the server started returning files in none-alphabetical order!
		# This has been fixed, but just in case...
		files = sorted(files, key=lambda f: unicode(f))

		# extract image sequences from list of files
		imseqs = file_sequence.extract_sequences(files,
												 minimum_length = minimum_length,
												 get_size = get_size,
												 get_date = get_dates,
												 exclude_filetypes = exclude_filetypes)

		if not imseqs:
			LOG.info('no imseqs found (%i files)'  % len(files))
			continue
		fileversion = extract_filesystem_version(imseqs, step, metadata)

		if fileversion:
			##_check_version_errors(fileversion, step)
			fileversions.append(fileversion)
			LOG.info(('Found %i files - fullres: %i, proxy: %i' \
			          % (len(files),
			             fileversion._fullres and len(fileversion._fullres[0].files) or 0,
			             fileversion._proxy   and len(fileversion._proxy[0].files)   or 0)))
	LOG.info('Found %i fileversions: %s'
	              % (len(fileversions), ', '.join([Path(x.path_base).stem for x in fileversions])))
	return fileversions, files

def extract_filesystem_version(imseqs, step='', metadata=None,
                               version_class=None, extract_passes=True):
	"""Extracts version from a list of image sequences (``qpath.imseq.Imseq``),
	or a list of files.

	Returns a list of `qpath.imseq.FileSystemVersion`` objects, unless an alternate
	``version_class`` is passed.

	NOTE: We are assuming that the current folder only contains ONE version for ONE shot
	"""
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

	# User must have passed list of files, not list of Imseqs
	if isinstance(imseqs[0], basestring): # or DirEntry
		raise TypeError('Expected list of image sequences; got list of strings')
	del parentdirs, imq

	name = os.path.basename(os.path.dirname(imseqs[0].files[0]))

	if step in ('light', 'render', 'preview'):
		if extract_passes:
			# Qvisten specific - extract render passes based on file name
			render_passes, beauty = extract_render_passes(imseqs)
			if render_passes == 'FUCK':
				##extract_render_passes(imseqs) # once more, with feeling (for debugging)
				return []
		else:
			render_passes, beauty = None, None, imseqs
		if not beauty:
			return []
			qshot.RAISE_HELL('No beauty')
			beauty = [imseqs[0]]
		fsversion = FileSystemVersion('code', 'name',
									beauty, render_passes,
									metadata = metadata)

	else:
		fsversion = FileSystemVersion('CODE', name, imseqs,
									metadata=metadata)


	return fsversion

DIE_DIE_DIE = False # testing error reporting
def extract_render_passes(imseqs):
	"""Extract passes (beauty, zdepth, etc) from a list of image sequence"""
	render_passes, beauty = None, None
	beauty, main, aovs = [], [], {}
	import re

	for imq in imseqs: # imq = imseqs[0]
		search = re.search("(?<=-v\d{3}\.)[\w-]+", imq.name)
		if search:
			group = search.group()
			if group=='beauty':
				beauty.append(imq)
			else:
				aovs.setdefault(group, [])
				aovs[group].append(imq)
		else:
			main.append(imq)

	if main and beauty:
		if len(main)==2 and len(beauty)==1:
			if not sorted([x.filetype for x in main]) == ['exr', 'jpg']:
				return handle_error('Not exr/jpg 1', locals())
			if main[0].frameranges['existing'] != main[1].frameranges['existing']:
				return handle_error('exr/jpg frames mismatch (%i/%i)'
				                    % (len(main[0].frameranges['existing']),
				                       len(main[1].frameranges['existing'])), locals())
			if DIE_DIE_DIE:
				return handle_error('FUCK YOU', locals())
			return aovs, main

		elif len(main)==1 and len(beauty)==2:
			if not sorted([x.filetype for x in beauty]) == ['exr', 'jpg']:
				return handle_error('Not exr/jpg 2', locals())
			if beauty[0].frameranges['existing'] != beauty[1].frameranges['existing']:
				return handle_error('exr/jpg frames mismatch (%i/%i)'
				                    % (len(beauty[0].frameranges['existing']),
				                       len(beauty[1].frameranges['existing'])), locals())
			# q009.0_s021.0-char_line02-v002.%05d
			if DIE_DIE_DIE:
				return handle_error('FUCK YOU 2', locals())
			return aovs, beauty

		elif len(main)==1 and len(beauty)==1:
			if main[0].name == 'q009.0_s021.0-char_line02-v001':
				return [], []
			if not len(main[0].files) == len(beauty[0].files):
				return handle_error('Total Fail 8981', locals())
			if not main[0].frameranges['existing']  == beauty[0].frameranges['existing']:
				return handle_error('Total Fail 1221', locals())
			if main[0].filetype=='exr' and beauty[0].filetype=='jpg':
				return handle_error('this_is_just_madness 1', locals())
				#this_is_just_fucking_madness(main[0], beauty[0])
			elif main[0].filetype=='jpg' and beauty[0].filetype=='exr':
				return handle_error('this_is_just_madness 2', locals())
				#this_is_just_fucking_madness(beauty[0], main[0], DO_IT=True)
			else:
				return handle_error('Unknown error 7356', locals())
			return handle_error('Total Fail 81698', locals())
	elif main:
		if sorted([x.filetype for x in main]) != ['exr', 'jpg']:
			return handle_error('Did not find pair of exr and jpg', locals())
		elif len(main)==2:
			if DIE_DIE_DIE:
				return handle_error('FUCK YOU 3', locals())
			return aovs, main
		else:
			handle_error('Shit got sick...', locals())
	elif beauty:
		if sorted([x.filetype for x in beauty]) != ['exr', 'jpg']:
			return handle_error('Total Fail 3469', locals())
	if DIE_DIE_DIE:
		return handle_error('FUCK YOU 4', locals())
	return aovs, beauty

def this_is_just_fucking_madness(EXR, JPG, DO_IT=True):
	assert len(EXR.files) == len(JPG.files)
	assert EXR.frameranges['existing']  == JPG.frameranges['existing']
	assert EXR.filetype=='exr' and JPG.filetype=='jpg'
	iWantToKillMyself = []
	for f in JPG.files: # f = JPG.files[0]
		f = Path(f.path)
		root, num, ext = f.splitnum()
		num = str(int(num)).rjust(EXR.padding, '0')
		if 'beauty' in EXR.name and 'beauty' not in JPG.name:
			# exr WITH beauty, jpg WITHOUT beauty:
			# q012.0_s001.0-main-v006.beauty.01001.exr
			# q012.0_s001.0-main-v006.01001.jpg
			new_name = '%sbeauty.%s%s' % (root, num, ext)
		elif 'beauty' not in EXR.name and 'beauty' in JPG.name:
			# EXR without beauty, JPG with beauty
			new_name = '%s%s%s' % (root.replace('.beauty', ''), num, ext)
		else:
			raise Exception('Now what the fuck')
		iWantToKillMyself.append((f.str, new_name))
	print(f.name, '>')
	print(Path(new_name).name)
	print(Path(EXR.files[-1]).name)

	#FUCKBALLS.append([f.created().str, EXR.path.parent.str, EXR.files[0].name, JPG.files[0].name])
	if DO_IT:
		import pprint
		log = Path(f).parent / '.rename.txt'
		log.write('iWantToKillMyself=%s' % pprint.pformat(iWantToKillMyself))
		for old, new in iWantToKillMyself:
			old = Path(old)
			try:
				Path(old).rename(new)
			except WindowsError as err:
				print(old, '\n', repr(err))
				return
	print('-'*100)
# corrupt: N:\kardemommeby\feature\output\render\q009.0\shots\q009.0_s021.0\char_line02-v001

def handle_error(message, args):
	message = '%s: %s' % (message, args['imseqs'][0]['path'])
	try:
		raise ExtractAovError(message)
	except Exception as err:
		qshot.report_exception()
	LOG.critical(message)
	return 'FUCK', message
def _make_path_relative(projectdir, path_full):
	path_root = projectdir
	path_full = path_full.replace('\\','/')

	if path_full.startswith('//storage.qvisten.no/'):
		path_full = path_full.replace('//storage.qvisten.no/', 'N:/')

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

'''
#
'''
@_timing
def save_versions(projectdir,
                  filesystem_versions,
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
	[args.pop(k) for k in ('projectdir', 'filesystem_versions', 'db_versions', 'step', 'isDragNDropHack')]
	del code, name, layer, project, sequence, shot, take, master, rotate

	db_versions2 = [v for v in db_versions if v.step in ('preview', 'render')]
	versions_on_disk = filesystem_versions
	db_versions_new = []
	db_versions_updated = []

	if not isinstance(db_versions, dict):
		# todo 2014-10-03 normalize, use some qpath.compare function?
		# fixed Alvaro bug (orphan versions)
		db_version_dict = {}
		for v in db_versions:
			if not v.path_base:
				LOG.debug('path_base not set on %s' % v)
			else:
				# 2022: key used to be all of path_base, but changing this to only
				# match on parent folder, since registered ilename may have changed
				# (beauty/main)
				parentdir = Path(v.path_base).parent.lower()

				# 2022: FUCK ME - getting a total mess here due to variations
				# between using relative and absolute paths
				# Just split on outout dir and hope for the best
				if 'output' in parentdir and not parentdir.startswith('output'):
					parentdir = 'output' + parentdir.split('output')[-1]

				#if parentdir in db_version_dict:
				#	#print(db_version_dict[parentdir])
				#	#print(v)
				#	raise Exception('Duplicate version: %s' % parentdir)
				db_version_dict.setdefault(parentdir, [])
				db_version_dict[parentdir].append(v)
		#dict((v.path_base.lower(), v) for v in db_versions)
	else:
		db_version_dict = db_versions
	del(db_versions)

	for v in versions_on_disk:
# Ugly refactor bonanza............................................................#
		save_versions_2(v, db_versions_new, db_versions_updated, projectdir,       #
		                step, args, db_version_dict)                               #
                                                                                   #
	x = save_versions_4(db_versions_new, db_versions_updated,                      #
	                    step, args['take'], commit)                                #
	return x                                                                       #
                                                                                   #
def save_versions_2(v, db_versions_new, db_versions_updated, projectdir,           #
			   step, args, db_version_dict,                                        #
			   ):                                                                  #
	# Refactoring this to a separate method, but keeping it inline weaved together #
	# with save_versions so that we can diff against older code"""                 #
	if 1:                                                                          #
# end Ugly refactor bonanza .......................................................#
		# Wy the fuck: FileSystemVersion has wrong path_root/path_base
		# v.path_root = N:/kardemommeby
		# v.path_base = feature/output/render/q003.0/shots/q003.0_s003.0/char1-v001/q003.0_s003.0-char1-v001.%05d.%s
		# fix later
		v.path_root, v.path_base = _make_path_relative(projectdir, v.path_full)
		# todo 2014-10-03 normalize, use some qpath.compare function?

# Ugly refactor bonanza............................................................#
		save_versions_3(v, db_versions_new, db_versions_updated, projectdir,  #
							 step, args, db_version_dict)                          #
                                                                                   #
def create_new_version(v, db_versions_new, step, args):                            #
	# Separating one giant function into many, but keeping them weaved             #
	# into another in order to preserve diffing until done                         #
	code = args['code']; name = args['name']; layer = args['layer'];               #
	project = args['project']; sequence = args['sequence']    #                    #
	shot = args['shot']; take = args['take']                                       #
	v.metadata.update({                                                            #
		'projectname': args['project'].code,                                       #
		'shotname': args['shot'].code                                              #
		})                                                                         #
	if 1:                                                                          #
		if 1:                                                                      #
# end Ugly refactor bonanza .......................................................#
			# 2015-02-27: only set code,layer,step,project shot etc on NEW versions
			##if isDragNDropHack:
			##	code = Path(versions_on_disk[0].files[0]).splitnum('%', True).name
			##	name = code
			##	layer = 'unknown'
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

			LOG._important(("CREATE VERSION: code='{code}', layer='{layer}', step='{step}',"
			               " project='{project.code}', shot='{shot.code}', take={take}")
			              .format(**db_version_args))
			del(db_version_args)

			#if commit:
			Version.session.add(db_version)
			return db_version

# Ugly refactor bonanza...........................................................#
def save_versions_3(v, db_versions_new, db_versions_updated, projectdir,     #
						 step, args, db_version_dict):                            #
	# Separating one giant function into many, but keeping them weaved            #
	# into another in order to preserve diffing until done                        #
	fv = v # changing to this, but want to preserve as much diff as possible      #
	rotate = args['rotate']                                                       #
	sequence, shot = args['sequence'], args['shot']                               #
	parentdir = Path(v.path_base).parent.lower()                                  #


	# fuck fuck fuck
	if 'output' in parentdir and not parentdir.startswith('output'):
		parentdir = 'output' + parentdir.split('output')[-1]


	db_version = db_version_dict.get(parentdir)                                   #
	if db_version and len(db_version)>1:                                          #
		qshot.report_message('Duplicate versions', 'error',
		                     payload_data=qshot._entity_hash(db_version))                                             #
		return
	elif db_version:                                                              #
		db_version = db_version[0]                                                #
                                                                                  #


	if 1:                                                                         #
		BEFORE = {}
		if db_version is None:                                                    #
			db_version = create_new_version(fv, db_versions_new, step, args)       #
		else:                                                                     #
			##BEFORE = db_version.DATA.copy()                                       #
            ##                                                                      #
			##CHANGED_PATH = (fv.path_base.lower()!=db_version.path_base.lower()    #
			##				and Path(db_version.path_base).parent.lower()==parentdir)
			##if CHANGED_PATH:                                                      #
			##	qshot._BREAKPOINT                                                 #
			##else:                                                                 #
			##	qshot._BREAKPOINT # no path change                                #
# end Ugly refactor bonanza ......................................................#
            ##
            ##
			LOG._important('UPDATE VERSION %s' % db_version)
			db_version.__NEW__ = False
			db_versions_updated.append(db_version)

		##if fv.path_base == db_version.path_base:
		##	return _metadata
		##if 'beauty' not in db_version.path_base:# and 'beauty' in fv.path_base:
		##	return
		##print('%s\n%s' % (db_version.path_base, fv.path_base))
		version_args = dict(
						source_out   = fv.end,
						_errors      = ','.join(fv.errors),
						length       = fv.length,
						missing_frameranges = v.missing_frameranges,
						path_base    = fv.path_base,
						source_in    = fv.start,
						size         = fv.size,
						rotate       = rotate
						)
		if isinstance(fv.filetypes, (list, tuple)):
			# New bug in 3.7.2 or 3.7.3
			version_args['_filetypes'] = ','.join(fv.filetypes)
		else:
			version_args['_filetypes'] = fv.filetypes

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

		if db_version._filetypes in ('exr', 'jpg') and fv.filetypes==[u'exr', u'jpg']:
			# 2022 shithack
			db_version.REFRESH_FUCKING_THUMBNAIL = True

		for key, value in version_args.items():
			if key in ('_errors', '_filetypes'):
				if isinstance(value, (list, tuple)):
					raise TypeError(k)
				if db_version[key] != value\
				   and not (not db_version[key] and not value):
					db_version[key] = value
			else:
				value_db = db_version[key]
				if value_db != value:
					db_version[key] = value
					if key != 'master'\
					   and (value not in (None,'') or value_db not in (None,'')):
						UPDATES.append((key,value))

		if UPDATES and db_version.id:
			keys_values = ['%s=%s' % (key,value) for (key,value) in sorted(UPDATES)]
			if not db_version.__NEW__:
				LOG._important('UPDATED %s' % db_version)
			LOG.info('    %s' % ', '.join(keys_values))

		AFTER = {}
		for k, v in BEFORE.items():
			#if k=='path_root' and v in ('N:/kardemommeby/feature', 'N:/heltsuper/feature'):
			#	db_version.path_root = ''
			if v!= db_version[k]:
				AFTER[k] = (v, db_version[k])
		if AFTER:
			print('UPDATED VERSION:\n %s' % db_version)
			import pprint
			print(pprint.pformat(AFTER))
			TAG = 'pathfix-03.16'#-round2'
			#if TAG in db_version.tagstr:
			#	db_version.tagstr
			if 'path_base' in AFTER and TAG not in db_version.tagstr:
				if db_version.tagstr and db_version.tagstr!='beauty':
					db_version.tagstr += '#'+TAG
				else:
					db_version.tagstr = TAG
			_add_scan_metadata(db_version, AFTER)
			qshot._BREAKPOINT

	#[save_versions_2(v, db_versions_new, db_versions_updated) for v in filesystem_versions]
	# *************************************************************************
def _add_scan_metadata(db_version, data):
	from qshot.lib.qpath.pathstr import size_pretty
	if 'size' in data:
		data['size'] = (
		    size_pretty('', data['size'][0]) if data['size'][0] else None,
		    size_pretty('', data['size'][1]) if data['size'][1] else None)
	if 'path_base' in data:
		data['filenames'] = (
		    Path(data['path_base'][0]).name if data['path_base'][0] else None,
		    Path(data['path_base'][1]).name if data['path_base'][1] else None)
		data.pop('path_base')
	if db_version._metadata:
		metadata = eval(db_version._metadata)
		metadata['scan'] = data
	else:
		metadata = {'scan': data}
	db_version._metadata = unicode(metadata)
	return metadata


def save_versions_4(db_versions_new, db_versions_updated, step, take, commit):
	LOG.info('save_versions_4 %s %s %s' % (step, take, commit))
	versions = db_versions_new + db_versions_updated
	if not versions:
		return [],[]
	if db_versions_new:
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
			print('ssdksjkdjskdj')
			print(take)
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
'''
#@_timing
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

#@_timing
def scan_shot(project,
              shot,
              step,
              callback_before=None,
              callback_after=None,
              metadata = None,
			  dirname_match = '',
              render_rootdir = '',
              render_dirs = None,
              set_version_status = '',
              set_task_status = '',
              manifest = '',
              isDragNDropHack = False,

              create_thumbnails = None,
              refresh_thumbnail = None,
              skip_thumbnails = False,
              thumbnails_only = False,
              ):
	"""Search a single shot for new versions of given step (anim, render, comp) etc"""
	#printdata = locals().copy()
	#for k in ('project', 'shot'):
	#	printdata[k] = printdata[k]['code'] \
	#        if (printdata[k] and not isinstance(printdata[k], basestring)) else project
	msg = (u"scan_shot(project='{project}', shot='{shot}, step={step}),"
           u" render_rootdir='{render_rootdir}', render_dirs={render_dirs}").format(**locals())
	LOG._important(msg)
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
	LOG.debug('Resolved project: %s' % project)
	LOG.debug('Resolved shot: %s' % shot)

	if not render_dirs:
		if not render_rootdir:
			render_rootdir = get_render_rootdir(projectname = shot.project.code,
				                                seqname = shot.sequence.code,
				                                shotname = shot.code,
				                                projectdir = shot.project.path_root,
				                                step = step)
			if not render_rootdir: # doesn't exist
				return []

		render_dirs = get_subdirs(step, render_rootdir, dirname_match)

	if not render_dirs:
		return []

	metadata = {
		'project':  qshot._entity_hash(shot.project),
		'sequence': qshot._entity_hash(shot.sequence, include_projectname=False),
		'shot':     qshot._entity_hash(shot, include_projectname=False,
										extra_columns=['cut_in', 'cut_out']),
		'step':     step
	}

	filesystem_versions, files = find_filesystem_versions(step,
	                                                      render_subdirs=render_dirs,
	                                                      metadata=metadata)

	sys.stdout.flush()
# convert.exe: Empty input file `N:/heltsuper/feature/output/render/q040.0/shots/q040.0_s002.0/main-v003/q040.0_s002.0-main-v003.beauty.02001.jpg' @ error/jpeg.c/JPEGErrorHandler/315.

	if not filesystem_versions:
		LOG.info('No %s versions on %s' % (step, shot))
		return []

	# save versions on current shot
	db_versions_new, db_versions_updated = \
	    save_versions(projectdir = project.path_root,
	                  filesystem_versions = filesystem_versions,
	                  db_versions = shot.versions,
	                  step = step,
	                  project = project,
	                  sequence = shot.sequence,
	                  shot = shot,
	                  isDragNDropHack = isDragNDropHack)
	sys.stdout.flush()
	all_versions = db_versions_new + db_versions_updated

	if thumbnails_only:
		for v in (all_versions):
			create_refresh_thumbnails(v, 'Bigtime thumbnail refactor, ho hey')
		Version.commit()
		return

	if set_version_status or set_task_status:
		_set_statuses(all_versions, set_version_status, set_task_status, step, shot)

	if manifest:
		_extract_data_from_manifest(all_versions, manifest)

	if any([set_version_status, set_task_status, manifest]):
		Version.commit()

##	for v in db_versions_new + db_versions_updated:
##		LOG.info('%s %s, %s files' % (v, v.newest, v.length))
##
##	LOG.info('Updated Qshot versions on %s %s in %s seconds' \
##	      % (shot.code, step, round(time.time()-tm,1)))

	if callable(callback_after):
		callback_after(shot, db_versions_new + db_versions_updated)

	if not skip_thumbnails and not (create_thumbnails, refresh_thumbnail) == (False, False):
		I_HATE_THUMBNAILS(create_thumbnails, refresh_thumbnail,
		                  db_versions_new, db_versions_updated)

	return db_versions_new + db_versions_updated

def _extract_data_from_manifest(versions, manifest):
	import json
	manifest = Path(manifest)
	if not manifest.exists():
		LOG.debug('Manifest does not exist (%s)' % manifest.bslash)
		manifest_data = {}
	else:
		try:
			with open(manifest, 'r') as f:
				manifest_data = json.load(f)
		except Exception as err:
			LOG.error('Failed to read manifest: %s' % repr(err))
			manifest_data = {}

	qshot_info = manifest_data.get('qshot_info', {})
	qshot_info['qshot'] = qshot.__version__

	for v in versions:
		if v._metadata:
			metadata = eval(v._metadata)
			metadata.setdefault('rendersubmit', [])
			if not any([x.get('arnold_job', x.get('arnjob'))==qshot_info.get('arnold_job', qshot_info.get('arnjob'))
			            for x in metadata['rendersubmit']]):
				# Only store complete data for the last submit - metadata just gets too big otherwise
				metadata['rendersubmit'] = [{'arnold_job': x.get('arnold_job'), 'date': x.get('date')} for x in metadata['rendersubmit']]
				metadata['rendersubmit'].append(qshot_info)
		else:
			metadata = {'rendersubmit': [qshot_info]}
		v._metadata = unicode(metadata)

def _set_statuses(versions, set_version_status, set_task_status, step, shot):
	for v in versions:
		if set_version_status:
			LOG.info("INFO: Set version status to '%s' on %s" % (set_version_status, v))
			v.status = set_version_status

		if set_task_status:
			tasks = [t for t in v.shot.tasks if t.step==step and not t.retired]
			if tasks:
				if len(tasks) > 1:
					LOG.warn('More than one task exists - cannot set status: %s' % tasks)
					break
				task = tasks[0]
				LOG.debug('INFO: Updating existing task')
			else:
				from qshot.api.task import create
				task = create(shot, step=step)
				LOG.info('INFO: Created new task')

			if task.status == set_task_status:
				LOG.info("INFO: %s already has status %s" % (task, set_task_status))
			else:
				LOG.info("INFO: Set task status to '%s'" % set_task_status)
				task.status = set_task_status

				if hasattr(task, 'comment'):
					if os.getenv('ID'):
						task.comment = ("Status set to %s by job %s/qshot-scan_versions on %s"
							            % (set_task_status, os.getenv('ID'), datetime.datetime.now()))
					elif task.comment and task.comment.startswith('Status set by Deadline'):
						task.comment = None
        LOG.info('INFO: Finished updating %s' % task)


def I_HATE_THUMBNAILS(create_thumbnails, refresh_thumbnail,
                      db_versions_new, db_versions_updated):
	if create_thumbnails is not False and db_versions_new:
		[create_refresh_thumbnails(v, 'New version') for v in db_versions_new]

	if refresh_thumbnail is True:
		[create_refresh_thumbnails(v, 'Force refresh') for v in db_versions_updated]
	elif refresh_thumbnail is not False:
		for v in db_versions_updated:
			if hasattr(v, 'REFRESH_FUCKING_THUMBNAIL'):
				create_refresh_thumbnails(v, 'Fix exr/jpg')
			else:
				thumb = qshot.thumbnail.extract_thumbnail(v)
				if not thumb:
					create_refresh_thumbnails(v, 'No thumbnail data')
				if 'filmstrip_path' not in thumb:
					create_refresh_thumbnails(v, 'filmstrip_path missing')
				elif 'thumbnail_path' not in thumb:
					create_refresh_thumbnails(v, 'thumbnail_path missing')
				else:
					filmstrip = Path(thumb['filmstrip_path'] % 320)
					if not filmstrip.exists():
						create_refresh_thumbnails(v, 'filmstrip does not exist')
						continue
					thumb128 = Path(thumb['thumbnail_path'] % 128)
					if not thumb128.exists():
						create_refresh_thumbnails(v, 'thumbnail does not exist')

def create_refresh_thumbnails(v, why):
	print('-' * 100)
	LOG.info('Create/refresh thumbnail: %s on %s' % (why, v.code))
	import qshot.thumbnail as thumbnail_party
	try:
		# Damnit - some bug with having function in thumbnail/__init__.py
		# with same name as module (create_filmstrip)
		thumbnail_party.create_filmstrip2([v], refresh=True)
	except Exception as err:
		print(repr(err))
		qshot.RAISE_HELL(err)
	print('-' * 100)
	sys.stdout.flush()

def _VERSION_DROP_HACK_(shot, dropped):
	scan_shot(project=shot['project'], shot=shot,
	          step=None, create_thumbnails=True,
	          renderdir = dropped,
	          search_subdirs=False, # hm - maybe a gui option for this, or a separate batch function
	          isDragNDropHack=True)

# def save_versions_3
"""if not sequence and shot:
	if db_version.sequence_id != shot.sequence_id:
		#version_args['sequence_id'] = shot.sequence_id
		UPDATES.extend([
			['sequence_id', shot.sequence_id],
			['seqname', shot.sequence.code]])
		LOG.debug('  Change sequence_id %s > %s' % (db_version.sequence_id, shot.sequence_id))
		LOG.debug('  Change seqname %s > %s' % (db_version.sequence_id, shot.sequence_id))"""

"""for colname in ('newest', 'oldest'):
	if v.dates[colname]:
		db_datestr = db_version[colname].strftime('%Y-%m-%d %H.%M.%S') if db_version else ''
		fv_datestr = v.dates[colname].strftime('%Y-%m-%d %H.%M.%S')
		if db_datestr != fv_datestr:
			#db_version.newest = v.dates['newest']
			UPDATES.append((colname, fv.dates[colname]))
			LOG.debug('  Change newest %s > %s' % (db_datestr, fv_datestr))"""