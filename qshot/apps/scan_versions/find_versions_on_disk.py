# -*- coding: utf-8-*-

"""
Creates versions in Qshot by scanning a folder structure, looking for image sequneces.
This is very old and very evil code.
"""

from __future__ import print_function, absolute_import, division
from qshot.qsix	import basestring, unicode

if __name__=='__main__':
	import qshot.apps.scan_versions.find_versions_on_disk as this
	this._test()
	import sys
	sys.exit(0)

# --*------------------------------------@-------------------------------------------*--

SAVED_NEW = []
import os
import re
from qshot.qsix	import basestring, unicode
from qshot import Path, Path as Qpath
import qshot.lib.qpath
import qshot.thumbnail
from qshot.filesys.path_template import PathTemplate
from qshot.filesys import constants as fsc
import qshot.lib.qpath.file_sequence as file_sequence
from . filesystem_version import FileSystemVersion
from .helpers import handle_error, EMPTY_DIRS

from qshot import loggers
LOG = loggers.getLogger(__name__)
LOG._important = LOG.info # temp hack
LOG._notice = LOG.info

if qshot.TYPE_CHECKING:
	from qshot._typing import *

# -----------------------------------------------------------------------------
def get_render_rootdir(projectname, seqname, shotname, projectdir, step,
					   check_exists=True, path_template=2023
					   ):
	# type: (...) -> Qpath
	"""
    Returns the render root directory based on the given projectname, seqname,
    shotname, projectdir, step, and path_template.

    If path_template string is not given, then the function uses
    ``PathTemplate``/```qtemplates`` to get the render output path.

    If ``check_exists`` is True, checks if the parent of version dir
    exists and returns None if it is missing. ::

       >>> get_render_rootdir(
       ...     'sabeltann2', 'q401.0', 'q401.0_s001.0',
       ...      projectdir='N:/sabeltann2/feature',
       ...      step='render', path_template='',
       ...      check_exists=False)
       Path('N:/sabeltann2/feature/output/render/q401.0/shots/q401.0_s001.0/main')
	"""
	#print("get_render_rootdir('{projectname}', '{seqname}', '{shotname}',"
	#	  " projectdir='{projectdir}', step='{step}', check_exists={check_exists})".format(**locals()))

	ppaths = PathTemplate(projectname, projectdir=projectdir)
	"""
	#ppaths._ppget('output_anim', seqname, shotname, step)
	#ppaths._ppget('output_assetsim', seqname, shotname, step)
	#ppaths._ppget('output_comp', seqname, shotname, step)
	ppaths._ppget('output_cache_anim', seqname, shotname, step)
	ppaths._ppget('output_animcache', seqname, shotname, step)
	ppaths._ppget('output_animcache_render', seqname, shotname, step)
	ppaths._ppget('output_animcache_files', seqname, shotname, step)
	ppaths._ppget('output_slaprender', seqname, shotname, step)
	"""

	renderdir = ppaths._ppget(
		fsc.OUTPUT + '_' + step,
		seqname = seqname,
		shotname = shotname,
		step = step,
		path_template = path_template
	)
	LOG.debug('Renderdir: "%s"' % renderdir.bslash)

	if check_exists and not renderdir.exists():
		# parent of version dir doesn't exist, abort
		return None
	else:
		return renderdir


def get_subdirs(step, renderdir, dirname_match='', path_template=2023):
	# type: (str,str,str) -> list[Qpath]
	"""
	Returns the subdirectories of the render directory based on the given step,
	renderdir, and dirname_match.

	If ``step`` is in ('cache_anim', 'assetsim'), it returns the directories
	according to the old or new style. Otherwise, it returns the
	subdirectories of the render directory. If ``dirname_match`` is given,
	it only returns the subdirectories that match the pattern.
	"""
	if path_template==2020:
		return _get_subdirs_old(step, renderdir, dirname_match)

	def is_versiondir(name):
		return (
			len(name) == 4
			and name[0] == 'v'
			and all([x.isdigit() for x in name[1:].split()])
		)

	version_dirs = []
	for subdir in renderdir.dirs(): # subdir = renderdir.dirs()[1]
		for d in subdir.dirs():
			if is_versiondir(d.name):
				version_dirs.append(d)

	if dirname_match:
		if '*' not in dirname_match:
			LOG.warn('dirname_match argument has no wildcards')
		from fnmatch import fnmatch
		matched_dirs = []
		for version_dir in version_dirs:
			if fnmatch(version_dir, dirname_match):
				LOG.debug('Matched render folder by name: %s' % subdir.name)
				matched_dirs.append(version_dir)
		version_dirs = matched_dirs

	LOG.debug('Found %i render subdirs to scan' % len(version_dirs))
	return version_dirs

def _is_versiondir(pth):
	name = pth.name
	if '-' in name: # 'char-v001', 'fg-v0012', etc
		name = name.split('-')[-1]
	return len(name)==4 and name[0]=='v' and all([x.isdigit() for x in name[1:]])

def _get_subdirs_old(step, renderdir, dirname_match=''):
	"""
    Returns the subdirectories of the render directory based on the given step,
    renderdir, and dirname_match.

    If ``step`` is in ('cache_anim', 'assetsim'), it returns the directories
    according to the old or new style. Otherwise, it returns the
    subdirectories of the render directory. If ``dirname_match`` is given,
    it only returns the subdirectories that match the pattern. ::

        # Old path template 1:
           step='crowdsim',  renderdir='N:/spermageddon/feature/output/crowdsim/q047.8/shots/q047.8_s005.0'
           result: [
               Path(u'N:/spermageddon/feature/output/anim/q047.8/shots/q047.8_s005.0/v001'),
               Path(u'N:/spermageddon/feature/output/anim/q047.8/shots/q047.8_s005.0/v002'),
           ]

        #Old path template 2:
           step='crowdsim',  renderdir='N:/spermageddon/feature/output/crowdsim/q047.8/shots/q047.8_s005.0'
           result: [Path(u'N:/spermageddon/feature/output/crowdsim/q047.8/shots/q047.8_s005.0/main/v001/preview')]
	"""
	render_subdirs = []
	for subdir in Path(renderdir).dirs():
		# for example:
		if _is_versiondir(subdir):
			subdir_preview = Path(subdir, 'preview')
			if subdir_preview.exists():
				render_subdirs.append(subdir_preview)
			else:
				render_subdirs.append(subdir)
		else:
			for subsubdir in subdir.dirs():
				if _is_versiondir(subsubdir):
					render_subdirs.append(subsubdir / 'preview')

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


def	find_filesystem_versions(
	    step, # type: str
	    render_subdirs, # type: list[str]
	    metadata = None, # type: dict | None
	    minimum_length  =  1, # dbconfig
	    get_stats = True,
	    exclude_filetypes = None # type: list[str] | None
	):
	"""Find filesystem versions of files in the given directories.

    For example: ::

        find_filesystem_versions(
            step = 'comp',
            exclude_filetypes = ['tga', 'iff', 'gif'],
            get_stats = True, # get creation date and size of files
            metadata = {
                'path_template': '',
                'projectname': u'hakkebakke',
                'seqname': u'q001.0',
                'shotname': u'q001.0_s004.0',
                'step': 'comp'
            },
            # minimum number of files for something to be dconsidered an image sequence
            minimum_length = 3,

            render_subdirs = [
                'G:/hakkebakke/FooTagE/q001.0/shots/q001.0_s004.0/OutPuT_comp/backup',
                'G:/hakkebakke/FooTagE/q001.0/shots/q001.0_s004.0/OutPuT_comp/v001',
                'G:/hakkebakke/FooTagE/q001.0/shots/q001.0_s004.0/OutPuT_comp/v001 - Copy'
            ],
        )

    Args:
        step (str): The step of the production pipeline (e.g. 'comp', 'anim', 'lighting').
        render_subdirs (list of str or Path): The directories to scan for files.
        metadata (dict, optional): The metadata associated with the files (default: None).
            The metadata may contain the following keys:
            - 'path_template' (str): The template for the path of the files.
            - 'projectname' (str): The name of the project.
            - 'seqname' (str): The name of the sequence.
            - 'shotname' (str): The name of the shot.
        minimum_length (int, optional): The minimum length of a file sequence (default: 1).
        get_stats (bool, optional): Get the creation date and size of the files (default: True).
        exclude_filetypes (list of str, optional): The file types to exclude (default: None).

    Returns:
        A tuple (fileversions, files) containing:
        - ``fileversions`` (list of ``FilesystemVersion``): The filesystem versions found in the directories.
        - ``files`` (list of ``DirEntry``): The files found in the directories.

    Raises:
        TypeError: If render_subdirs is empty or not a list of strings or Path objects.

	"""
	# If render_subdirs is not provided or invalid, raise TypeError
	if not render_subdirs:
		raise TypeError('render_subdirs')

	# Ensure `render_subdirs` is a list of Path objects
	if isinstance(render_subdirs, basestring):
		render_subdirs = [render_subdirs]

	for i, f in enumerate(render_subdirs):
		if not isinstance(f, Path):
			render_subdirs[i] = Path(f)

	fileversions, files = [], []
	for i, subdir in enumerate(render_subdirs):
		# Loop through the renderdirs that were discovered by find_versiondirs()

		if subdir.name=='#ERROR#-#ERROR#':
			# Life's too short...
			# N:/spermageddon/feature/output/render/q020.0/shots/q020.0_s001.0/#ERROR#-#ERROR#
			print('SKIP wrong version name: ' + subdir.name)
			continue

		LOG.debug('Scanning %i of %i subdirs: "%s"'
				  % (i+1, len(render_subdirs), os.path.normpath(subdir)))

		if not subdir.exists():
			# Nothing to do here - moving on
			LOG.warn('Missing folder: "%s"' % os.path.normpath(subdir))
			continue

		# Scan the directory for files
		scanner = qshot.lib.qpath.scandir(subdir)
		files = [x for x in scanner]
		LOG.debug('Found %i files' % len(files))

		if not files:
			# Add to list of empty folders. This isnt't returned - handle it however you like
			LOG.info('empty subdir: "%s"' % os.path.normpath(subdir))
			EMPTY_DIRS.append(subdir)
			continue

		# Suddenly the server started returning files in none-alphabetical order!
		# This has been fixed, but just in case...
		files = sorted(files, key=lambda f: unicode(f))

		# ------------------------------------------------------------------------------
		# Now that we've found the files, divide the list of files up into
		# individual FileSequence object - each representing an image sequence.
		fileseqs = file_sequence.extract_sequences(
			files,
			minimum_length = minimum_length,
			get_stats = get_stats,
			exclude_filetypes = exclude_filetypes
		) # type: list[FileSequence]

		if not fileseqs:
			LOG.info('no imseqs found (%i files)'  % len(files))
			continue

		# Then extract FileSystemVersion objects - where one FileSystemVersion
		# may consist of several FileSequence image sequences (exr and jpg
		# representations of the same render, for example).
		#
		# FileSystemVersion is very similar to Qshot versions, except they only
		# represent files on disk and are not saved directly to db
		fileversion = extract_filesystem_version(fileseqs, step, metadata) # type: FileSystemVersion

		if fileversion:
			##_check_version_errors(fileversion, step)
			fileversions.append(fileversion)
			LOG.info(
				'Found %i files - fullres: %i, proxy: %i' \
				% (len(files),
				   fileversion._fullres and len(fileversion._fullres[0].files) or 0,
				   fileversion._proxy   and len(fileversion._proxy[0].files)   or 0)
			)
	LOG.info(
		'Found %i fileversions: %s'
		% (len(fileversions), ', '.join([Path(x.path_base).stem for x in fileversions]))
	)
	return fileversions, files

def extract_filesystem_version(imseqs, # type: list[FileSequence]
							   step = '',
							   metadata = None, # type: dict | None
							   extract_passes = True
							   ): # list[FilesystemVersion]
	'''Extracts version from a list of image sequences (``qshot.lib.qpath.file_sequence.FileSequence``),
	or a list of files.

	Returns a list of `qshot.lib.qpath.file_sequence.FileSystemVersion`` objects.

	NOTE: We are assuming that the current folder only contains ONE version for ONE shot
	'''
	# TODO: Handle multiple versions per folder?
	# TODO: ImSeq, this and FileSystemVersion need merging 2019-04-24
	assert all(['FileSequence' in str(imq) for imq in imseqs])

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

	name = os.path.basename(os.path.dirname(imseqs[0].files[0]))

	if step in ('light', 'render', 'preview'):
		if extract_passes:
			try:
				# Qvisten specific - extract render passes (aovs) based on the file name
				render_passes, beauty, colorspace = extract_render_passes(imseqs)
			except:
				# Obviosuly running this again doesnt help at all, but we can set a
				# breakpoint here and look at what's failing
				render_passes, beauty, colorspace = extract_render_passes(imseqs)
		else:
			render_passes, beauty = None, None, imseqs
		if not beauty:
			return []
		fsversion = FileSystemVersion(
			'code-notset', 'name-notset', beauty, render_passes, metadata = metadata
		)
	else:
		fsversion = FileSystemVersion(
			'CODE', name, imseqs, metadata = metadata
		)
	return fsversion # type: FileSystemVersion


def extract_render_passes(imseqs):
	# type: (list[FileSequence]) -> tuple[list, list]
	"""Extract passes/AOVs (beauty/rgba, diffuse, zdepth, etc) from a list of image sequences

    * `beauty` is new standard as of 2024 on FullGass,
       meaning rgba pass with '-beauty' in filename
    * `main` is the same type of rgba pass, but WITHOUT '-beauty'
       in the filename. This is still used on Sabeltann 2

    This function contains an INSANE amount of (hopefully) redundant error
    checking, for cases where we have both none-beauty and -beauty rgba passes
    in the same folder. This was a huge problem at some point, but surely
    won't happen again (hides under a table)

    For example, when given this list of image sequences: ::

       [<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-crypto_asset.%05d.exr 0-19>,
        <FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-crypto_material.%05d.exr 0-19>,
        <FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-crypto_object.%05d.exr 0-19>,
        <FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-emission.%05d.exr 0-19>,
        <FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-Z.%05d.exr 0-19>,
        <FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004.%05d.exr 0-19>,
        <FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004.%05d.jpg 0-19>]

    This is resolved to...::

        >>> aovs
        {  'Z': [<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-Z.%05d.exr 0-19>],
           'crypto_asset': [<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-crypto_asset.%05d.exr 0-19>],
           'crypto_material': [<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-crypto_material.%05d.exr 0-19>],
           'crypto_object': [<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-crypto_object.%05d.exr 0-19>],
           'emission': [<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004-emission.%05d.exr 0-19>] }
        >>> beauty
        [   <FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004.%05d.exr 0-19>,
            <FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004.%05d.jpg 0-19>]
	"""
	render_passes, beauty = None, None
	beauty, main, aovs = [], [], {}

	colorspace = 'ACEScg' if 'ACEScg' in imseqs[0].path_full else ''

	for imq in imseqs: # imq = imseqs[0]
		#re.search('(?:-v)(\d{3})((?:[.-])(\w+))?', 'q020.0_s002.0-main-v004-crypto_asset').groups()
		#re.search('(?:-v)(\d{3})((?:[.-])(\w+))?', 'q020.0_s002.0-main-v004.crypto_asset').groups()
		#re.search('(?:-v)(\d{3})((?:[.-])(\w+))?', 'q020.0_s002.0-main-v004').groups()
		# Fails on...
		#         q020.0_s001.0-crypto_asset.%05d.exr 1001-1001>
		name = imq.name

		# Naming used to be
		#     q002.0_s009.0-render-main-v002-CombinedDiffuse.%05d.exr,
		# cbut now it's
		#    q002.0_s009.0-render-main-v002-ACEScg-CombinedDiffuse.%05d.exr
		#                                   ~~~~~~~
		# Just fuck it for now and pretend like it's not there
		# Supposedly it will always be ACEScg, so let's go with that
		if colorspace:
			name = name.replace('-'+colorspace, '')

		match = re.search('(?:-v)(\d{3})((?:[.-])(\w+))?', name)
		if match:
			groups = match.groups()
			if len(groups)==3 and groups[2]:
				if groups[2].lower() in ('beauty', 'rgba'):
					# We no longer use 'beauty' in the file names (last seen in
					# Version id=230617 from 2022-08-04), but keeping this for backwards
					# compatibility. The beauty pass simply doesn't have any aov name
					# these days. For example...

					# q020.0_s002.0-main-v004               <-- beauty
					# q020.0_s002.0-main-v004-crypto_asset  <-- crypto_asset
					beauty.append(imq)
				else:
					aovs.setdefault(groups[2], [])
					aovs[groups[2]].append(imq)
			else:
				main.append(imq)
		else:
			# Try again with older regex that used to work until someone suddenly changed
			# render filename scheme, at some point in spring 2023
			## re.search("(?<=-v\d{3}\.)[\w-]+", name)
			main.append(imq)
	# ----------------------------------------------------------------------------------
	# Absolutely INSANE amount of bug checking, should probably deprecate
	# or move this cause its just too much...
	if main and beauty:
		# Old bugfix for cases where we had BOTH beauty and none-beauty RGBA
		# passes in same folder. Will probably start happening again the moment
		# I remove this, so not jinxing anything at the moment.
		if len(main)==2 and len(beauty)==1:
			if not sorted([x.filetype for x in main]) == ['exr', 'jpg']:
				return handle_error('Not exr/jpg 1', locals())
			if main[0].frameranges['existing'] != main[1].frameranges['existing']:
				return handle_error(
					'exr/jpg frames mismatch (%i/%i)'
					% (len(main[0].frameranges['existing']),
					   len(main[1].frameranges['existing'])),
					locals()
				)
			return aovs, main, colorspace

		elif len(main)==1 and len(beauty)==2:
			# Most likely jpg/exr mismatch - I think this used to be a problem
			# where exr would have beauty on filename while jpg did not. Again,
			# prtetty sure this is no longer the case in 2024, but not taking any chanses
			# anything
			if not sorted([x.filetype for x in beauty]) == ['exr', 'jpg']:
				return handle_error('Not exr/jpg 2', locals())
			if beauty[0].frameranges['existing'] != beauty[1].frameranges['existing']:
				return handle_error(
					'exr/jpg frames mismatch (%i/%i)'
					% (len(beauty[0].frameranges['existing']),
					   len(beauty[1].frameranges['existing'])),
					locals()
				)
			return aovs, beauty, colorspace

		elif len(main)==1 and len(beauty)==1:
			# Oh god i dont know...
			if not len(main[0].files) == len(beauty[0].files):
				handle_error('Total Fail 8981', locals())

			if not main[0].frameranges['existing']  == beauty[0].frameranges['existing']:
				handle_error('Total Fail 1221', locals())

			if main[0].filetype=='exr' and beauty[0].filetype=='jpg':
				handle_error('this_is_just_madness 1', locals())
				#this_is_just_fucking_madness(main[0], beauty[0])

			elif main[0].filetype=='jpg' and beauty[0].filetype=='exr':
				handle_error('this_is_just_madness 2', locals())
				#this_is_just_fucking_madness(beauty[0], main[0], DO_IT=True)
			else:
				handle_error('Unknown error 7356', locals())
			beauty = main + beauty

	elif main or beauty:
		# Most of the time we can PROBABLY ignore all the crap above and just focus on this
		if main:
			# From now on, we'll only deal with beauty, meaning the happy shiny RGBA pass
			# This is assuming that there wont be even MORE fuckups
			# 2024-09-20
			beauty = main
			del main

		filetypes = sorted(set([x.filetype for x in beauty]))
		# fixme:
		# exr, png, tif
		#     N:\spermageddon\feature\output\render\q202.0\shots\q202.0_s002.0\main-v005
		# exr only
		#     N:\spermageddon\feature\output\render\q202.0\shots\q202.0_s002.0\main-v005
		if filetypes==['exr']:
			handle_error('Only found exr with no jpg', locals())
		elif filetypes in (['jpg'], ['jpg']):
			handle_error('Only jpgh or png exr with no exr', locals())
		elif filetypes not in (['exr', 'jpg'], ['exr', 'png']):
			handle_error('Did not find pair of exr and jpg/png', locals())
		elif len(beauty)==2:
			# this lookin real good, we happy now
			pass
		else:
			handle_error('Shit got sick...', locals())
	return aovs, beauty, colorspace
# Sperm AOV fail
# N:/spermageddon/feature/output/render/q049.5/shots/q049.5_s004.0/Crowd-v003/q049.5_s004.0-Crowd-v003-crypto_asset.%05d.exr
# N:/spermageddon/feature/output/render/q070.0/shots/q070.0_s001.0/main_bg-v001/q070.0_s001.0-main_bg-v001.%05d.exr 1001-1001
"""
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
"""

def _test():
	import qshot.lib.qpath.file_sequence as qpseq
	import qshot.apps.scan_versions.find_versions_on_disk as fvd

	rootdir_sperm = fvd.get_render_rootdir(
		'spermageddon', 'q401.0', 'q401.0_s001.0',
		 projectdir='N:/spermageddon/feature',
		 step='render', check_exists=False
	)
	assert rootdir_sperm=='N:/spermageddon/feature/output/render/q401.0/shots/q401.0_s001.0'

	rootdir_sabel = fvd.get_render_rootdir(
		'sabeltann2', 'q401.0', 'q401.0_s001.0',
		 projectdir='N:/sabeltann2/feature',
		 step='render', check_exists=False
	)
	assert rootdir_sabel=='N:/sabeltann2/feature/output/render/q401.0/q401.0_s001.0'


	files = []
	for filename in [
		u'q020.0_s002.0-main-v004-crypto_asset.%05d.exr',
		u'q020.0_s002.0-main-v004.%05d.exr',
		u'q020.0_s002.0-main-v004.%05d.jpg',
		u'q020.0_s002.0-main-v004-crypto_material.%05d.exr',
		u'q020.0_s002.0-main-v004-crypto_object.%05d.exr',
		u'q020.0_s002.0-main-v004-emission.%05d.exr',
		u'q020.0_s002.0-main-v004-Z.%05d.exr'
		]:
		files.extend([('N:/spermageddon/feature/' + filename % i) for i in range(20)])

	imseqs = qpseq.extract_sequences(files, get_stats=False) # type: list[FileSequence]
	passes = fvd.extract_render_passes(imseqs)

	assert list(sorted(passes[0].keys())) \
		   == ['Z', 'crypto_asset', 'crypto_material', 'crypto_object', 'emission']
	assert str(passes[1][0]) \
		   == '<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004.%05d.exr 0-19>'
	assert str(passes[1][1]) \
		   == '<FileSequence N:/spermageddon/feature/q020.0_s002.0-main-v004.%05d.jpg 0-19>'
