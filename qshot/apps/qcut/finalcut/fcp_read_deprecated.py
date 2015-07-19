class FuckOff:
	def _applyStartFrameOverride(self):
		"""
		If a start frame override has been set, then adjust the sequence start frames
		for all audio and video clips so that the earliest shot/audio that we created
		is at the specified frame.

		For example, if the original edit starts at 1 and self.startframe_global is 1001,
		all shots will be offset 1000 frames.

		Affects edit in/out (position in the Camera Sequencer timeline).
		Cut in/out is modfied by self.applyAnimOffset
		"""
		return
		# Apply default data to orig field
		# Do this whether or not we apply any overrides, so the attrs are consistent
		for s in self.SHOTS.values():
				s.update(sequenceStartTime_orig=s.sequenceStartTime,
				         sequenceEndTime_orig=s.sequenceEndTime)

		# Todo: First shot frame counts as start; not sound
		if self.startframe_global is None or self.minFrameInFile is None:
			return

		offset = (self.minFrameInFile - self.startframe_global)

		for clip in self.clip_dict.itervalues():
			if clip is None:
				# TODO: raise warning here. We failed to create a matching
				# shot/audio node for some reason
				print 'Failed to create a matching shot/audio node'
				pass
			else:
				if isinstance(clip, Shot):
					shot = self.SHOTS[clip]
					start = shot.query(sequenceStartTime=True) - offset
					end = shot.query(sequenceEndTime=True) - offset
					shot.edit(sequenceStartTime=start, sequenceEndTime=end)
				elif isinstance(clip, Audio):
					# jj todo: How to tell what this is outside Maya?
					# its's applied when clip is created, so we're probably safe
					# eg 5797.0=self.minFrameInFile
					start = self.AUDIOS[clip].query(offset=True) - offset
					self.AUDIOS[clip].edit(offset=start)
				else:
					print 'Wrong nodeType:',type(clip), clip # does this ever happen?
	def readClip():
		clip_name = clip_info.get("name", "")
		# Note: The XML file could be utf-8, but Maya's nodes and attrs cannot be unicode.
		# So only use the name if it's valid
		try:
			clip_name = clip_name.encode("ascii")
		except:
			self.translator.logger.warning("Clip name contains multi-byte characters, using default name")
			clip_name = ""

		# Get shot name. First see if it's passed from outside
		if 'name' in overrides:
			clipObjectName = iex._getValidClipObjectName(overrides['name'], isVideo )
		else:
			# By default, name is the same as the clip in the edit. If more than one
			# shot uses the same clip, we'll increment the name to avoid duplicates.
			clipObjectName = iex._getValidClipObjectName( clip_name, isVideo )

		# ho ho ho lets be dirty
		# If user specified shot names, use that instead of the clip;
		clipObjectName = overrides.get('name', clip_info['name'])


	def pathFucker(self, pth):
		pth = pth.replace('/Volumes/feature/', 'N:/')
		pth = pth.replace('BigBuckBunny_640x360.m4v', 'BigBuckBunny_640x360_dv75_16-9.avi')
		return pth

	def applyAnimOffset(self):
		if self.startframe_local is not None:
			offsets = self.getAnimOffsets()
			for k, offset in offsets.items():
				self.SHOTS[k].update(startTime_orig = self.SHOTS[k].startTime,
				                     endTime_orig = self.SHOTS[k].endTime)
				self.SHOTS[k].edit(startTime=offset[0], endTime=offset[1])
		else:
			# just add attrs with same values, since we're not actually changing anything THIS IS STUPID
			for s in self.SHOTS.values():
				s.update(startTime_orig=s.startTime,
				         endTime_orig=s.endTime)
##		offsets = self.getAnimOffsets()
##		for k, offset in offsets.items():
##			self.SHOTS[k].update(startTime_orig=self.SHOTS[k].startTime, endTime_orig=self.SHOTS[k].endTime)
##			self.SHOTS[k].edit(startTime=offset[0], endTime=offset[1])

	def getAnimOffsets(self):
		# DONT FORGET MINUS ONE ??? In Maya, its alreeady set
		self._minimum_shot_offset_debug = []
		values = {}
		first_shot = self.SHOTS.values()[0]
		offset = first_shot.startTime - (self.startframe_local and self.startframe_local or 0)
		next_shot_start = first_shot.startTime - offset
		for k, s in self.SHOTS.items():
			start_offset = next_shot_start#int(s.startTime - offset)
			end_offset   = next_shot_start + int(s.endTime - s.startTime)
			self._minimum_shot_offset_debug.append([start_offset, end_offset, (s.startTime, s.endTime),
				           [(s.endTime - s.startTime),
				           (end_offset - start_offset)]])
			values[k] = (start_offset, end_offset)

			# round up to nearest hundred
			next_shot_start =  int(floor((end_offset+99)/100)*100)

			# if less than 50 frames between current shot's end and new offset, add another 100
			if next_shot_start - end_offset < 50:
				next_shot_start += 100
				self._minimum_shot_offset_debug[-1].append(next_shot_start - end_offset)
		return values
