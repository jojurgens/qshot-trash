# ***** BEGIN GPL LICENSE BLOCK *****
#
# Copyright (C) 2009: Campbell Barton, ideasman42@gmail.com
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.	See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software Foundation,
# --------------------------------------------------------------------------

'''
.. |EditList| replace:: :class:`edl.parse.EditList`
.. |Cut| replace:: :class:`edl.parse.Cut`
.. |TimeCode| replace:: :class:`edl.timecode.TimeCode`
.. |ShotList| replace:: :class:`qbrain.core.entities.shotlist.ShotList`

Reads an edl and converts to list of separate edits, with in/out data etc.

.. note ::
   Based on ``import_edl`` by Campbell Barton

   License: GPL - Copyright (C) 2009: Campbell Barton, ideasman42@gmail.com

   Original source: http://blenderartists.org/forum/showthread.php?t=147999

   Changes:

	* All Blender functionality has been removed.
	* Moved TimeCode class to separate module and extended it in various ways.
	* Refactored a lot of the parsing. M2 support is unverified.

**Example** ::

   >>> edlFile = r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\qshot\qshot_self.CONTROLLER\qshot\edl\_testfiles\knerten_new.edl'
   >>> edl = EditList(edlFile)
   >>> for edit in edl[:3]:
   ...    print edit.lines[0]
   001  A004C003 V     C        16:58:14:15 16:58:20:15 10:00:23:23 10:00:29:23
   002  A004C003 V     C        16:58:22:10 16:58:26:08 10:00:31:18 10:00:35:16
   003  A110C060 V     C        16:28:31:19 16:28:37:05 10:00:49:16 10:00:55:02

   >>> edl[0].edit_in, edl[0].edit_out
   (u'10:00:23:23', u'10:00:29:23')

See xxx for an extended explanation with several examples.
'''

'''DEBUG

no lines s0321_act1_vfx_73
no lines s0330_act1_liveaction_328
no lines s0562_act2_vfx_18
no lines s0563_act2_liveaction_233
no lines s0884_act3_vfx_31
no lines s0886_act3_liveaction_321
no lines s1063_act4_vfx_19
no lines s1064_act4_liveaction_177
'''


import os
import datetime
from UserList import UserList

from frames_per_second import FPS
from timecode import TimeCode, _MINUS_ONE, _PLUS_ONE

SKIP_BLACK = True

class _globalSettings(object):
	'''Stop littering the namespace'''
	def __init__(self):
		enum  = 0
		self.TRANSITION_UNKNOWN = enum
		self.TRANSITION_CUT = enum;		enum +=1
		self.TRANSITION_DISSOLVE = enum;	enum +=1
		self.TRANSITION_EFFECT = enum;		enum +=1
		self.TRANSITION_FADEIN = enum;		enum +=1
		self.TRANSITION_FADEOUT = enum;	enum +=1
		self.TRANSITION_WIPE = enum;		enum +=1
		self.TRANSITION_KEY = enum;		enum +=1

		self.TRANSITION_DICT ={ \
			'c': self.TRANSITION_CUT,
			'd': self.TRANSITION_DISSOLVE,
			'e': self.TRANSITION_EFFECT,
			'fi':self.TRANSITION_FADEIN,
			'fo':self.TRANSITION_FADEOUT,
			'w': self.TRANSITION_WIPE,
			'k': self.TRANSITION_KEY,
		}

		enum = 0
		self.EDIT_UNKNOWN = 			1 << enum; enum +=1
		self.EDIT_VIDEO = 				1 << enum; enum +=1
		self.EDIT_AUDIO = 				1 << enum; enum +=1
		self.EDIT_AUDIO_STEREO =		1 << enum; enum +=1
		self.EDIT_VIDEO_AUDIO =			1 << enum; enum +=1

		# EDIT_DICT {'a': 4, 'aa': 8, 'b': 16, 'v': 2, 'va': 16}
		self.EDIT_DICT =		{ \
			'v': self.EDIT_VIDEO,
			'a': self.EDIT_AUDIO,
			'aa':self.EDIT_AUDIO_STEREO,
			'va':self.EDIT_VIDEO_AUDIO,
			'b': self.EDIT_VIDEO_AUDIO,
		}


		enum = 0
		self.WIPE_UNKNOWN = enum
		self.WIPE_0 = enum;					enum +=1
		self.WIPE_1 = enum;					enum +=1

		enum = 0
		self. KEY_UNKNOWN = enum
		self. KEY_BG = enum;				enum +=1 # K B
		self. KEY_IN = enum;				enum +=1 # This is assumed if no second type is set
		self. KEY_OUT = enum;				enum +=1 # K O

GLOBALS = _globalSettings()
'''
Most systems:
Non-dropframe: 1:00:00:00 - colon in last position
Dropframe: 1:00:00;00 - semicolon in last position
PAL/SECAM: 1:00:00:00 - colon in last position

SONY:
Non-dropframe: 1:00:00.00 - period in last position
Dropframe: 1:00:00,00 - comma in last position
PAL/SECAM: 1:00:00.00 - period in last position
'''

'''
t = abs(timecode('-124:-12:-43:-22', 25))
t / = 2
print t
'''


class EditList(UserList):
	'''
	:param str file:
	   Path to edl file.
	:param int fps:
	   Frames per second. Default is 24. STOOPID, it's in the edl, dude
	:param list edits:
	   |Cut| objects.
	:param list lines:
	   Lines of text from edl file.
	:param text str:
	   Text from edl file.
	:param lazy bool:
	   Don't evaluate passed edl. Use when instancing an empty |EditList|.
	:param object parser:
	   The class to use for extracting the edit data. By default, this is
	   the |Parser| class, but the user may pass any class that returns a
	   list of |Cut| objects. When converting a qBrain |Shotlist| to an edl,
	   we pass the |ShotListEdl| class.

	Inherits from ``list``, so all list methods (``append``, ``insert``) and operators works.

	**REALLY FUCKING IMPORTANT:**

	start_frame = TimeCode(start).frame
	end_frame = TimeCode(end).frame - 1
	length = TimeCode(end) - TimeCode(start)

	'''
	def __init__(self, edl_file='', fps=24, edits=None, text='',
	             lazy=False, parser=None, pretty=None):
		# Hack: UserList may call this class with self.data as first argument,
		# but we want file to be the first arguiment
		if isinstance(edl_file, list):
			self.data = edl_file
			self.edl_file, self.edl_lines, self.text = None, None, None
			return


		if edl_file and not os.path.exists(edl_file):
			raise OSError("File does not exist: "+edl_file)

		self.edl_file = edl_file
		self.text = text

		self.fps = fps
		self.title = os.path.basename(edl_file)

		if isinstance(edits, (list, tuple, EditList))\
		   or edits.__class__.__name__ == 'EditList' \
		   and isinstance(edits[0], Cut):
			self.data = edits
		elif edl_file:
			self.read(edl_file)
		elif text:
			self.parser = Parser(text=text)
			self.data = self.parser.main()
		else:
			self.data = []
##		else:
##			raise ValueError('Not enough data provided - need edl text or path to edl file')

##			if pretty:
##				self.pretty = pretty(edl=self)
##			else:
##				#from pretty import Pretty, PrettyPage # circular
##				pass
##				#from edl.knarken_plates import KnarkenPretty
##				#self.pretty = KnarkenPretty(edl=self)



##			#self.pretty = Pretty(self)
##
##			# usually we fill the list with edits by parsing passed file or text, but we
##			# may also use a bunch of edits that the user has passed. this may also be
##			# done by other methods, like self.extract, util.merge,
##			# todo: figure out Linux incompatibility
##			if isinstance(edits, (list, tuple, EditList))\
##			   or edits.__class__.__name__ == 'EditList' \
##			   and isinstance(edits[0], Cut):
##				self.data = edits
##			elif not lazy:
##				if not any([file, edits, text, lines]):
##					raise Exception, 'Not enough data provided'
##				# parse the edl text
##				self.data = self.parser.main()
##		else:
##			self.data = edits

	def read(self, edl_file, fps=None):
		#def get_fps(self, edl_file):
		FILE = open(edl_file, 'r')
		i = 0
		while i < 10:
			i += 1
			line = FILE.readline()
			if 'TITLE:' in line:
				self.title = line.split(':')[1].strip().lower()

			# not sure about this. Look into later how to figure out fps
			# premiere edls don't have fps
			if not fps:
				if line.startswith('*FCM:') and line.endswith('24p'):
					self.fps = 24
				elif line.startswith('*FCM:') and line.endswith('25p'):
					self.fps = 25
			elif '* FROM CLIP NAME' in line:
				break

		self.parser = Parser(edl_file=self.edl_file, fps=self.fps)
		self.data = self.parser.main()


##	def __iter__(self):
##		return iter(self.data)


	def append(self, item):
		item = self._insert_or_add(item, 'append')
		self.data.append(item)

	def insert(self, i, item):
		item = self._insert_or_add(item, 'insert')
		self.data.insert(i, item)

	def _insert_or_add(self, item, what):
		if isinstance(item, Cut):
			return item
		elif isinstance(item, dict):
			ed = Cut()
			ed.__dict__ = item
			return ed
		else:
			raise TypeError, "Can't %s item of type %s. Use Cut or dict" % (what, type(item))


	def delete_black(self):
		'''Removes any BL (black/empty) clips from ``self.data``.

		This alters the list permanently. Returns number of clips that were removed.'''
		count = len(self.data)
		for i, e in enumerate(self.data):
			if e.reel.lower() == 'bl':
				self.data.pop(i)
		return count - len(self.data)

	'''
	def normalize(self, start=1):
		# get start of edit, figure out how much to subtract to reach new start
		currentStart = self.data[0].edit_in.frame
		offset = currentStart - start
		assert currentStart - offset == start
		pass
		'''

	def extract(self, edits, deepcopy=False):
		'''Extract given edits to a new EditList.

		``edits`` may be a list of existing edits index numbers, or a
		list of |Cut| objects.

		If ``deepcopy``, the new EditList will hold deep copies of passed
		edits, rather than just instances.
		'''
		if isinstance(edits[0], int):
			edits = [e for i, e in enumerate(self.data) if i in edits]

		if deepcopy:
			import copy
			edits = [copy.deepcopy(e) for e in edits]

		return self.__class__(
			file = self.edl_file,
			fps = self.fps,
			edits = edits
		)

	def extract_video(self, black=False):
		'''Returns a new ``EditList`` containing only video clips (not audio, etc).
		If ``black``, black clips (bl) are included.'''
		if black:
			return self.__class__([c for c in self \
			                       if c.edit_type_str in ('video','black')])
		else:
			return self.__class__([c for c in self \
			                       if c.edit_type_str == 'video'])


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


	def __questionable(self, min_length=2, max_length=3):
		'''Returns all list of clips that don't match the expected number of lines.

		For example, if we expect each clip to look like this: ::

		  132  A121C002 V     C        10:24:38:06 10:24:40:05 01:07:29:09 01:07:31:08
		  * FROM CLIP NAME:  A121_C002_1012S1.MOV
		  FINAL CUT PRO REEL: A121_C002_1012S1 REPLACED BY: A121C002

		When we get a cut like this, we need to look closer at it: ::

		  133  A122C009 V     C        15:10:25:20 15:10:31:16 01:07:31:08 01:07:37:04
		  133  A123C001 V     D    014 15:31:33:14 15:31:39:08 01:07:37:04 01:07:42:22
		  * FROM CLIP NAME:  A122_C009_1012JM.MOV
		  * TO CLIP NAME:  A123_C001_1012EB.MOV
		  FINAL CUT PRO REEL: A122_C009_1012JM REPLACED BY: A122C009
		  FINAL CUT PRO REEL: A123_C001_1012EB REPLACED BY: A123C001

		(In the above example, two cuts have been merged to form one edit.
		Todo: decide on terminology here.
		'''
		hmmm = []
		for ed in self:
			if len(ed.lines) < min_length and len(ed.lines) > max_length:
				hmmm.append((ed.lines, ed))
		return hmmm

	def get_reels(self):
		reels = {}
		for edit in self.data:
			reels.setdefault(edit.reel, []).append(edit)

		return reels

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

class Parser(object):
	'''Reads an edl and extracts data for each cut to |Cut| objects.'''
	def __init__(self, edl_file='', text='', fps=FPS):
		self.edl_file = edl_file
		self._edl_lines = None
		self.text = text and text.strip() or ''
		self.fps = FPS
		self.header = {}
		self.edits_m2 = []
		self.wtf = []

	@property
	def edl_lines(self):
		'''Property. The lines of text in the edl we're parsing.'''
		if not self._edl_lines:
			# read edl from file
			#f = open(self.edl_file, 'r')
			if self.text:
				self._edl_lines = self.text.split('\n')
			else:
				self._edl_lines = [line.strip() for line in open(self.edl_file, 'r').readlines()]
		return self._edl_lines


	def is_timecode(self, word):
		#word = '00:10:29:11'
		splat = word.split(':')
		return len(splat)==4 and all([s.isdigit() for s in [w for w in splat]])


	def is_clip_start(self, line):
		'''True if line is the beginning of a new clip.::

		   056  A110C006 V     K    000 15:43:48:18 15:43:48:18 01:03:40:10 ...
		'''
		#if line[0].isdigit() \
		#and len(line.split(':'))>10 \
		#and (self.edl_lines[i-1]=='' or i==0 or is_black(self.edl_lines[i-1]))
		splat = line.replace('\t', '  ').split(' ')
		return line[0].isdigit() and all([self.is_timecode(t) for t in splat[-4:]])

	def is_black(self, line):
		'''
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
		'''
		line = ' '.join(line.split()).strip()
		return line.strip().split(' ')[1] =='BL'

	def main(self):
		'''Does the magic stuff. Returns/sets ``self.edits``.'''
		self.edits = []
		edits_m2 = [] # edits with m2's
		EDIT = None
		has_m2 = False

		for i, line in enumerate(self.edl_lines):
			if not line: # skip empty
				continue
			line_raw = line
			line = ' '.join(line.split()).strip() # strip spaces
			#lines = [] # all lines belonging to this cut

			if line=='IGNORE': # skip whatever
				continue

			if self.is_clip_start(line): # line is the beginning of a new cut
				if self.is_black(line):
					if SKIP_BLACK:
						# For the time being, - finalCUNT only - JUST FUCKING NUKE IT!
						continue

				# redeclare EDIT with the new clip
				EDIT = self._parse_defineCut(EDIT, line)
				#EDIT.lines.append(line_raw)

				if self.is_black(line):
					EDIT.black = True
				#else:
				#	EDIT.lines.append(nxt)

				if self._handle_fcp_double_clips(EDIT, i, line):
					continue


			elif i==len(self.edl_lines):
				# last line of edl (usually, there'll be some crap at the end, but we
				# can't be sure)
				EDIT = self._parse_defineCut(EDIT, line)
				#EDIT.lines.append(line_raw)
				#continue

			if i<10 and self._readline_header(line):
				# TITLE< FCM, etc at beginning of file
				continue

			elif self._readline_m2(EDIT, line):
				#EDIT.lines.append(line_raw)
				has_m2 = True
				#continue

			elif not line.split()[0].isdigit():
				if line.startswith('* COMMENT:'):
					#prinxt line
					EDIT.comment = line.split(':')[1].strip()

				elif self._readline_name(line, EDIT):
					#EDIT.lines.append(line_raw)
					#continue
					1

				elif line.startswith('FINAL CUT PRO REEL:') and 'REPLACED BY' in line:
					# FINAL CUT PRO REEL: A065_C002_0925L REPLACED BY: A065C002
					if EDIT.clip_name:
						# whats up with this? I was raising an exception here.
						# No idea why -  appearently because finalcut_reel had
						# been set or something?
						pass
					splat = line.split(':')
					EDIT.finalcut_reel = splat[1].split(' ')[1] #  huh?
					EDIT.replaced_by   = splat[-1].split(' ')[1]
					del(splat)
			else:
				self._readline_unknown_data(EDIT, line)

			EDIT.lines.append(line_raw)

			# end of self.edits loop

		# finished looping through lines and defining cuts
		# Ensure that the last one is added to list
		if EDIT not in self.edits:
			#EDIT.lines = lines
			self._parse_defineCut(EDIT, '')

		if has_m2:
			self._parse_m2(has_m2, edits_m2)
		return self.edits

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


	def _readline_header(self, line):
		if line.startswith('TITLE:'):
			self.header['title'] = ' '.join(line.split()[1:])
		elif line.startswith('FCM'):
			self.header['fcm'] = ' '.join(line.split()[1:])
		elif line.startswith('*FCM'):
			self.header['*fcm'] = ' '.join(line.split()[1:])
		else:
			return False
		return True

	def _readline_m2(self, EDIT, line):
		if line.split()[0].lower() == 'm2':
			#  i seriously have NO idea how this m2 shit works, or if it's doing
			# anything at all. I might have changed stuf so much that Ive
			# actually destroyed the whole functionality.
			# Oh well, look into that some other time
			EDIT.lines_m2 = line
			EDIT.M2 = _M2()
			EDIT.M2.read(line, self.fps)
			#self.edits_m2.append(m2)
			return True
		return False


	def _readline_name(self, line, EDIT):
		def error():
			print 'Multiple names', EDIT
			EDIT.clip_name = 'ERROR'
			if EDIT not in self.wtf:
				self.wtf.append(EDIT)

		if line.startswith('* FROM CLIP NAME:'):
			if EDIT.clip_name:
				error()
				return True
			else:
				EDIT.clip_name = line.split(':')[1].strip()

		elif line.startswith('* TO CLIP NAME:'):
			'''
			002        BL V     C        00:00:00:00 00:00:00:00 01:00:07:21 01:00:07:21
			002  A033C002 V     D    036 15:53:17:05 15:53:30:01 01:00:07:21 01:00:20:17
			* TO CLIP NAME:  A033_C002_0915L0.MOV '''
			if EDIT.clip_name:
				error()
				return True
			else:
				EDIT.clip_name = line.split(':')[1].strip()

		elif line.startswith('* KEY CLIP NAME:'):
			''' # mystery clip
			508  A112C002 V     K B      09:16:05:09 09:16:05:11 01:37:28:21 01:37:28:23
			508  A113C003 V     K    000 10:25:20:07 10:25:20:07 01:37:28:21 01:37:28:21
			* FROM CLIP NAME:  A112_C002_10087S.MOV
			* COMMENT:
			* KEY CLIP NAME:  A113_C003_1008CM.MOV
			FINAL CUT PRO REEL: A112_C002_10087S REPLACED BY: A112C002
			FINAL CUT PRO REEL: A113_C003_1008CM REPLACED BY: A113C003
			'''
			if EDIT.clip_name:
				error()
				return True
			else:
				# todo: does this ever happen?
				EDIT.key_clip_name = line.split(':')[1].strip()
				EDIT.clip_name =     line.split(':')[1].strip()
		else:
			# no name found
			return False
		return True


	def _readline_unknown_data(self, edit, line):
		if not edit:
			return
		if ':' in line:
			splat = line.split(':')
			edit.unknown_data[splat[0].replace('* ','').strip()] = splat[1].strip()
		else:
			edit.unknown_data[len(edit.unknown_data)] = line


	def _parse_defineCut(self, EDIT, line):
		if EDIT:
			# append previous edit
			if EDIT.errors:
				self.errors.append(EDIT)
			else:
				self.edits.append(EDIT)
				# why is he adding evrye clip to m2?
				#edits_m2.append(EDIT)

		# declare new edit object for the cut we've started on
		# (unless this is the final one, ie no line has been passed
		if line:
			EDIT = Cut(line, self.fps)
		return EDIT

	def _parse_m2(self, has_m2, edits_m2):
		'''I really have very little idea how this one works'''
		# Group indexes
		i = 0
		for item in edits_m2:
			if isinstance(item, _M2):
				# jj: Set indexing of M2s? Continous renumbering if there are several in a
				# row, then rresatrt numbering. Oh well.
				item.index = i
				i +=1
			else:
				# not an m2
				i = 0

		# Set total group indexes
		for item in reversed(edits_m2):
			if isinstance(item, _M2):
				if tot_m2 == -1:#ok
					tot_m2 = item.index + 1

				item.tot = tot_m2
			else:
				# not an m2
				tot_m2 = -1


		for i, item in enumerate(edits_m2):
			if isinstance(item, _M2):
				# make a list of all items that match the m2's reel name
				edits_m2_tmp = [item_tmp for item_tmp in edits_m2\
			                    if (isinstance(item, _M2) or item_tmp.reel == item.reel)]

				# get the new index
				i_tmp = edits_m2_tmp.index(item)

				# Seek back to get the edit.
				edit = edits_m2[i_tmp-item.tot]

				# Note, docs say time should also match with edit start time
				# but from final cut pro, this seems not to be the case
				if not isinstance(edit, Cut):
					print "ERROR!", 'M2 incorrect'
				else:
					edit.m2 = item


class Cut(object):
	'''Holds all data for a single edit.'''
	def __init__(self, text = None, fps=FPS, subtract=True):
		# prinxt text
		self.subtract = subtract
		self.number = -1
		self.reel = '' # Unique name for this 'file' but not filename, when BL signifies black

		self.transition_duration = 0
		self.edit_type = GLOBALS.EDIT_UNKNOWN
		self.transition_type = GLOBALS.TRANSITION_UNKNOWN
		self.wipe_type = GLOBALS.WIPE_UNKNOWN
		self.key_type = GLOBALS.KEY_UNKNOWN
		self.key_fade = -1	  # true/false

		self.source_in = None  # Where on the original recording the event begins
		self.source_out = None # Where on the original recording the event ends
		self.edit_in = None    # Beginning of the original event in the edited program
		self.edit_out = None   # End of the original event in the edited program
		self.m2 = None		   # fps set by the m2 command
		self.M2 = None		   # Class containing all m2 info

		self.filename = None # hmmm
		self.finalcut_reel = None
		self.replaced_by = None
		self.clip_name = None

		self.comment = None
		self.errors = []
		self.lines = []

		self.unknown_data = {}
		self.custom_data = [] # use for storing any data you want (blender strip for eg)

		if text:
			self.read(text, fps)
			#self.pretty = _EditData(self)


	def __repr__(self):
		# ERROR HERE s0015_act1_vfx_1 vfx 01:01:07:20 01:01:11:11
		return self.lines[0]

	def __getitem__(self, key):
		if key in self.__dict__:
			return self.__dict__[key]

	def __setitem__(self, key, value):
		if key in self.__dict__:
			self.__dict__[key] = value

	def info(self):
		def editFlagsToText(flag):
			items = []
			for item, val in GLOBALS.EDIT_DICT.items():
				if val & flag:
					items.append(item)
			return '/'.join(items)

		txt = '\n'.join(self.lines)
		txt += '\n'
		txt += 'num: %d, ' % self.number
		txt +='reel: %s, ' % self.reel
		txt +='edit_type: '
		txt +=editFlagsToText(self.edit_type) + ', '

		txt +='trans_type: '
		for item, val in GLOBALS.TRANSITION_DICT.items():
			if val == self.transition_type:
				txt +=item + ', '
				break

		txt +='m2: '
		if self.m2:
			txt +='%g' % float(self.m2.fps)
			txt +='\n\t'
			txt +=self.m2.data
		else:
			txt +='nil'

		txt +='\n'
		txt +='edit_in:   ' + str(self.edit_in) + ', '
		txt +='edit_out:   ' + str(self.edit_out) + '\n'
		txt +='source_in: ' + str(self.source_in) + ', '
		txt +='source_out: ' + str(self.source_out)

		return txt

	def copy(self):
		new = self.__class__()
		new.__dict__ = self.__dict__.copy()
		return new

	def deepcopy(self):
		new = self.copy()
		for k, v in self.__dict__.iteritems():
			if isinstance(v, TimeCode):
				self.__dict__[k] = v.copy()
		return new

	def __deepcopy__(self):
		return self

	def read(self, line, fps):
		line = line.split()
		index = 0
		self.number = int(line[index]); index+=1
		self.reel = line[index]; index+=1 #.lower()
		#try:
		self.read_parse(line, index, fps)
		#except Exception, err:
		#	self._readParseError(err, line, self.fail)
		#	self.errors = True

	def read_parse(self, line, index, fps):

		# EDIT TYPE
		# AA/V can be an edit type
		self.edit_type = 0
		for i, edit_type in enumerate(line[index].lower().split('/')):
##			if edit_type == 'none':
##				# premiere
##				self.fail = 'edit_type %s' % i
##				self.edit_type = None
##			else:
##				# BUG a2
##				self.fail = 'edit_type %s' % i
			# i REALLY havent figured out this yet. why does the guy use ints and
			# not the string? do we actually need self.edit_type anywhere - other
			# than for info if the latter, 'video', 'audio', 'audio_stereo' etc
			# would be a lot more helpful than 'v', 'a', 'aa'
			try:
				self.edit_type |= GLOBALS.EDIT_DICT[edit_type]
			except Exception as err:
				if edit_type in (None, 'none'):
					self.edit_type = 'NONE'
				elif edit_type=='a2':
					'''a2
					Premiere does handle audiotracks different. One audiotrack (a1) in
					Premiere is a stereo track and in FCP (and AVID) it would be called a1 +
					a2. Make sure that when the EDL is created the A1 of Premiere is patched
					to A1 and A2 in the EDL. And that A2 in Premiere is patched to A3 and A4
					in the EDL. (There are options to do so in the Export Edl-dialog window
					in Premiere).
					http://forums.creativecow.net/archivethread/8/652549#652741

					Media100:
					Media 100 supports three options for specifying how audio edits are reported
					in an EDL. Regardless of the option selected, the audio is reported as if it
					were being recorded on tape in stereo (both channels enabled). Audio edits
					on tracks A1 and A2 always appear unless a respective track is disabled.
					Audio edits on tracks A3 and A4 are not reported unless tracks A1 and A2 are
					disabled. The three options are Audio Follows Video, Audio Separately, and
					Audio At End.
					'''
					#015 AX A2 C 00:00:25:18 00:00:26:18 00:00:31:15 00:00:32:15
					self.edit_type = 'a2'
				else:
					raise err
			#self.edit_type_str = edit_type
			moreAndMore = {
			        'v': 'video',
			        'a': 'audio',
			        'aa': 'audio_stereo',
			        'a2': 'audio2',
			        'va': 'video_audio',
			        'b':  'black'
			}
			self.edit_type_str = moreAndMore.get(edit_type, 'FUCK IF I KNOW')

		index+=1

		# ----------------------------------------------------------------------
		# TRANSITION

		tx_name = ''.join([c for c in line[index].lower() if not c.isdigit()])
		self.fail = 'transition_type'
		self.transition_type = GLOBALS.TRANSITION_DICT[tx_name]; # advance the index later

		if self.transition_type== GLOBALS.TRANSITION_WIPE:
			self.fail = 'GLOBALS.TRANSITION_WIPE'
			tx_num = ''.join([c for c in line[index].lower() if c.isdigit()])
			if tx_num:	tx_num = int(tx_num)
			else:		tx_num = 0

			self.wipe_type = tx_num

		elif self.transition_type== GLOBALS.TRANSITION_KEY: # UNTESTED
			self.fail = 'GLOBALS.TRANSITION_KEY'

			val = line[index+1].lower()

			if val == 'b':
				self.key_type = GLOBALS.KEY_BG
				index+=1
			elif val == 'o':
				self.key_type = GLOBALS.KEY_OUT
				index+=1
			else:
				self.key_type = GLOBALS.KEY_IN # if no args given

			# there may be an (F) after, eg 'K B (F)'
			# in the docs this should only be after K B but who knows, it may be after K O also?
			val = line[index+1].lower()
			if val == '(f)':
				index+=1
				self.key_fade = True
			else:
				self.key_fade = False

		index+=1

		#------------------------------------------------------------------------
		# TIMECODE

		if self.transition_type in (GLOBALS.TRANSITION_DISSOLVE, GLOBALS.TRANSITION_EFFECT, GLOBALS.TRANSITION_FADEIN, GLOBALS.TRANSITION_FADEOUT, GLOBALS.TRANSITION_WIPE):
			self.fail = 'transition_duration'
			self.transition_duration = TimeCode(line[index], fps); index+=1

		if index < len(line):
			self.fail = 'source_in'
			self.source_in = TimeCode(line[index], fps)
			index+=1
		if index < len(line):
			self.fail = 'source_out'
			self.source_out = TimeCode(line[index], fps)
			#self.sourceOut_tc = line[index]
			index+=1

		if index < len(line):
			self.fail = 'edit_in'
			self.edit_in = TimeCode(line[index], fps)
			#self.editIn_tc = line[index]
			index+=1

		if index < len(line):
			self.fail = 'edit_out'
			self.edit_out = TimeCode(line[index], fps)
			#self.editOut_tc = line[index]
			index+=1

		if self.edit_in and self.edit_out:
			self.fail = 'edit_length'
			self.edit_length = int(self.edit_out) - int(self.edit_in)# + PLUS_ONE()

		if self.source_in and self.source_out:
			self.fail = 'source_length'
			self.source_length = self.source_out.frame - self.source_in.frame# + PLUS_ONE()

		self.duration = self.edit_length


	def _readParseError(self, err, line):
		import pprint
		import pypipe.q.api_utils as api
		error =  api.formatExceptionInfo(err)
		#traceback = error['traceback']
		#del(error['traceback'])
		errormessage = '''
		Failed to parse: %s\nException:\n%s\n
		Current object:\n%s
		''' % (self.fail, pprint.pformat(error), str(self.__dict__))

		print '''
		--------------------------------------------------------------------------------
		EDL PARSING ERROR
		%s
		--------------------------------------------------------------------------------\n
		Failed to parse the EDL at line\n\n
		%s\n
		The problem *may* be with the word "%s".\n
		Enter 1 to continue parsing EDL.
		The current shot that failed will NOT be included.'''.replace('\t','') \
				                                             % (errormessage, '  '.join(line), error['message'])

		inp = raw_input('Enter any other key to quit.\n')
		if inp!='1':
			sys.exit()


	def renumber(self):
		self.edits.sort(key=lambda e: int(e.edit_in))
		for i, edit in enumerate(self.edits):
			edit.number = i

	#def clean(self):
		#'''
		#Clean up double ups. Decrepated (just calls renumber)
		#'''
		#self.renumber()

	def get(self, key, default=None):
		'''Equivalent to ``self.__dict__.get()'''
		return self.__dict__.get(key, default)

	# TODO
	def __asName(self):
		''''%d_%s_%s' % (self.number, self.reel, cut_type)'''
		cut_type = 'nil'
		for k,v in GLOBALS.TRANSITION_DICT.iteritems():
			if v==self.transition_type:
				cut_type = k
				break

		return '%d_%s_%s' % (self.number, self.reel, cut_type)

def MINUS_ONE():
	return -1


'''
# diff_edit_source: number of frames difference between source and edit,
# this is a disastrous bug that may ocur when some meonkey has been editing,
# qPipe timecodes by hand,
self.diff_edit_source  = \
			 (Q['length_edit']  !='' and Q['length_source']  !='') \
			 and Q['length_edit'] - Q['length_source']  \
			 or None
return Q
'''

class _M2(object):
	'''No idea'''
	def __init__(self):
		self.reel = None
		self.fps = None
		self.time = None
		self.edits = None

		self.index = -1
		self.tot = -1

	def read(self, line, fps):

		# M2   TAPEC          050.5                00:08:11:08
		words = line.split()

		self.reel = 	words[1].lower()
		self.fps=	float(words[2])
		self.time=	TimeCode(words[3], fps)

		self.edits = line


if __name__=='__main__':
	edlFile = r'C:\qvisten\N\pelle2\edit\reels\reel_01.edl'
	edl = EditList(edlFile)

	CUTS = EditList()
	edlFiles = (
	    r"C:\Users\joju\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_5\qshot\edl\_pelle2_from_fcp\reel_01_XMLimport.edl",
	    r"C:\Users\joju\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_5\qshot\edl\_pelle2_from_fcp\reel_02_XMLimport.edl",
	    r"C:\Users\joju\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_5\qshot\edl\_pelle2_from_fcp\reel_03_XMLimport.edl",
	    r"C:\Users\joju\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_5\qshot\edl\_pelle2_from_fcp\reel_04_XMLimport.edl")

	for edlFile in edlFiles:
		eddie = EditList(edlFile)
		CUTS.extend([c for c in eddie if c.edit_type_str=='video'])


	for cut in CUTS:
		if cut.source_in == 0:
			print cut.clip_name.ljust(20), cut.source_in, cut.source_out

	eddie = EditList('_testfiles/knerten_new.edl')
	import doctest
	doctest.testmod(verbose=True)



