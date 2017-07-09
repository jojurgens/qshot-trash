from __future__ import division
import os
import re
import datetime as dt
import qconfig.naming as qname
from qshot.lib.timedate import epoch_to_datetime
from qshot.lib.qpath import Path
import qshot.lib.qpath.imseq
from qshot.loggers import register_logger
_debug = register_logger('qshot.entities.version.version').debug

JPG_ALWAYS_PROXY = True

class FileSystemVersion(object):
	'''Represents a version on disk. The class' structure is similar to the database
	Version class, but this only works with existing files and is completely
	independent of the database.

	Usually, we will find a collection of image sequences, sort them into versions,
	then save that to the database. From that point on, we should generally use
	the database Version class; not this one.'''
	__debug = register_logger('qshot.projectpaths.ImseqVersion').debug

	_defaults = {
	    '_fullres': [],
	    '_proxy': [],
	    'errors': [],
	    #'code': '',
	    #'name': '',
	    'dates': {},
	    'equal_length': None,
	    'filetypes': [],
	    #'id_passes': {},
	    'imseqs': [],
	    #'missing_frameranges': [],
	    'missing_frameranges': '',
	    'missing_frames': [],
	    'overshoot': None,
	    'path_root': '',
	    'path_base': '',
	    'path_full': '',
	    #'render_passes':{},
	    'size': 0
	}
	def __init__(self,
	             code,
	             name = '',
	             imseqs = None,
	             render_passes = None,
	             id_passes = None,
	             get_date = False,
	             get_size = False,
	             placeholder = False,
	             metadata = None,
	             requires_fullres = True,
	             requires_proxy = True,
	             requires_one_imseq_per_type=True,
	             FASTWALK = False):
		####self.__debug(str(locals()))

		for (key, default) in self._defaults.items():
			if isinstance(default, list):
				default = []
			if isinstance(default, dict):
				default = {}
			self.__dict__[key] = default

		self.FASTWALK     = FASTWALK
		self.code         = code or imseqs[0].name
		self.name         = name or self.code
		self.metadata     = metadata or {}
		self._placeholder = placeholder
		self.id_passes    = id_passes or {}
		self.render_passes = render_passes or {}
		self.args = {
		    'requires_fullres': requires_fullres,
		    'requires_proxy': requires_proxy,
		    'requires_one_imseq_per_type': requires_one_imseq_per_type}

		if placeholder:
			return

		# ----------------------------------------------------------------------
		# set beauty - fullres/proxy, date/size, framerange, etc
		self.filetypes = sorted(set([imq.filetype for imq in imseqs]))
		self._set_imseq_properties(imseqs, render_passes, id_passes)
		self._set_date_size_properties()
		#self._extract_path_root_base()
		self._set_framerange_properties()
		# TODO: self._assert_equal_length
		# TODO: self.framerange_overshoot

		if self._fullres:
			imq = self._fullres[0]
		else:
			imq = self._proxy[0]

		self.__dict__.update({ # DO THE PROJECTDIR THING HERE!
		    'path_root': imq.path_root,
		    'path_base': os.path.splitext(imq.path_base)[0]+'.%s',
		    'path_full': imq.path_full
		})
		# fucking bugfix - NO DONT DO IT, must be fixed in db first
##		if self.path_base == '.%s':
##			self.path_base = ''

		main_imseq = self.imseq()
		self.start = main_imseq.start
		self.end   = main_imseq.end
		self.length= main_imseq.length # hmmm, maybe get from both?

		self._detect_errors()

	def __getitem__(self, key):
		return self.__dict__[key]
	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def __repr__(self):
		try:
			if self.path_base not in (None,'','.%s'):
				return '<FileSystemVersion "%s" at %s>' % (self.path_base, hex(id(self)))
			else:
				path_hack = self.path_full.split('/footage/')[-1]
				return '<FileSystemVersion "%s" at %s>' % (path_hack, hex(id(self)))
		except:
			return super(FileSystemVersion, self).__repr__()

	def _detect_errors(self):
		HAKKEBAKKE = self.metadata.get('projectname')=='hakkebakke'
		SOLAN3 = self.metadata.get('projectname')=='solan3'
		step = self.metadata.get('step')
		if self.missing_frames and step not in ('cleanup','denoise'):
			# todo: missing frames in proxy/fullres
			miss = len(self.missing_frames)
			print '    Missing frames', self.path_full
			self.errors.append('#0:Missing %i frame%s'\
			                   % (miss, ('','s')[miss>1]))
			del(miss)

		if HAKKEBAKKE and step=='comp':
			wrong_date = False
			for imq in self.imseqs:
				if '2016-09-13' in imq.dates['days'] or '2016-09-12' in imq.dates['days']:
					wrong_date = True
					break
			if wrong_date:
				self.errors.append('#6:Date unknown')
			else:
				self.errors.append('#6:Date ok')

##		#MUST_HAVE_FULLRES = True
##		#MUST_HAVE_PROXY = True
##		#ONE_IMSEQ_PER_TYPE = True

		if not HAKKEBAKKE and step=='shoot'\
		   and 'knerten4/footage/takes' not in self.path_base:
			# Dont check for version number on knerten
			# todo 2017 - why is there an exception for Hakkebakke here?
			version_numbers = extract_version_number(self.path_full, False)
			if not isinstance(version_numbers, int):
				if not version_numbers:
					print '    Missing version number', self.path_full
					self.errors.append('#3:Missing version number')
				elif len(version_numbers) > 1:
					print '    Version number mismatch', self.path_full
					self.errors.append('#1:Version number mismatch')

		if self.args['requires_fullres'] and not self._fullres\
		   and step not in ('layout','block','anim','cache_anim'):
			print '    Missing fullres', self.path_full
			self.errors.append('#2:Missing fullres')

		if self.args['requires_proxy'] and not self._proxy:
			print '    Missing proxy', self.path_full
			self.errors.append('#2:Missing proxy')

		if HAKKEBAKKE and step=='comp':
			# hakkebakke hack
			if 'exr' not in self.filetypes:
				print '    Missing exr', self.path_full
				self.errors.append('#5:Missing exr')
			if 'exr' in self.filetypes and 'dpx' in self.filetypes:
				print '    Both exr/dpx', self.path_full
				self.errors.append('#5:Both exr/dpx')

		if self.args['requires_one_imseq_per_type']:
			# hack - dont do this with stop motion, because of X1 X2 X3 takes
			if not HAKKEBAKKE and not SOLAN3:
				if len(self._fullres)>1:
					print '    More than one fullres image sequence', self.path_full
					self.errors.append('#1:More than one fullres image sequence')
				if len(self._proxy)>1:
					print '    More than one proxy image sequence', self.path_full
					self.errors.append('#1:More than one proxy image sequence')

		# Compare length only checks first - should check all
		# But if multiple imseqs, comparing lengths just gets hard
		if HAKKEBAKKE and step=='comp':
			lengths = []
			for imq in self.imseqs:
				lengths.append(len(imq.files))
			if len(set(lengths)) > 1:
				self.errors.append('#1:ImSeqs with different lengths')
		else:
			if len(self._fullres)==1 and len(self._proxy)==1:
				len_fullres, len_proxy = len(self._fullres[0].files), len(self._proxy[0].files)
				if len_fullres != len_proxy:
					print '    Fullres/proxy different lengths', self.path_full
					self.errors.append('#1:Fullres/proxy different lengths (%i/%i)'\
						               % (len_fullres, len_proxy))

		# check date mismatch
		# this won't work properly on Hakkebakke due to rerenders
##		if len(self.imseqs)>1:
##			frames = {}
##			for imq in self.imseqs:
##				for f in imq.files:
##					if self.metadata.get('projectname')=='hakkebakke'\
##					   and 'exr' in self.filetypes and 'dpx' in self.filetypes\
##					   and f.name.endswith('dpx'):
##						continue
##					ff = Path(f.path).splitnum()
##					frames.setdefault(ff[1], [])
##					frames[ff[1]].append(f)
##		timediff = {}
##		max_diff = []
##		if self.metadata.get('projectname')=='hakkebakke':
##			for framenum, files in frames.items():
####				proxy = [x for x in files if x.path.name.endswith('pg')]
####				hires = [x for x in files if x.path.name.endswith('dpx') or x.path.name.endswith('exr')]
####				if proxy and hires:
####					proxy = epoch_to_datetime(proxy[0].stat().st_mtime)
####					hires = epoch_to_datetime(hires[0].stat().st_mtime)
##				dates = sorted([epoch_to_datetime(x.stat().st_mtime) for x in files])
##				dates.reverse()
##				for d in dates[1:]:
##					diff = (dates[0] - d).seconds
##					if diff > 60:
##						max_diff.append(diff)
##						timediff[framenum] = [diff,files]
##		if timediff:
##			max_diff = sorted(max_diff)
##			if max_diff[-1] < 3600:
##				#max_diff = '{0:.1f} min'.format(max_diff[-1]/60)
##				max_diff = '%i min' % (max_diff[-1]/60)
##			else:
##				#max_diff = '{0:.1f} h'.format(max_diff[-1]/60/60)
##				max_diff = '%i hr' % (max_diff[-1]/60/60)
##			self.errors.append('#1:Hires/proxy date mismatch (%s)' % max_diff)

		# don't repeat same error
		self.errors = sorted(set(self.errors))


	def _set_date_size_properties(self):
		# date / size
		# todo: Should date just be beauty? Yeah, I think so
		# well - need project specific get_beauty_pass() method then
		if self._fullres:
			self.dates = self._fullres[0].dates
		elif self._proxy:
			self.dates = self._proxy[0].dates
		else:
			self.dates = dict((k,v) for k in ('oldest','newest','first','last',
		                                      'days','timerange'))

		if all([imq.size is not None for imq in self.imseqs]):
			self.size = sum([imq.size for imq in self.imseqs])
		else:
			self.size = None


	def _is_proxy(self, filetype): # extract to function
		if JPG_ALWAYS_PROXY and filetype in ('jpg', 'jpeg'):
			return True
		if filetype in ('jpg', 'jpeg', 'png')\
	       and ('exr' in self.filetypes or 'dpx' in self.filetypes):
			return True
		return False


	def _set_imseq_properties(self, imseqs, render_passes, id_passes):
		imseqs = imseqs or []
		render_passes = render_passes or {} # too project specific
		id_passes = id_passes or []
		for imq in imseqs:
			if self._is_proxy(imq.filetype):
				self._proxy.append(imq)
				imq.type = 'proxy'
			else:
				self._fullres.append(imq)
				imq.type = 'fullres'

		# set passes
		for passes in render_passes.values():
			for p in passes:
				p.type = 'render_pass'
				p.code = '%s-%s' % (p.name, Path(p.files[0]).parent.name) # breakpoint 2015-05-23

		for passes in id_passes:
			for p in passes:
				p.type = 'idpass'
				p.code = '%s(%s)' % (p.name, Path(p.files[0]).parent.name) # breakpoint 2015-05-23

		# all imseqs
		self.imseqs = imseqs
		for passes in self.render_passes.values():
			imseqs.extend(passes)
		imseqs.extend(self.id_passes)
		return imq

	def _set_framerange_properties(self):
		missing_ranges = []
		self.missing_frames = []
		for imq in self.imseqs:
			if imq.frameranges['missing_ranges']:
				missing_ranges.extend(imq.frameranges['missing_ranges'])

		missing_ranges2 = []
		for r in missing_ranges:
			if r not in missing_ranges2:
				missing_ranges2.append(r)
				self.missing_frames.extend(r)

		missing_ranges2 = sorted(missing_ranges2)
		self.missing_frames = sorted(set(self.missing_frames))
		#self.missing_frameranges = missing_ranges2
		self.missing_frameranges = \
		    qshot.lib.qpath.imseq.range_str(sorted(missing_ranges2))

		# todo: only assert equal length on beauty/proxy?
		length = self.imseqs[0].length
		#if self._fullr
		# deprecate equal_length? That's covered by error messages
		# Not including it in db Versions any longer
		self.equal_length = all([imq.length==length for imq in self.imseqs[1:]])

		self.overshoot = None
		# test this!
		shot_start = self.metadata.get('cut_in')
		shot_end = self.metadata.get('cut_out')
		if shot_start is not None and shot_end is not None:
			if any([(imq.start < shot_start or imq.end > shot_end)\
			                      for imq in self.imseqs]):
				imq # breakpoint
			self.overshoot = any([(imq.start < shot_start or imq.end > shot_end)\
			                      for imq in self.imseqs])


	def exists(self):
		'''Assert that the *first* file exists'''
		if not self.files:
			return False
		return os.path.exists(self.files[0])


	def files2(self):#, prefer_proxy=True):
		# todo: bounce or copy down to Imseq
		files = None
		if self._proxy:# and prefer_proxy:
			#if not isinstance(self._proxy[0].files[0], Path):
			#	self._proxy[0].files = map(Path, self._proxy[0].files)
			return self._proxy[0].files
		elif self._fullres:
			#if not isinstance(self._fullres[0].files[0], Path):
			#	self._fullres[0].files = map(Path, self._fullres[0].files)
			return self._fullres[0].files
		return []


	@property
	def files(self):
		return self.files2()


	def imseq(self, prefer='fullres'):
		if prefer=='fullres' and self._fullres:
			return self._fullres[0]
		elif self._proxy:
			return self._proxy[0]

		last_file = self.files2()[0]
		self.date_lastfile = Path(last_file).modified().datetime
		#self.modified_str = self.modified_datetime.str

		age = hlp.time_pretty(dt.datetime.now() - self.date_lastfile,
				              False, h=False, m=False, s=False)
		self.age = age


	@property
	def parent(self):
		return Path(self.files[0]).parent


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------



def extract_version_number(name, raise_if_not_single_number=True):
##	# I'm an amateur, should use regex for this
##	# name = 'n:/name
##	splits = (os.path.splitext(name)[0].replace('/','@')\
##	          .replace('\\','@').replace('_','@').split('@'))

	splat = [x for x in re.split(r'[\W_]+', name) if x]
	version_numbers = []
	for token in splat:
		if token[0]=='v' and [x.isdigit() for x in token[1:]]:
			version_numbers.append(int(token[1:]))

	if not version_numbers:
		if raise_if_not_single_number:
			raise Exception('No version numbers found')
		else:
			return []

	version_numbers = list(set(version_numbers))
	if len(version_numbers) > 1:
		if raise_if_not_single_number:
			raise Exception('More than one version number found')
		else:
			return version_numbers
	return version_numbers[0]

##print extract_version_number('x/v001/aa_v001.ping', False)
##print extract_version_number('x/v001/aa_v002.ping', False)

def is_versionname(name, steps=None):

	def is_version_number(chunk):
		if not chunk:
			return False
		if len(chunk)==1:
			return chunk.isdigit()
		return chunk[0]=='v' and [x.isdigit() for x in chunk[1:]]

	# todo: move steps ONE place
	steps = steps or ['block','anim','light','render','comp',
	                  'clean', 'fx', 'cleanup', 'vfx', ]

	splat = name.replace('-','_').split('_')

	if not len(splat)>2:
		return False

	if not qname.is_shotname('{0}_{1}'.format(*splat)): # no no, assumes too much
		return False

	if not splat[2].split('-')[0] in steps: # cleanup pelle solan version names xxx-v001 or xxx_v001
		# maybe ok if v001 in name after shotname?
		if is_version_number(splat[2].split('-')[0]):
			# QVISTEN SOLAN HACK
			return True
		return False

	if len(splat)>3:
		if not is_version_number(splat[3]):
			# QVISTEN HACK
			if not any([splat[3].startswith(x) for x in ('2011','2012','2013')]):
				return False
	else:
		splot = splat[2].split('-')[-1]
		if not is_version_number(splot[0]):
			return False

	return True

##assert is_versionname('q002.0_s001.0_comp_v001.0001.jpeg')
##assert is_versionname('q002.0_s001.0_v001.0001.jpeg')
##assert not is_versionname('q002.0_s001.0_jalla.0001.jpeg')
##assert not is_versionname('q002.0_s001.0_animation_t001_X1.0001.jpeg')
##assert is_versionname('q002.0_s001.0_main_v001')
##assert is_versionname('q002.0_s001.0_render_v001')

def get_latest_version(step, versions, master_only=False):
	# Only used by rv.get_playlist_from_tasks, maintenance.shot_set_thumbnail_from_version
	versions_all = versions[:]# debug
	if not versions:
		return None
	if versions[0]['projectname'] in ('solan', 'pelle2'):
		import qshot.entities.version.version as COCK
		if step in ('render', 'light', 'comp'):
			versions = [v for v in versions if COCK.is_versionname(v['code'])]

	if step:
		versions_w_step  = [v for v in versions if v['step']==step]
		if master_only:
			versions_w_step = [v for v in versions if v['step']==step and v['master']]
		if not versions_w_step and step in ('layout','block'):
			# rulletrappen hack 2014-01-07
			versions_w_step = [v for v in versions if v['step']=='anim']

	versions_w_step = sorted(versions_w_step, key=lambda v: v['newest'])

	if versions_w_step:
		#prinxt versions[-1]['code']
		return versions_w_step[-1]


def latest_version(versions):#, completion=75, strict_naming=True, auto_skip_test=True):
	'''Figure out latest proper version from a list of
	:class:`qshot.entities.version.model.Version`` objects.'''
	_debug('')
##	# ensure that all versions belomg to same entity
##	# todo: fix this when versions only have one parent - IF they do
##	shots = []
##	for v in versions:
##		if 'shots' not in v.__dict__:
##			prinxt 'SQL lazy query: %s.shots' % v
##		shots.extend(v.shots)
##
##	if not len(set(shots))==1:
##		raise ValueError('List of versions can only belong to a single shot')

	# todo: sql CURRENT setting
	# todoL warning if CURRENT is not latest
	if not versions:
		return None
	import qshot.entities.version.version as COCK
	if versions[0]['projectname'] in ('solan', 'pelle2'):
		versions_proper = [v for v in versions if COCK.is_versionname(v['code'])]
	else:
		versions_proper = versions
	#for v in versions
	versions_sorted = sorted(versions_proper, key=lambda v: v['newest'])
	return versions_sorted and versions_sorted[-1] or None


def other_versions(versions, latest=None):
	_debug('')
	latest = latest or latest_version(versions)
	others = [v for v in versions if v is not latest]
	others_sorted = sorted(others, key=lambda v: v['newest'])
	return others_sorted



def get_path_template(projectname, seqname, shotname, step, version='VERSION',
                      projectpaths=None, projectdir=''):
	"""Get the image sequence for a specific pipeline step;
	eg *preview/seq/shot/block, preview/seq/shot/anim/."""
	_debug(str(locals()))
	import qshot.projectpaths as prp
	projectpaths = projectpaths or prp.ProjectPaths(projectname,
	                                                projectdir=projectdir)

	if 'image_sequence_' + step in projectpaths.paths: # ie 'image_sequence_animatic'
		pth = projectpaths.get(('image_sequence_' + step),
				               seqname=seqname, shotname=shotname, step=step,
				               version=version)
		if projectname=='knutsen':
			pth = pth.replace('%04d', '%05d')
	else:
		pth = Path(projectpaths.get(('image_sequence'),
		                            seqname=seqname, shotname=shotname, step=step,
		                            version=version).format(step=step))

##		pth = self.get(('image_sequence'),
##				       seqname=seqname, shotname=shotname, step=step, version=version)
	return pth





if __name__=='__main__':
	import qshot.lib.qpath.imseq as qpath_imseq
	files = ['a/x.%02d.exr'%i for i in range(20)]
	imseqs = qpath_imseq.extract_sequences(files)
	v = FileSystemVersion(None, None, imseqs)

	assert len(v._fullres[0].files) == 20
	assert len(v._proxy) == 0
	assert len(v.imseqs) == 1
	assert v.files == v._fullres[0].files
	assert v.parent == 'a'

	assert (v.code, v.name) == ('x','x')
	assert (v.start, v.end, v.length) == (0,19,20)
	assert v.filetypes == ['exr']
	assert v.metadata == {}
	assert v.missing_frameranges == ''
	assert v.missing_frames == []
	assert v.overshoot is None