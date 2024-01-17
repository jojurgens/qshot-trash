from __future__ import print_function
import os
from qshot.lib.edl.EDL import EditList, Cut
from qshot.lib.edl.timecode import FPS
from qshot.lib.dicts import sdict
from qshot.qsix import basestring



'''
Misc utility functions for parsing EDL's.

.. |EditList| replace:: ``:class:`EditList`
'''

def _getEdlObject(edl, fps=None):
	# wtf
# (<class '__main__.EditList'>, <class 'abc.ABCMeta'>)
	# #type(edl), type(EditList):
	if edl.__class__.__name__ == 'EditList':
		return edl
	elif isinstance(edl, (tuple, list)):
		if isinstance(edl[0], Cut):
			return EditList(edits=edl, fps=fps)
		else:
			return EditList(lines=edl, fps=fps)
	elif os.path.exists(edl):
		return EditList(file=edl, fps=fps)
	else:
		return EditList(text=edl)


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

				if start_end_inside \
				   or start_inside__end_outside \
				   or start_outside__end_inside:
					matches.append(shot)

			elif start >= edit_in \
			     and end <= edit_out:
				matches.append(shot)
		elif edit_in is not None:
			if start >= edit_in:
				matches.append(shot)
		elif edit_out is not None:
			if end <= edit_out:
				matches.append(shot)

	return matches
	# just some debug
	#shotdictAll = dict([(s['edit_in'],s) for s in shots])
	#shotdict = dict([(s['edit_in'],s) for s in matches])
##	cleanup = []
##	for x in matches:
##		if x not in cleanup:
##			cleanup.append(matches)
##	return sorted(cleanup, key=lambda s: s['edit_in'])

def __test_find(cuts):
	find1 = cuts.find(19791)
	assert len(find1)>4
	assert [f['edit_in'] for f in find1[:4]] == [19791, 19906, 19952, 20046]
	find1[0]['edit_in'] == 19791
	assert find1[1]['edit_in'] == 19906
	assert find1[2]['edit_in'] == 19952

	findcuts2 = cuts.find(19791, 19959)
	assert [f['edit_in'] for f in findcuts2] == [19791]

	findcuts3 = cuts.find(19791, 20045)
	assert [f['edit_in'] for f in findcuts3] == [19791, 19906, 19952]

	find_on = cuts.find_on(19909)
	assert [f['edit_in'] for f in find_on] == [19791, 19906]
	return locals()


def diff(first, second):
	'''
	Compares two edl's and returns dict of...

	* **match** -  Edits found in both first and second edl.
	  (tuple of first edit, second edit)
	* **diff_first** - Edits found in first edl only.
	* **diff_second** - Edits found in second edl only.

	Input can be |EditList|, path to edl file, or edl text.

	DEPRECATED: Fails all over the place and we gonna switch to OTIO anyway
	'''
	editList_first = _getEdlObject(first)
	editList_second = _getEdlObject(second)

	# dict of edits keyed by in/out
	cuts_first = {}
	for ed in editList_first:
		cuts_first[ed.edit_in, ed.edit_out] = ed
	cuts_second = {}
	for ed in editList_second:
		cuts_second[ed.edit_in, ed.edit_out] = ed

	match = []
	diff_second = []
	diff_first = []
	for in_out, ed in cuts_first.items():
		if in_out in cuts_second:
			match.append((ed, cuts_second[in_out]))
		else:
			diff_first.append(ed)

	for in_out, ed in cuts_second.items():
		if in_out not in cuts_first:
			diff_second.append(ed)

	return sdict(
	    match = match,
	    diff_first = diff_first,
	    diff_second = diff_second
	)

def diff_report(diff, name_first, name_second):
	if diff['diff_first']:
		print(len(diff['diff_second']),'edits found in %s and not in %s:' % (name_first, name_second))
		#prinxt '\n'.join([str(ed) for ed in diff['diff_first']])+'\n'
	else:
		print('No mismatches found in '+name_first)

	if diff['diff_second']:
		print(len(diff['diff_second']),'edits found in %s and not in %s:' % (name_second, name_first))
		#prinxt '\n'.join([str(ed) for ed in diff['diff_second']])+'\n'
	else:
		print('No mismatches found in %s.\n' % name_second)

	if not diff['diff_first'] and not diff['diff_second']:
		print('No differences found')



def merge(first, second):
	'''Merge two EDLs to a new |EditList|.

	Edits in ``first`` overrides edits in ``second`` when ``edit_in``/``edit_out``
	match exactly. If there's a mismatch, even by just a single frame, both cuts
	are included in the new EditList.
	'''
	"""
	if not isinstance(first, (list,tuple)) and not isinstance(second, (list,tuple)):
		first = _getEdlObject(first)
		second = _getEdlObject(second)
	else:
		# apply name to each. TODO: deprecate?
		first, first_name = (_getEdlObject(first[0]), first[1])
		second, second_name = (_getEdlObject(second[0]), second[1])
		for ed in first: # object indexing LIST instance
			ed.name = first_name
		for ed in second:
			ed.name = second_name
		del(first_name, second_name)
	"""
	first = _getEdlObject(first)
	second = _getEdlObject(second)

	dff = diff(first, second)

	merged = sdict() # must keep keys sorted
	for ed in dff.match:
		# first match has priority
		in_out = '%s-%s' % (ed[0].edit_in, ed[0].edit_out)
		ed[0].merge_overrides = ed[1]
		merged[in_out] = ed[0]
	for ed in dff.diff_first:
		in_out = '%s-%s' % (ed.edit_in, ed.edit_out)
		merged[in_out] = ed
	for ed in dff.diff_second:
		in_out = '%s-%s' % (ed.edit_in, ed.edit_out)
		merged[in_out] = ed

	merged_cuts = list(merged.values())
	return EditList(merged_cuts)

def prettykey(edits):
	dct = {}
	for e in edits:
		dct[(e.edit_in, e.edit_out),(e.source_in, e.source_out),
		    (e.edit_in.frame, e.edit_out.frame),(e.source_in.frame, e.source_out.frame)] = e
	return dct

##
##def get_duration(cut_in, cut_out):
##	if cut_in in ('',None) or cut_out in ('',None):
##		return None
##	return (cut_out - cut_in + 1)
##
##
##def get_seconds(duration):
##	if duration in (None, ''):
##		return ''
##
##	seconds = h.sec2str(float(duration) / 24, shortname=True) # 24 fps!
##
##	if 'min' not in seconds:# hack
##		seconds = seconds.split(' ')[0]
##		if '.' in seconds:
##			seconds = '%s.%s' % (seconds.split('.')[0], seconds.split('.')[1][0])
##		else:
##			seconds += '.0'
##		#if seconds.endswith('0'):
##		#	seconds = seconds[:-1] # double hack: use decimal
##	return seconds + ' s'


class __MovedFromMainClass:
	def find_overlap(self, cut):
		'''Given a single cut, looks through list for other edits whose in or
		out frames overlap with given.

		As an example, here's what we get when shot 2 intrudes on shot 3 by three frames: ::

		  [{'amount': 2,
			'direction': 'next',
			'edit':          002  A110C060 V  C  16:26:42:22 16:26:46:26 00:00:24:06 00:00:28:10,
			'overlaps_with': 003  BL       V  C  00:00:00:00 00:00:03:06 00:00:28:08 00:00:31:21}]
		'''

		E = cut.number # debug
		edit_in = int(cut.edit_in)
		edit_out = int(cut.edit_out)

		overlap = []
		for other in self.data:
			if other is cut:
				continue

			other_in = int(other.edit_in)
			other_out = int(other.edit_out)
			this = (cut.edit_in,  cut.get('type'),  cut.number,  cut.edit_in,  cut.edit_out)
			that = (other.edit_in, other.get('type'), other.number, other.edit_in, other.edit_out)

			if (edit_out > other_in) and (edit_in < other_in):
				overlap.append({
				    'cut': cut,
				    'overlaps_with': other,
				    'direction': 'next',
				    'this': this, 'that': that,
				    'amount': edit_out-other_in
				})
				pass

			if (other_out > edit_in) and (other_out < edit_out):
				overlap.append({
				    'cut': cut,
				    'overlaps_with': other,
				    'direction': 'previous',
				    'this': this, 'that': that,
				    'amount': other_out-edit_in
				})
				pass
		return overlap

	def rekey(self, keys):
		'''Returns a dict with edits keyed by given key or list of keys.'''
		rekeyed = sdict()
		if isinstance(keys, basestring):
			keys = keys,
		for ed in self.data:
			key = tuple([ed[k] for k in keys])
			rekeyed[key] = ed
		return rekeyed

	def _handle_fcp_double_clips(self, EDIT, i, line):
		"""
		Handle cases where two cuts are merged into one clip.

		BL indicates a gap in the timeline. Premiere writes these as separate clips, ie...::

		  002  A110C060 V     C        16:26:42:22 16:26:46:26 00:00:24:06 00:00:28:10
		  * FROM CLIP NAME: liveaction_002

		  003  BL       V     C        00:00:00:00 00:00:03:06 00:00:28:10 00:00:31:16

		  004  A110C064 V     C        16:57:57:22 16:58:09:06 00:00:31:16 00:00:42:28
		  * FROM CLIP NAME: liveaction_004

		Whereas FinalCut writes them to the same clip... ::

		  049        BL V     K B      00:00:00:00 00:00:02:20 01:03:16:05 01:03:19:01
		  049  A109C005 V     K    000 14:44:55:13 14:44:55:13 01:03:16:05 01:03:16:05
		  * KEY CLIP NAME:  A109_C005_1007T8.MOV
		"""
		nxt = self.edl_lines[i+1]
		if not nxt and not self.is_black(line):
			raise('This wasnt supposed to happen')

		if nxt and self.is_clip_start(nxt) and not self.is_black(nxt):
			EDIT.lines.append(nxt)
			if SKIP_BLACK and self.is_black(nxt):
				return True
			self.wtf.append(EDIT)
			self.edl_lines[i+1] = 'IGNORE'
			del(nxt)
			return True
		return False


##	def getImSeqs(self):
##		#from edl.pretty import Pretty # refactor this, you monkey
##		#self.pretty = Pretty(self)
##		imseqs = []
##		for ed in self.data:
##			ed.IMSEQ = self.pretty.getImSeq(ed)
##			imseqs.append(ed.IMSEQ)
##		return imseqs
##
##	def getImSeqs2(self, func=None): # refactored COCK
##		imseqs = []
##		for ed in self.data:
##			IMSEQ = self.pretty.get_imseq_one(ed, func=func)
##			#imseqs.append(ed.IMSEQ)
##			imseqs.append((ed, IMSEQ))
##		return imseqs

##	def html(self, pth='', thumbnails=True, **kwargs):
##		return self.pretty.html(pth, thumbnails=thumbnails, **kwargs)
##
##	def csv(self, thumbnails=True):
##		'''Make a pretty page.'''
##		from edl.pretty import Pretty
##		return Pretty(self).csv()
##
##	def shotgun_csv(self, **kwargs):
##		return self.pretty.shotgun_csv(**kwargs)

#@tracegraph
def _tracegraph():
	return getEdlObject(text_liveaction)

if __name__=='__main__':
	_tst_merge()