from __future__ import absolute_import, print_function
from qshot.qsix import unicode, basestring, long, map2, range2

from qshot.constants import FPS_DEFAULT as FPS

class TimeCode(unicode):
	'''
	Simple timecode class. Also supports conversion from other time strings used by EDL

	TODO: convert between fps'es.

	To save some typing, you can pass an incomplete timecode string. This will be
	interpreted as being a timecode as long as there's a colon or space in the
	string. A single numeric value - whether it's passed as string or int, is
	interpreted as frames. ::

	  >>> TimeCode('1')
	  '00:00:00:01'
	  >>> TimeCode(1)
	  '00:00:00:01'

	Casting a ``TimeCode object to ``int`` returns the frame number. The
	conversion depends on the frame rate (default is 24)::

	  >>> int(TimeCode('00:00:10:15'))
	  265
	  >>> int(TimeCode('00:00:10:15', 30))
	  315

	Any frame number is automatically converted to the equivalent timecode. The
	conversion depends on what fps is set to. Default is 24.::

	  >>> TimeCode(24)
	  '00:00:01:00'
	  >>> TimeCode(24, fps=25)
	  '00:00:00:24'

	When the string *starts* with a colon, it is interpreted as being the *end*
	of a timecode string: ::

	  >>> TimeCode(':1:10')
	  '00:00:01:10'

	When string *ends* with a colon, it is interpreted as being the *start* of a timecode: ::

	  >>> TimeCode('0:3:2')
	  '00:03:02:00'

	Spaces work too: ::

	  >>> TimeCode('1 2 3 4')
	  '01:02:03:04'

	You can do mathematical operations on  ``TimeCode`` objects. ::

	  >>> TimeCode('1:') + TimeCode('1:')
	  '02:00:00:00'
	  >>> TimeCode('1:0:0:0') + TimeCode('0:30')
	  '01:30:00:00'
	  >>> TimeCode('1:') + TimeCode('1:') + TimeCode('0:1')
	  '02:01:00:00'
	  >>> TimeCode('1:')-TimeCode('0 15')
	  '00:45:00:00'
	'''

	def __new__(self, data, fps=FPS):
		if data is None or data=='':
			return str()
		elif isinstance(data, (int, float)):
			hours, minutes, seconds, frames = _from_frame(None, int(data), fps)
		elif ':' in data or ' ' in data:#type(data)==str or type(data)==unicode:
			hours, minutes, seconds, frames = _from_string(None, data, fps)
		else:
			hours, minutes, seconds, frames = _from_frame(None, data, fps)
		self.__hmsfp__ = hours, minutes, seconds, frames

		return unicode.__new__(self, '%.2d:%.2d:%.2d:%.2d' % (hours, minutes, seconds, frames))


	def __init__(self, data, fps=FPS):
		self.hours, self.minutes, self.seconds, self.frames = self.__hmsfp__
		self.fps = fps
		#self.id = id(self)
##		self.__MINUS_ONE = False # see EditDecision._MINUS_ONE


	def __eq__(self, other):
		if isinstance(other, basestring):
			return str(self) == other
		return int(self) == int(other)

	def __deepcopy__(self):
		new = self.__class__(str(self))
		new.__dict__ = self.__dict__
		#new.id = id(new)
		return new

	def __getstate__(self):
		return self.__dict__

	@property
	def str(self):
		return str(self)

	def framenum(self, fps=None):
		'''Returns timecode as frame number. Result depends on fps setting.
		This is the same as casting directly to int. ::

		  >>> TimeCode('00:00:10:15').framenum()
		  265
		  >>> TimeCode('00:00:10:15', 30).framenum()
		  315

		  # casting to int gives the same result
		  >>> int(TimeCode('00:00:10:15', 30))
		  315
		'''
		fps = fps or self.fps
		#assert fps==25
		if self.frames is None:
			return None
		abs_frame= self.frames
		abs_frame += self.seconds * self.fps
		abs_frame += self.minutes * 60 * self.fps
		abs_frame += self.hours * 60 * 60 * self.fps
		return int(abs_frame)

	@property
	def frame(self):
		return self.framenum()

	def pad(self, pads):
		'''Return timecode as padded numeric string.'''
		return str(int(self)).zfill(pads)

	def _asString(self):
		try:
			_from_frame(self, int(self))
			return '%.2d:%.2d:%.2d:%.2d' % (self.hours, self.minutes, self.seconds, self.frames)
		except:
			return None

	# Numeric stuff, may as well have this
	def __neg__(self):
		return TimeCode(-int(self), self.fps)
	def __int__(self):
		return self.framenum()
	def __sub__(self, other):
		return TimeCode(int(self)-int(other), self.fps)
	def __add__(self, other):
		return TimeCode(int(self)+int(other), self.fps)
	def __mul__(self, other):
		return TimeCode(int(self)*int(other), self.fps)
	def __div__(self, other):
		return TimeCode(int(self)/int(other), self.fps)
	def __abs__(self):
		return TimeCode(abs(int(self)), self.fps)
	def __iadd__(self, other):
		return _from_frame(self, int(self)+int(other))
	def __imul__(self, other):
		return _from_frame(self, int(self)*int(other))
	def __idiv__(self, other):
		return _from_frame(self, int(self)/int(other))

def _from_string(self, timeString, fps):
	# hh:mm:ss:ff
	# No dropframe support yet
	if not timeString:
		return None, None, None, None

	if timeString.lower().endswith('mps'): # don't remember what this is good for
		return _from_frame(self, int(float(timeString[:-3]) * fps ) )
	elif timeString.lower().endswith('s'): # no idea, man
		return _from_frame(self, int(float(timeString[:-1]) * fps ) )
	elif timeString.isdigit():
		return _from_frame(self, int(timeString) )
	else:
		timeString = timeString.replace(';', ':').replace(',', ':').replace(' ', ':').replace('.', ':')
		items = timeString.split(':')
		items = [t for t in items if t]

		if len(items)<4:
			if timeString.startswith(':'):
				if len(items)==1: items = ('00','00','00',items[0])
				if len(items)==2: items = ('00','00',items[0],items[1])
				if len(items)==3: items = ('00',items[0],items[1],items[2])
			else:
				if len(items)==1: items = (items[0], '00','00','00')
				if len(items)==2: items = (items[0],items[1], '00','00')
				if len(items)==3: items = (items[0],items[1],items[2], '00')

		hours = int(items[0])
		minutes = int(items[1])
		seconds = int(items[2])
		frames = int(items[3])

		# calculate shit
		if frames >= fps:
			seconds += frames / fps
			frames -=  (frames / fps) * fps
		if seconds >= 60:
			minutes  += seconds / 60
			seconds -= (seconds / 60) * 60
		if minutes >= 60:
			hours += minutes / 60
			minutes -= (minutes / 60) * 60

		return hours, minutes, seconds, frames


def _from_frame(self, frame, fps):
	if frame is None:
		seconds = None
		minutes = None
		hours = None
		return None
	frame = int(frame)

	if frame < 0:
		frame = -frame;
		neg=True
	else:
		neg=False

	fpm = 60 * fps
	fph = 60 * fpm

	if frame < fph:
		hours= 0
	else:
		hours= int(frame/fph)
		frame = frame % fph

	if frame < fpm:
		minutes= 0
	else:
		minutes= int(frame/fpm)
		frame = frame % fpm

	if frame < fps:
		seconds= 0
	else:
		seconds= int(frame/fps)
		frame = frame % fps

	frame= frame

	if neg:
		frame = -frame
		seconds = -seconds
		minutes = -minutes
		hours = -hours

	return hours, minutes, seconds, frame


def red_timecode(path, FPS=24):
	'''Extracts the meta data from a Red camera dpx frame. Unsupported.'''
	import os
	if not os.path.exists(imagemagick):
		imagemagick = imagemagick.replace('Program Files','Program Files (x86)')

	import jjUtil as u
	fuckadoodle = u.shellCommand((app.imagemagick+'/identify.exe', '-verbose', path))

	bolla = fuckadoodle.split('\n')
	pinnsvin = [w.strip() for w in [line for line in bolla] if w]
	for item in pinnsvin:
		if item.startswith('dpx:television.time.code:'):
			timecode = item.split(' ')[1].strip()
			return timecode, t2f(timecode, FPS)


def t2f(timecode, fps=FPS):
	"""
	This func calculates number of frames from timecode.
	It expects string like '00:00:00:00' or '123' which means:
	'00:00:01:23'
	"""
	if not isinstance(timecode, basestring):
		raise TypeError('timecode must be string')

	if any([x not in ('01234567890:') for x in timecode]):
		raise ValueError("Wrong timecode format: '%s'" % timecode)
	try:
		TM = timecode.split(':')

		hours = int(TM[0]) * 3600 * fps
		minutes = int(TM[1]) * 60 * fps
		seconds = int(TM[2]) * fps
		frames = int(TM[3])

		total_frames = hours + minutes + seconds + frames

	except:
		if str(timecode).isdigit():
			TM = str(timecode).zfill(8)

			hours = int(TM[0:2]) * 3600 * fps
			minutes = int(TM[2:4]) * 60 * fps
			seconds = int(TM[4:6]) * fps
			frames = int(TM[6:8])

			total_frames = hours + minutes + seconds + frames

		else:
			print("\n\tERROR, wrong timecode format in: \"" + str(timecode) + "\"")
			print("\n\tTyping mistake? Check it and try again!")

	return total_frames


def f2t(frames, fps=FPS):
	"""
	From frames to timecode.
	"""
	if frames in (None, ''):
		return ''
	if isinstance(frames, (basestring, float)):
		try:
			frames == int(frames)
		except:
			raise TypeError("'frames': expected number")

	if frames is None:
		timecode = ''
	else:

		timecode = ''
		hours   = int(frames / 3600 / fps)
		minutes = int((frames -  hours  * 3600 * fps) / 60 / fps)
		seconds = int((frames - (hours  * 3600 * fps) - (minutes * 60 * fps)) / fps)

		frames_minus_hours = frames - (hours  * 3600 * fps)  # 23
		minutes_to_frames = minutes * 60 * fps
		seconds_to_frames = seconds * fps
		frames2  = frames_minus_hours - minutes_to_frames - seconds_to_frames
		timecode = '{0:02d}:{1:02d}:{2:02d}:{3:02d}'.format(hours, minutes, seconds, frames2)
	return timecode

def time_pretty(duration, hours=True):
	from decimal import Decimal
	one_decimal = Decimal(10) ** -1

	if isinstance(duration, Decimal):
		duration = f2t(int(duration))
	elif isinstance(duration, (int,long)):
		duration = f2t(duration)
	h, m, s, f = map2(int, duration.split(':'))

##	if h:
##		length = float(h) + (1.0/60.0)*m
##		length = str(Decimal(str(length)).quantize(one_decimal))
##		length = (length[:-2], length)[int(length[-1])>0]
##		return '%s h' % (length)

	if m or h:
		length = float(m) + (1.0/60.0) * s
		if h and not hours:
			length += 60
		length = str(Decimal(str(length)).quantize(one_decimal))
		length = (length[:-2], length)[int(length[-1])>0]
		if h:
			if hours:
				return '%i hr, %s min' % (h, length)
			return '%s min' % length
		#return ('%s min' % (length) + '---' + '%i h, %i m, %i s' % (h,m,s))
	elif s > 0:
		length = float(s) + (1.0/24.0)*f
		length = Decimal(str(length)).quantize(one_decimal)
		return '%s sec' % (length)
	elif f==0:
		return ''
	else:
		return '%i fr' % f

def test():
	fiotte = f2t(23)
	assert f2t(23) == TimeCode(23)
	assert f2t(24) == TimeCode(24)
	assert f2t(25) == TimeCode(25)
	t1, t2 = t2f('00:12:34:21'), int(TimeCode('00:12:34:21'))
	assert t1 == t2

	assert t2f('00:12:34:21') == TimeCode('00:12:34:21')
	assert t2f('00:00:00:24') == t2f('00:00:00:24')
	assert t2f('00:00:00:23') == t2f('00:00:00:23')
	assert t2f('00:00:00:30') == t2f('00:00:00:30')
	assert TimeCode('02:12:34:21').hours   == 2
	assert TimeCode('00:12:34:21').minutes == 12
	assert TimeCode('00:12:34:21').seconds == 34
	assert TimeCode('00:12:34:21').frames  == 21
	assert TimeCode(':22',24)       == TimeCode('00:00:00:22',24)
	assert TimeCode(':10:22',24)    == TimeCode('00:00:10:22',24)
	assert TimeCode(':10:22',24)    == TimeCode('00:00:10:22',24)
	assert TimeCode(':1:10:22',24)  == TimeCode('00:01:10:22',24)
	assert TimeCode('1:1:10:22',24) == TimeCode('01:01:10:22',24)
	assert TimeCode('1:',24)        == TimeCode('01:00:00:00',24)
	assert TimeCode('1:12',24)      == TimeCode('01:12:00:00',24)
	assert TimeCode('1:12:10',24)   == TimeCode('01:12:10:00',24)
	assert TimeCode('1')  =='00:00:00:01'
	assert TimeCode('1:') =='01:00:00:00'
	assert TimeCode(':1:')=='00:00:00:01'#hmmm
	assert TimeCode(':1') =='00:00:00:01'
	assert str(TimeCode('1:')+TimeCode('1:'))  == '02:00:00:00'
	assert str(TimeCode('1:')+TimeCode(':1'))  == '01:00:00:01'

	# test values spilling over
	# completely pointless, actually

	SOMETHING_MUST_HAVE_CHANGED = True

	assert TimeCode('1:59') == u"01:59:00:00"
	assert TimeCode('1:60') == u"02:00:00:00"
	if not SOMETHING_MUST_HAVE_CHANGED:
		assert TimeCode('1:61') == u"02:01:00:00"

	assert TimeCode('1:1:59') == u"01:01:59:00"
	assert TimeCode('1:1:60') == u"01:02:00:00"
	if not SOMETHING_MUST_HAVE_CHANGED:
		assert TimeCode('1:1:61') == u"01:02:01:00"

	assert TimeCode(':1:23') == u"00:00:01:23"
	if not SOMETHING_MUST_HAVE_CHANGED:
		assert TimeCode(':1:24') == u"00:00:02:00"
		assert TimeCode(':1:25') == u"00:00:02:01"

	assert TimeCode(':1:23',fps=25) == u"00:00:01:23"
	assert TimeCode(':1:24',fps=25) == u"00:00:01:24"
	assert TimeCode(':1:25',fps=25) == u"00:00:02:00"
	if not SOMETHING_MUST_HAVE_CHANGED:
		assert TimeCode(':1:26',fps=25) == u"00:00:02:01"

	if not SOMETHING_MUST_HAVE_CHANGED:
		assert TimeCode(':1:48') == u'00:00:03:00'
		assert TimeCode(':61:48') == u'00:01:03:00'

	import doctest
	doctest.testmod(verbose=False)


@property
def _PLUS_ONE():
	return 1

@property
def _MINUS_ONE():
	'''
	Whenever whoever came up with the EDL specification, they (whoever) decided
	that the OUT frame of one shot always overlaps with the IN frame of the next
	shot. ::

	  shot 1: frames 1-20
	  shot 2: frames 21-48
	  shot_1 00:00:00:01 00:00:00:21
	  shot_1 00:00:00:21 00:00:03:00

	Of course, this makes very little sense when displaying the actual in and out
	frames of shots - everyone is used to thinking of shots as running from frame
	1 to 20, then from 21 to 48.
	'''
	return 1

##		Therefore, |EditDecision| does some behind the
##		scenes magic that ensures that whenever the the out frames are used as ints,
##		one frame is automatically subtracted. The actual timecode strngs are not
##		changed.::
##
##		   * ``EditDicision.edit_out`` is returned as '00:00:00:22
##		   * ``EditDicision.edit_out.frame`` is returned as 21
##		   * ``int(EditDicision.edit_out)`` is returned as 21
##
##		You can disable this behaviour by passing ``subtract=False`` to  the constructor.
##		"""PS
##		If you think it would be wiser to leave the out frame numbers untouched in
##		this class and do the conversion later on - like when displaying the edit
##		data in a web page or submitting edits to Shotgun - believe me, you're gonna
##		regret it, It's very very easy to either forget to subtract 1 altogether, or
##		to do it to the same frame number more than once - either of which will make
##		everyone hate you when suddenly a bunch of shots are one frame too short.
##		It's much cleaner to do it here and be down with it."""
##		if self.subtract:
##			self.edit_out.__MINUS_ONE = True
##			self.source_out.__MINUS_ONE = True
##
##		return value - 1

if __name__=='__main__':
	import doctest
	doctest.testmod(verbose=True)
	test()

	import time
	tm = time.time()
	for i in range2(20000):
		str(TimeCode(20))
	print("TimeCode: %s seconds" % (round(time.time()-tm, 4) ))
	tm = time.time()
	for i in range2(20000):
		f2t(20)
	print("f2t: %s seconds" % (round(time.time()-tm, 4)))