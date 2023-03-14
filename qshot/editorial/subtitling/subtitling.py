from __future__ import print_function
from __future__ import division
import copy
from .intervals import Interval
from qshot.qsix import unicode
from qshot.qsix import range2

class Timecode(object):
	"""A timecode"""
	__slots__ = ["timecode", "framerate"]
	def __init__(self, framerate, frameno):
		"""Default is timecode is frames"""
		self.framerate = framerate
		self.timecode = frameno
		#if type(frameno) == int:
		#	self.timecode = float(frameno)

	@classmethod
	def by_srt_timecode(cls, framerate, timecode_string):
		"""Decodes a timecode in the format "hh:mm:ss,mss" as used by SRT subtitles"""
		# 00:01:02,090
		h,m,s_ms = timecode_string.split(":")
		s, ms = s_ms.split(',')
		#print(timecode_string, h,m,s,ms)
		ms = ms.ljust(3, "0") # eg. 01 -> 010
		f = int(h) * 3600 + int(m) * 60 + int(s) + float(ms) // 1000
		frame = f * framerate
		return cls(framerate, frame)

	def srt_timecode(self):
		"""Returns a timecode string as used by SRT subtitles"""
		tc = self.timecode
		if type(tc) == int:
			tc = float(tc)
		f = tc // self.framerate
		h,m,s = f // 3600, (f // 60) % 60, f % 60
		return ("%02d:%02d:%06.3f" % (h, m, s)).replace('.', ',')

	def standard_timecode(self):
		tc = self.timecode
		if type(tc) == int:
			tc = float(tc)
		f = tc // self.framerate
		h,m,s = f // 3600, (f // 60) % 60, f % 60
		frame = tc % self.framerate
		if h:
			return ("%02d:%02d:%02d.%02d" % (h, m, s, frame))
		return ("%02d:%02d.%02d" % (m, s, frame))


	#def __str__(self):
	#	return self.srt_timecode()

	def __repr__(self):
		return "Timecode({}, {})".format(self.framerate, self.timecode)

	def __float__(self):
		tc = self.timecode
		if type(tc) == int:
			tc = float(tc)
		return tc // self.framerate

	def __eq__(self, v):
		if type(v) is not Timecode:
			return False
		return (self.framerate == v.framerate) and (self.timecode == v.timecode)

	def __cmp__(self, v):
		tc = float(self)
		return cmp(tc, v)

	def __add__(self, v):
		assert type(v) == Timecode
		assert v.framerate == self.framerate
		return Timecode(self.framerate, self.timecode + v.timecode)

	def __sub__(self, v):
		assert type(v) == Timecode
		assert v.framerate == self.framerate
		return Timecode(self.framerate, self.timecode - v.timecode)

	def __abs__(self):
		return Timecode(self.framerate, abs(self.timecode))


def test_timecode():
	tc = Timecode(30, 30*5)
	#assert str(tc) == "00:00:05,000"
	#assert float(tc) == 5.0 # seconds
	if 0:
		later_tc = Timecode(30, 30*(5 + 3))
		earlier_tc = Timecode(30, 30*(5 - 3))
		assert later_tc > tc
		assert tc > earlier_tc

class SubtitleFrame(object):
	"""A single frame of a subtitle"""
	__slots__ = ["idx", "timecode_in", "timecode_out", "text"]
	def __init__(self, idx, timecode_in, timecode_out, text):
		assert type(idx) == int, "Index must be an integer" # Note, with WebVTT this is not true anymore
		assert isinstance(text, (list, tuple)), "Text must be a list"
		#assert len(text) > 0, "Text is empty" # We allow empty lines
		assert all([isinstance(s, (str, unicode)) for s in text]), "All lines must be string or unicode"
		self.idx = idx
		self.timecode_in = timecode_in
		self.timecode_out = timecode_out
		self.text = text

	def __str__(self):
		text = u'\n'.join(self.text)
		s = u"#%04d %s - %s\n%s\n" % (self.idx, self.timecode_in.standard_timecode(), self.timecode_out.standard_timecode(), text)
		return s.encode("utf8")

	def __repr__(self):
		return "<#%d %r-%r %10s..>" % (self.idx, self.timecode_in, self.timecode_out, self.text)

	def interval(self):
		return Interval(self.timecode_in, self.timecode_out)

	def set_interval(self, interval):
		self.timecode_in, self.timecode_out = interval

	def copy(self):
		return copy.deepcopy(self)


def test_subtitle_frame_at_framerate(fr):
	sf = SubtitleFrame(1, Timecode(fr, 5), Timecode(fr, 25), ["*dialogue*"])
	i = sf.interval()
	assert i.a.timecode == 5     # No conversion
	i.move(Timecode(fr, 2))      # Move forward two seconds
	assert i.a.timecode == 7     # Move works
	sf.set_interval(i)           # Update the frame
	assert(sf.timecode_in == i.a)
	assert(sf.timecode_out == i.b)
	# Measure length
	#x = i.length()
	assert i.length() == Timecode(fr, 20)

def test_subtitle_frame():
	from fractions import Fraction
	test_subtitle_frame_at_framerate(30)
	test_subtitle_frame_at_framerate(Fraction(60000,1001)) # !!
	test_subtitle_frame_at_framerate(59.97)


class Subtitles(object):
	"""Subtitles, which consists of SubtitleFrames"""
	__slots__ = ["frames"]
	def __init__(self, frames = None):
		if frames == None:
			frames = []
		self.frames = frames

	def __iter__(self):
		return iter(self.frames)

	def __getitem__(self, idx):
		return self.frames[idx]

	def __len__(self):
		return len(self.frames)

	def add(self, subtitle_frame):
		self.frames.append(subtitle_frame)

	def dump_srt(self, newline="\r\n"):
		l = []
		for idx, each in enumerate(self):
			# We ignore the index stored in each frame, since it has to be sequential anyway
			# .. and WebVTT can have any value so let's not mess with them
			l.append(str(idx + 1)) # SRT is base 1
			l.append("{} --> {}".format(each.timecode_in.srt_timecode(), each.timecode_out.srt_timecode()))
			l.extend(each.text)
			l.append("")
		l.append("")
		s = newline.join(l)
		return s.encode("utf-8-sig") # Adds unicode BOM to the start of the file

	def interval(self):
		if len(self) == 0:
			return None
		mi = self[0].timecode_in
		ma = self[0].timecode_out
		for sf in self[1:]:
			mi = min(sf.timecode_in, mi)
			ma = max(sf.timecode_out, ma)
		return Interval(mi, ma)

	def slice(self, a, b):
		l = []
		i = Interval(a, b)
		for sf in self:
			# If we want to include lines that ends exactly at the start, use touch instead of overlap
			if sf.interval().overlap(i):
				l.append(sf.copy())
		return Subtitles(l)

	def move(self, amount):
		for sf in self:
			i = sf.interval()
			i.move(amount)
			sf.set_interval(i)

	def crop(self, limits):
		ns = self.slice(limits.a, limits.b)
		l = []
		for sf in ns:
			i = sf.interval()
			b = i.crop(limits)
			if not b:
				continue
			sf.set_interval(i)
			l.append(sf.copy())
		return Subtitles(l)

	def save_subtitles(self, output_filename):
		with open(output_filename, "wb") as f:
			f.write(self.dump_srt())


def test_subtitles():
	# Create frame
	fr = 50
	sf = SubtitleFrame(1, Timecode(fr, 5), Timecode(fr, 25), ["*dialogue*"])
	# Create subtitles and add the frame
	subs = Subtitles()
	subs.add(sf)
	assert len(subs) == 1 # has length
	assert len([x for x in subs]) == 1 # iteration
	assert subs[0] == sf
	# Dump an SRT file
	d = subs.dump_srt()
	assert d == '\xef\xbb\xbf1\r\n00:00:00,100 --> 00:00:00,500\r\n*dialogue*\r\n\r\n'
	# Test time slice
	subs = Subtitles()
	for n in range2(5):
		sf = SubtitleFrame(n, Timecode(fr, (30 * n + 5)), Timecode(fr, (30 * n + 25)), ["*dialogue* {}".format(n)])
		subs.add(sf)
	assert len(subs) == 5 # We added five
	assert subs.interval().length() == Timecode(fr, 140) # That's how long it is
	sliced_subs = subs.slice(Timecode(fr, 55), Timecode(fr, 120))
	# >>> print(sliced_subs.frames)
	# [#1 Timecode(50, 35)-Timecode(50, 55) ['*dialogue* 1']..>, <#2 Timecode(50, 65)-Timecode(50, 85) ['*dialogue* 2']..>, <#3 Timecode(50, 95)-Timecode(50, 115) ['*dialogue* 3']..>]
	assert sliced_subs.interval().length() == Timecode(50, 50)
	sliced_subs.move(Timecode(fr, -65))
	assert sliced_subs[0].timecode_in == Timecode(fr, 0)
	# Crop
	crop_range = Interval(Timecode(fr, 10), Timecode(fr, 40))
	cropped_subs = sliced_subs.crop(crop_range)
	assert cropped_subs.interval() == crop_range # Of course, the total interval might change, but not in this case
	assert cropped_subs.interval().length() == crop_range.length() # Ditto
	# Doublecheck that things hasn't been modified
	assert subs.interval().length() == Timecode(fr, 140) # That's how long it is
	# Modify the cropped sub, and let's hope it doesn't affect anything
	cropped_subs[0].text = ["*Cropped*"]
	if cropped_subs.frames[0] == subs.frames[2]:
		print("Cropped:", cropped_subs.frames[0], "\nOriginal:", subs.frames[2])
		print("We have a problem that modifying the results of a cropped sub affects the original sub")
	assert cropped_subs.frames[0] != subs.frames[2]
	assert sliced_subs.frames[0] != subs.frames[2]
	assert sliced_subs.frames[0] != cropped_subs.frames[0]

def tests():
	test_timecode()
	test_subtitle_frame()
	test_subtitles()


if __name__ == '__main__':
	#print(tc.timecode)
	tests()

	# An aside
	# I found this timecode 00:01:02,090 which doesn't fit any framerates apart from 200 and 300
	if 0:
		f = 0.090
		found = 1
		for n in range2(1, 1000):
			x = f * n
			if int(x) == x:
				print(n)
				# prints 100, 200, 300, ..., 900
	# end
