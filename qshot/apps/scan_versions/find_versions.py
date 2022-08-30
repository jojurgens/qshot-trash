# -*- coding: utf-8-*-

"""
Creates versions in Qshot by scanning a folder structure, looking for image sequneces.
This is fairly tied up to the Qvisten pipeline.
"""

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
from .helpers import CODE, handle_error, FILETYPES, _timing

from qshot import loggers
LOG = loggers.getLogger(__name__)
LOG._important = LOG.info # temp hack
LOG._notice = LOG.info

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

# -----------------------------------------------------------------------------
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