class ShotListMixin(object):
	@property
	def shots(self):
		return self.data

	def get_latest_versions(self, step):
		'''Gets latest image sequence for all shots (playblast or render, depending on ``step``)'''
		# called by ShotListGui.cmd_set_step and by init if not threaded by gui or something
		# todo call from here, but what about threading?
		for s in self.data:
			s.get_latest_version(step, setvalue=True)

	def get_image_sequences(self, step=None):
		step = step or self.step
		return self.get_latest_versions(step)

	def get_thumbnails(self, step=None):
		step = step or self.step
		for s in self.data:
			s.get_thumbnail(step, setvalue=True)

	def thumbnails_refresh(self, execute=True, sizes=None):
		# todo: push down to shot, refactor,
		self.log(loc=locals())
		#seqname = self.get_seqname()
		file_paths = self.projectpaths
		thumbs = []

		for shot in self.shots:
			source, source_info = shot.get_latest_version(self.step, middle_frame=True)
			dest = shot.get_thumbnail(self.step, setvalue=True)
			thumbs.append((source, dest))

		if execute:
			import thumbnails
			reload(thumbnails)
			for source, dest in thumbs:
				thumbnails.convert(source, dest, sizes)

		return thumbs


	'''Used by both qshot.ShotList and sg_model.ShotList'''
	def find_on_frame(self, framenumber):
		'''Find all shots on given frame.'''
		self.log()
		return find_in_range(edit_in=framenumber, edit_out=framenumber+1, outside=True)


	def find_in_range(self, edit_in=None, edit_out=None, outside=False): # Shot.find(1,2).cuts.find(22)
		'''Find shots by position in edit.

		 * If only ``edit_in`` is given, returns all shots from that point and after.
		 * Same with ``edit_out``
		 * If ``outside`` is True, also returns shots where either start or end
		   of shot is within given range.
		 '''
		return find_in_range(edit_in=edit_in, edit_out=edit_out, outside=outside)

	#---------------------------------------------------------------------------

	def rv(self, shots=None):
		import qshot.cutlist_rv2
		reload(qshot.cutlist_rv2)
		shots = shots or self.data
		args = dict(
		    projectname = self.projectname,
		    seqname = self.seqname, # move to shot
		    #paths = self.CUTLIST.projectpaths,
		    shots = shots,
		    #_play_gaps_ = False,
		    outfps = 24, # project setting
		    step = self.step,
		    playback_source = self.playback_source,
		    #FUCK_YEAH = self.FUCK_YEAH
		)
		return qshot.cutlist_rv2.RvControl(**args)

	def play(self, shots=None):
		'''Plays sequence in Rv. Uses ShotList's shot data and gets image sequence
		and audio paths from ``ProjectPaths``.

		If ``shots`` is passed (subset of shots in ShotList), plays only those
		shits. Otherwise, plays entire sequence.'''
		shots = shots or self.shots
		rv = self.rv(shots)
		rv.play()
		return rv


class ShotMixin(object):
	def get_latest_version(self, step, setvalue=False, middle_frame=False):
		#print 'get_latest_version', shot['name'],
		prp = self.projectpaths_imq
		args = dict(
		    seqname = self.seqname,
		    shotname = self.name,
		    step = step,
		    cut_in = self.cut_in,
		    cut_out = self.cut_out,
		    edit_in = self.edit_in,
		    edit_out = self.edit_out,
		    middle_frame = middle_frame,
		    local = self.playback_source=='local',
		    get_info=True)
		imseq, imseq_info = prp.get_image_sequence(**args)

		if setvalue:
			self.data['image_sequence'] = imseq
			self.data['image_sequence_info'] = imseq_info

		return imseq, imseq_info


##	def get_all_versions(self, step, middle_frame=False):
##		#print 'get_latest_version', shot['name'],
##		prp = self.projectpaths_imq
##		args = dict(seqname = self.seqname, shotname = self.name, step = step,
##		    cut_in = self.cut_in, cut_out = self.cut_out, edit_in = self.edit_in, edit_out = self.edit_out,
##		    middle_frame = middle_frame, get_info=True)
##		imseqs = prp.get_all_image_sequences(**args)
##
##		return imseq, imseq_info

	def get_thumbnail(self, step, size=64, check_exists=False, DO_BANANA=False, setvalue=False):
		args = dict(
		    seqname = self.seqname,
		    shotname = self.name,
		    step = step,
		    DO_BANANA = DO_BANANA,
		    cut_in = self.cut_in,
		    cut_out = self.cut_out,
		    edit_in = self.edit_in,
		    edit_out = self.edit_out,
		    size=size,
		    check_exists=check_exists)
		thumb = self.projectpaths_imq.get_thumbnail(**args)
		if setvalue:
			self.data['thumbnail'] = thumb
		return thumb

def find_in_range(shots, edit_in=None, edit_out=None, outside=False): # Shot.find(1,2).cuts.find(22)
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