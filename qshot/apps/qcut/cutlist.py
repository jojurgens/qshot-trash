"""
NEW FUCKER:

Get sequences in project
Get tracks in sequence
Get media, bins lala


Hmmm, each reader reads whole file, only extracts relevant?
OR read line by line, put things where they belong
"""


import time
import sys
from math import floor
import random
import pprint
from UserList import UserList

from qshot.lib.qpath import Path
import finalcut.fcp_read as fcp_read
import config as CONFIG
import __init__ as _init
import projectpaths.projectpaths as projectpaths
import util
UserError = CONFIG.UserError
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

def log(text):
	pass

OFFSET_SHOT = 1001
OFFSET_MINIMUM_GAP = 200
OFFSET_START_ON_HUNDRED = True
OFFSET_START_ON_HUNDRED_plus_one = True

if OFFSET_START_ON_HUNDRED and OFFSET_START_ON_HUNDRED_plus_one and OFFSET_SHOT in (101, 1001):
	# Starting on 101, not 100, so add 1 to the value after it's been set to the nearest hundred
	OFFSET_ONE = 1
else:
	OFFSET_ONE = 0

PUSH_TO_HUNDRED = 100
PLUS_ONE = 1
MINUS_ONE = 1
ZERO = 0


class CutList(object):
	_log = register_logger(_LOGNAME+'.CutList')
	_log.debug2 = lambda x: x
	__version__ = '1.1.1'
	def __init__(self,
	             data_file = '',
	             data = None,
	             project = '',
	             fps = 25,
	             padding = 4,

	             #seq_index = 0,
	             maya = False,
	             overrides = None,

	             seqname = '',

	             fcp_reader_class = fcp_read.Importer,
	             empty = False,
	             **kwargs):
		self._log.info(str(data_file))
		self.PROJECT = project
##		if not projectname:
##			raise ValueError('missing projectname')

		self.args = locals().copy()
		self.args.update(kwargs)
		kwargs = locals().copy()
		del(self.args['self'], self.args['kwargs'], self.args['project'])
		self.__dict__.update(self.args)

		print "\nCutList('%s')" % data_file

		self.edit_paths = None
		self.overrides = {}

		self.classes = {
		    'fcp_reader_class': fcp_reader_class
		}
		if empty:
			# Nothing more to do here
			self.shots = []
			return
		else:
			if data:
				# user passed shotlist
				self.shots = data
			else:
				# parse xml (or edl, csv etc in the future)
				self.init_data(**self.args)

		# Apply framenumber overrides
		# This is always applied - even if values arent changed -
		# so we can reset values to default if they've been overridden previously
		# because ..orig stufff is tupid, do that  better
		if not self.is_empty(): # TEMP HACK
			self.apply_overrides()#offset_global_apply, offset_global_value)
			if maya:
				self.apply_final_maya_cleanup_2014()

	def _get_class(self, name):
		if name=='Importer':
			return fcp_read.Importer
		if name=='Publish':
			import publish
			return publish.Publish
		if name=='ProjectPaths':
			return projectpaths.Paths

	def apply_overrides(self):#, offset_global_apply, offset_global_value):
		self._log.debug('')
		args = self.args
		print 'CutList.apply_overrides', str(args)

		if not self.PROJECT['code']=='solan':
			self.set_startframe_local()#**self.args)
			self.rename_shots() # hmmm

##		# if solan and blah blah blah
##		# auto override banana galore
##		self.set_image_sequence('imseq', args['imageplanes_create'],
##		                        args['imseq_use_editdir'], args['imseq_use_shotdir'])

		self.overrides = self.get_overrides()

	def apply_final_maya_cleanup_2014(self):
		self._log.debug('')
		util.fixCameras()
		util.lockShit()
		util.setCameraSettings()
		seqname = self.seqname or self[0]['name'].split('_')[0]
		util.saveScene(self.PROJECT['code'], seqname)

	def init_data(self, data_file, **kwargs):
		self._log.debug('')
		tm = time.time()
		data_file = Path(data_file)

		cache = None
		if data_file.lower().endswith('.xml'):
			cache = Path(data_file.parent, 'cache', data_file.stem + '.pcl')
		elif data_file.lower().endswith('.pcl'):
			cache = Path(data_file)

		if not data_file:
			raise ValueError('not data source given')
		if not data_file.exists():
			raise OSError('Could not find '+data_file)

		if data_file.ext.lower() not in ('.xml', '.pcl'):
			raise OSError('Wrong filetype. Must be pcl or xml; got '+data_file.ext)

		if 1:# not shotdata:
			self.xml_reader = self.xml_read(data_file)

			shotlist = self.xml_reader.SHOTS2
			shotlist = self.sort_shots(shotlist)
			shotdata = fcp_read.extract_data(shotlist)

			# convert Autodesk dict to ours (field names etc)
			shotdata_translated = _translate(shotdata, self.fps)

			# convert Autodesk dict to ours (field names etc)
			shots = self._getShots(shotdata_translated)
			self.shots = shots

			cache.write(shots, pickle=True)

		return self.shots

	def __get_class(self, name):
		if name in ('class_Publish', 'class_CutListToShotgun', 'class_PublishThumbnails'):
			import publish

		if name == 'class_Importer':
			return self.args.get(name, fcp_read.Importer)
		elif name=='class_Publish':
			return self.args.get(name, publish.Publish)
		elif name=='class_CutListToShotgun':
			return self.args.get(name, publish.CutListToShotgun)
		elif name=='class_PublishThumbnails':
			return self.args.get(name, publish.PublishThumbnails)

	def xml_read(self, data_file):
		self._log.debug('')
		overrides = self.get_overrides()
		IMPORTER = self._get_class('Importer')
		reader = IMPORTER(maya=self.args['maya'],
##		                  #seq_index=self.args['seq_index'],
		                  imageplanes_create = False,
		                  overrides = overrides)
		reader.doIt(data_file)
		return reader

	def xml_write(self):
		self._log.debug('')
		pass

	def get_cache_dir(self):
		self._log.debug('')
		return Path(Path(self.args['data_file']).parent, 'cache')

	def get_thumb_dir(self):
		self._log.debug('')
		return Path(Path(self.args['data_file']).parent, 'thumbnails/128')

	def _getShots(self, shotdata):
		self._log.debug2('')
		# todo: filterfunc
		shots = []
		for s in shotdata:
			# TODO: Avoid big quicktime of whole thing
			shots.append(s)
		return shots

	@property
	def seq_info(self):
		self._log.debug('')
		return self.xml_reader.seq_info

	def get_seqname(self, from_edit=False, from_filename=True):
		'''Get sequence name (from seq name in edit, xml/edl name, or whatever's
		passed to the constructor.'''
		self._log.debug2('')
		if self.args['seqname']:
			return self.seqname
		#return Path(self.args['data_file']).stem # QVISTEN

		if from_filename:
			return Path(self.args['data_file']).stem.split('_')[0] # QVISTEN
		else:
			raise NotImplementedError('seqname from edit')
##			if hasattr(self, 'xml_reader'):
##				return self.xml_reader.translator.getSequences_all().keys()[0]
##			else:
##				return 'UNKNOWN'

	def set_seqname(self, name):
		self._log.debug('')
		self.seqname = name
		if hasattr(self, 'shots_renamed'):
			self.rename_shots()

	def create_shots(self, **kwargs):
		self._log.debug('')
		args = self.args.copy()
		args.update(kwargs)
		del(self.xml_reader, self.shots)
		self.init_data(self.args['data_file'], maya='maya' in sys.executable,
		              overrides=self.overrides, **kwargs)

	def publish(self, shots=None, test=False, logger=None, shots_disabled=False):
		self._log.debug('')
		raise Exception('Not implemented')


	def find_on(self, framenumber):
		'''Find all shots on given frame.'''
		self._log.debug('')
		return self.find(framenumber, framenumber+1, outside=True)


	def find(self, edit_in=None, edit_out=None, outside=False): # Shot.find(1,2).cuts.find(22)
		'''Find shots by position in edit.

		 * If only ``edit_in`` is given, returns all shots from that point and after.
		 * Same with ``edit_out``
		 * If ``outside`` is True, also returns shots where either start or end
		   of shot is within given range.
		 '''
		self._log.debug('')
		return find_shot_in_edit(edit_in=edit_in, edit_out=edit_out, outside=outside)

	def is_empty(self):
		self._log.debug2('')
		return len(self.shots)==1 and all(v is None for v in self.shots[0].values())

	def get_editdir_paths(self, seqname, shotname, cut_in):
		self._log.debug2('')
		if not self.edit_paths:
			get_edit_paths = projectpaths.Paths().get_edit_paths
			self.edit_paths = get_edit_paths(#placeholder_strings = True,
			                                 projectname = self.PROJECT['code'],
			                                 project_type = 'feature',
			                                 projectdir = 'N:/' + self.PROJECT['code'], # duck me
			                                 seq_based = True,
			                                 cut_in = '#',
			                                 seqname = 'SEQ_NAME',
			                                 shotname = 'SHOT_NAME',
			                                 step = 'animatic',
			                                 imseq_separator = '_')

		ppaths = self.edit_paths.replace([('SEQ_NAME',seqname),
		                                  ('SHOT_NAME', seqname),
		                                  ('#', str(cut_in).zfill(self.padding))],
		                                  return_dict = True)

		return ppaths

	def get_overrides(self):
		self._log.debug2('')
		#return big_buck_overrides.TEST_OVERRIDES
		if self.args['overrides']:
			# second run - refactor some sunny day
			return self.args['overrides']
		overrides = {}
		if not hasattr(self, 'shots'):
			# initial load; shots not parsed yet
			return {}
		for s in self.shots:
			for k in ('cut_in', 'cut_out', 'edit_in', 'edit_out', 'clip', 'name'):
				if s[k] != s.get(k+'_orig'):
					overrides.setdefault(s['id'], {})
					overrides[s['id']][k] = s[k]
			# HACK to pass imseq to creator, this needs cleaning when creating
			if s.get('imseq') and overrides.get(s['id']):
				overrides[s['id']]['clip'] = s['imseq']
		return overrides



##	def set_image_sequence(self, key, do_it, use_editdir=True, use_shotdir=False):
##		'''Attempts to figure out which image sequence to use, based on EditPaths
##		settings. If edit project already uses image sequences, we'll just use that.
##
##		cut_in------------------------><--------------------------cut_out
##		head_in---> <-------source_in    source_out--------> <---tail_out
##		            <-------edit_in      edit_out----------> <---tail_out
##		|----------|----------------------------------------|-----------|
##		|          |                                        |           |
##		|----------|----------------------------------------|-----------|
##		'''
##		self._log.debug2('')
##		def is_imseq(pth):
##			# Check if already using image sequence in Premiere.
##			# (Not in FinalCut. For obvious reasons. How pathetic)
##			ext = Path(pth).ext[1:].lower()
##			return ext in ('jpg', 'png')
##
##		if not do_it and key=='clip':
##			# I think we're restoring to original here. How is this called?
##			for s in self.shots:
##				s['clip'] = s['clip_orig']
##		else:
##			seqName = self.get_seqname()
##
##			for s in self.shots:
##				clip = Path(s['clip'])
##				edit_paths = self.get_editdir_paths(seqName, s['name'], s['cut_in_orig'])# apply override on imseq?
##
##				if self.PROJECT['code']=='solan2':
##					seqname = s['name'].split('_')[0]
##					shotname = s['name']
##					num = s['edit_in']
##					imseq = r'N:\solan2\editorial\animatic\animatic2\{seqname}\{shotname}\{shotname}.{num:05d}.jpg'
##					imseq = imseq.format(**locals())
##				else:
##					imseq = edit_paths['image_sequence']
##
##				s[key] = imseq
##				s['image_sequence'] = imseq
##				s['clip'] = imseq
##				s['clip_orig'] = imseq
##				s['thumbnail'] = imseq
##
##
##		self.overrides = self.get_overrides()

	def sort_shots(self, shotlist):
		self._log.debug2('')
		try:
			return sorted(shotlist, key=lambda dct: dct['startTime'])
		except:
			return sorted(shotlist, key=lambda dct: dct.CUT_IN)

	def rename_shots(self, seqname=''): # 2013 herman conf> seq in name
		# get seq name (from seq name in edit, xml/edl name, or whatever's passed in)
		seqName = seqname or self.get_seqname()
		self._log.debug('')
		num = 1
		for i,s in enumerate(self.shots):
			s['name'] = seqName + '_' + 's%03d.0' % (i+1)
			self.overrides[s['id']] = {
			    'name': s['name']
			}
		self.shots_renamed = True



	OFFSET_SHOT = 1001
	OFFSET_MINIMUM_GAP = 200
	OFFSET_START_ON_HUNDRED = True
	OFFSET_START_ON_HUNDRED_plus_one = True

	def set_startframe_local(self,
	                         offset_start_on_hundred = OFFSET_START_ON_HUNDRED,
	                         offset_minimum_value = OFFSET_MINIMUM_GAP,
	                         offset_start_on_hundred_plus_one = True,
	                         **swallow):
##		options = {'start_on_100': offset_start_on_hundred,
##		           'mimimum_gap': offset_minimum_value,
		# dirtyy backw comp code
		OFFSET_START_ON_HUNDRED = offset_start_on_hundred
		OFFSET_MINIMUM_GAP = offset_minimum_value
		PLUS_ONE = 1 if offset_start_on_hundred_plus_one else 0

		self._log.debug2('')
		SHOTS = self.shots
		offset_shot = OFFSET_SHOT

		def set_values(s, cut_in, cut_out):
			#print s['name'], s['cut_in'], s['cut_out'], cut_in, cut_out
			if (cut_in, cut_out) == (None, None):
				s['cut_in']  = s['cut_in_orig']
				s['cut_out'] = s['cut_out_orig']
			else:
				s['cut_in']  = cut_in
				s['cut_out'] = cut_out

		# first reset previous changes
		for i, s in enumerate(SHOTS):
			set_values(s, None, None)
			s['cut_order'] = i
		del(i, s)

		# ----------------------------------------------------------------------
		# APPLY OFFSET
		if offset_shot is not None:
			offset_shot = offset_shot - SHOTS[0]['cut_in']
			for i, s in enumerate(SHOTS):
				set_values(s, s['cut_in_orig']+offset_shot, s['cut_out_orig']+offset_shot)
			del(i, s)

		# ----------------------------------------------------------------------
		# APPLY START ON HUNDRED
		if OFFSET_START_ON_HUNDRED:
			for i, s in enumerate(SHOTS):
				if i==0 and offset_shot is not None:
					pass
				elif i==0:
					if s['cut_in'] < 100:
						set_values(s, 100+OFFSET_ONE, s['cut_out']-s['cut_in'] + 100 + OFFSET_ONE)

				else:
					previous_shot_out = SHOTS[i-1]['cut_out']
					push = int(floor((previous_shot_out + PUSH_TO_HUNDRED) / 100) * 100) + OFFSET_ONE
					cut_out = push + (s['cut_out'] - s['cut_in'] + ZERO)
					set_values(s, push, cut_out)
					del(previous_shot_out, push, cut_out)
			del(i, s)

		# ----------------------------------------------------------------------
		# APPLY MINIMUM GAP
		if OFFSET_MINIMUM_GAP:
			push = 0
			for i, s in enumerate(SHOTS):
				if i==0:
					continue
				elif i <= len(SHOTS):

					distance_to_prev = s['cut_in'] - SHOTS[i-1]['cut_out'] - MINUS_ONE
					#s['name'] += 'c: %s %s' % (s['cut_out'], s['cut_in'])

					if distance_to_prev <= OFFSET_MINIMUM_GAP + PLUS_ONE:
						push += OFFSET_MINIMUM_GAP
						set_values(s, (s['cut_in']  + push), (s['cut_out'] + push))
					del(distance_to_prev)


				if OFFSET_START_ON_HUNDRED:
					# have to push to hundred again if we applied minimum offset
					for i, s in enumerate(SHOTS):
						if i==0:
							pass
						else:
							previous_shot_out = SHOTS[i-1]['cut_out']
							push = int(floor((previous_shot_out + PUSH_TO_HUNDRED) / 100) * 100) + OFFSET_ONE
							cut_out = push + (s['cut_out'] - s['cut_in'] + 0)
							if push - previous_shot_out < OFFSET_MINIMUM_GAP + -1:#wtf
								push += OFFSET_MINIMUM_GAP
								cut_out += OFFSET_MINIMUM_GAP
							set_values(s, push, cut_out)
							del(previous_shot_out, cut_out)
			del(i, s, push)

		# Calculate gaps between shots
		# We'll need these when calculating audio offset
		for i, s in enumerate(SHOTS):
			if i > 0:
				s['gap_before'] = s['cut_in'] - SHOTS[i-1]['cut_out'] - MINUS_ONE
			if i < len(SHOTS)-1:
				s['gap_after'] = SHOTS[i+1]['cut_in'] - s['cut_out'] - MINUS_ONE
		del(i)

		# wrapping up
		[_set_duration_summary(s) for s in SHOTS]
		self.overrides = self.get_overrides()
		self.set_audio_offset()
		# end set_startframe_local


	def set_audio_offset(self):
		util.fuckYeah(self.shots)



	"""bunch of stuff to make CutList behave more or less like a list"""
	def __iter__(self):
		for s in self.shots:
			yield s
	def __nonezero__(self): return len(self.shots) > 0
	def __contains__(self, item): return item in self.shots
	def __len__(self): return len(self.shots)
	def __getitem__(self, i): return self.shots[i]

	def __setattr__(self, i, item): # UserList hack
		if isinstance(i, int):
			self.shots[i] = item
		else:
			self.__dict__[i] = item
	__setitem__ = __setattr__

	def __delitem__(self, i): del self.shots[i]
	def __getslice__(self, i, j):
		i = max(i, 0); j = max(j, 0)
		return self.__class__(self.shots[i:j])
	def append(self, item): self.shots.append(item)
	def insert(self, i, item): self.shots.insert(i, item)
	def pop(self, i=-1): return self.shots.pop(i)
	def remove(self, item): self.shots.remove(item)

def _set_duration_summary(s):
	PLUS_ONE = 1
	s['duration'] = _get_duration(s)
	if s['duration']:
		s['duration_summary'] = 'c/e/s: %s/%s/%s' % ((s['cut_out'] - s['cut_in'] + PLUS_ONE),
	                                          (s['edit_out'] - s['edit_in'] + PLUS_ONE),
	                                          (s['source_out'] - s['source_in'] + PLUS_ONE))
	else:
		s['duration_summary'] = None



from pprint import pformat
import qshot.lib.helpers as h
def _translate(data, fps):
	'''Translates Maya clip attributes to equivalent qBrain/Shotgun properties'''
	translated = []
	for d in data:
		entry = {}
		if 'siblings' in d:
			del(d['siblings'])
		for k, v in d.items():
			if k in CONFIG.translate_keys:
				entry[CONFIG.translate_keys[k][1]] = v
			else:
				entry[k] = v
		translated.append(entry)

		for k in ('cut_in', 'cut_out', 'edit_in', 'edit_out', 'clip', 'name'):
			entry[k+'_orig'] = entry[k]

		dur = _get_duration(entry)
		entry['duration'] = dur
		entry['duration_orig'] = dur

		seconds = h.sec2str(float(dur)/fps, shortname=True)
		if 'min' not in seconds:# hack
			seconds = seconds.split(' ')[0]
			if seconds.endswith('0'):
				seconds = seconds[:-1] # double hack: use decimal
		entry['seconds'] = seconds + ' s'

		_set_duration_summary(entry)

		for k in ('global_in', 'global_out', 'head_in', 'tail_out',
		          'gap_before', 'gap_after', 'audio_offset',
		          'messages', 'sg'):
			entry[k]  = entry.get(k)

		entry['audio_in'] = 0
		entry['audio_out'] = 0
		entry['create'] = True
		entry['thumbnail'] = entry['clip']
		entry['sg'] = None
		entry['audio'] = None

	return translated

def _get_duration(shot):
	return shot['cut_out'] and (shot['cut_out'] - shot['cut_in'] + 1) or None


def find(shots, edit_in=None, edit_out=None, outside=False): # Shot.find(1,2).cuts.find(22)
	'''Find shots by position in edit.

	 * If only ``edit_in`` is given, returns all shots from that point and after.
	 * Same with ``edit_out``
	 * If ``outside`` is True, also returns shots where either start or end
	   of shot is within given range.
	 '''
	# TODO: Partial match. Shot is both inside and outside range
	matches = []
	for shot in shots:
		start, end = shot['edit_in'], shot['edit_out']
		if edit_in is not None and edit_out is not None:
			start_end_inside = (start >= edit_in and end <= edit_out)
			if outside:
				# include shots that start or end outside the given range
				# start outside, end inside
				start_outside__end_inside =\
			        (start <= edit_in and end >= edit_in)
				start_inside__end_outside =\
			        (start <= edit_out and end >= edit_out)

				if start_end_inside or start_inside__end_outside or start_outside__end_inside:
					matches.append(shot)

			elif start >= edit_in and end <= edit_out:
				matches.append(shot)
		elif edit_in is not None:
			if start >= edit_in:
				matches.append(shot)
		elif edit_out is not None:
			if end <= edit_out:
				matches.append(shot)

	# just some debug
	shotdictAll = dict([(s['edit_in'],s) for s in shots])
	shotdict = dict([(s['edit_in'],s) for s in matches])
	return matches


def test_find(cuts):
	find1 = cuts.find(19791)
	assert len(find1)>4
	assert [f['edit_in'] for f in find1[:4]] == [19791, 19906, 19952, 20046]
	find1[0]['edit_in'] == 19791
	assert find1[1]['edit_in'] == 19906
	assert find1[2]['edit_in'] == 19952

	find2 = cuts.find(19791, 19959)
	assert [f['edit_in'] for f in find2] == [19791]

	find3 = cuts.find(19791, 20045)
	assert [f['edit_in'] for f in find3] == [19791, 19906, 19952]

	find_on = cuts.find_on(19909)
	assert [f['edit_in'] for f in find_on] == [19791, 19906]
	return locals()


def _test_data(fps):
	shots = [
	    {'cut_in': 0, 'cut_out': 100},
	    {'cut_in': 101, 'cut_out': 199},
	    {'cut_in': 200, 'cut_out': 300},
	    {'cut_in': 301, 'cut_out': 399},
	    {'cut_in': 400, 'cut_out': 406},
	    {'cut_in': 407, 'cut_out': 506}, # tips over when 100+1
	    {'cut_in': 508, 'cut_out': 601},
	]
	push = 0
	import pprint
	edit_offset = 3178
	puke = 0
	for i, s in enumerate(shots):
		puke = s['cut_in']
		s.update({
		    'create': True,
		    'cut_order': i,
            'edit_in':    s['cut_in'],
            'edit_out':   s['cut_out'],
            'global_in':  edit_offset + s['cut_in'],
            'global_out': edit_offset + s['cut_out'],
            'source_in':  s['cut_in'] - puke,
            'source_out': s['cut_out'] - puke,
            'duration': _get_duration(s),
            'name': 'q001.0_s%03d.0' % i,
            'clip': 'q001.0_s%03d.0.mov' % i,
            'id': 'clip-1%02d' % i})
		push += s['cut_out'] - s['cut_in'] + 1
		#for k in 'cut_in cut_out edit_in edit_out clip

		# TODO: move dict formatting to model/data
		s['extra'] = s.copy()
		s.update(dict([(k, None) for k in CONFIG.columns if k not in s]))
##		for k in s:
##			if 'orig' in k:
##				s[k] = s[k.replace('_orig', '')]
		#for k in CONFIG.columns:
		#	if k not i
	return _translate(shots, fps)



def _get_test_cutlist(fps):
	data = _test_data(fps)
	return CutList(data=data,
	               projectname = 'knutsen',
	               fps = 24
	            )

if __name__=='__main__':
	cunts = _get_test_cutlist(25)
	rename = cunts.rename_shots() # only pelle, not solan!
	cunts.set_startframe_local()#True, 1001)

	for s in cunts:
		if not s['name'].startswith('test'):
			s['name'] = 'test_' + s['name']

	# do random offsets on a third of the shots, just so some of them get updated in Shotgun
	import random
	for i in random.sample(range(len(cunts)), len(cunts)/3):
		offset = random.randint(1, 100)
		cunts[i]['cut_in'] = cunts[i]['cut_in'] + offset
		cunts[i]['cut_out'] = cunts[i]['cut_in'] + offset

	1