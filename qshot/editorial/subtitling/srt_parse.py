from __future__ import print_function
"""
	SRT Parser

	- 	Reads and saves SRT files without any dataloss (apart from possible rounding errors in the timecode)	
	-	UTF8 should work fine
	-	Not extremely hardened against malformed files. Some common cases are covered
	-	Framerate is not really used, but is there for completeness sake.

	It's not meant to be hyper-dynamic or a base for a massive editor or anything, but I guess the parts are there if you want to.

"""

from .subtitling import Timecode, Subtitles, SubtitleFrame


# Parsing
def parse_srt_timecode_interval(framerate, s):
	a, b = s.split(" --> ")
	a, b = [Timecode.by_srt_timecode(framerate, x) for x in (a, b)]
	return a, b

class EOFSentinel(object):
	"""A sentinel that marks an EOF used when iterating"""
	pass

UNICODE_BOM_UTF8 = '\xef\xbb\xbf'
def srt_parse(s, framerate = 24, warning_func = print):
	subtitles = Subtitles()
	#assert s.startswith(UNICODE_BOM_UTF8), "Assume that file starts with an UTF8 marker"
	s = s.decode('utf-8-sig') # Handle UNICODE BOM at the start of the line. Should we trip here if it's something weird?
	raw_lines = s.splitlines()
	raw_lines.append(EOFSentinel) # This will be the marker of EOF
	# God this was such a bad idea but code is short!
	line = iter(raw_lines)
	while True:		
		first_line = next(line)
		if first_line == EOFSentinel:
			break
		if not first_line.isdigit():
			warning_func("Warning: Expected subtitle frame number but got something else. Aborting.")
			break
		idx = int(first_line)
		timecode_string = next(line)
		if timecode_string == EOFSentinel:
			warning_func("Warning: No timecode. Aborting.")
			break

		text = []
		while True:
			text_line = next(line)
			if not text_line or text_line == EOFSentinel:
				break
			text.append(text_line)
		a, b = parse_srt_timecode_interval(framerate, timecode_string)
		subframe = SubtitleFrame(idx, a, b, text)
		subtitles.add(subframe)
		if text_line == EOFSentinel:
			warning_func("Warning: No trailing newline.")
			break
	return subtitles

def srt_parse_file(srt_filename, framerate = 24):
	s = None
	with open(srt_filename, "rb") as f:
		s = f.read()
	return srt_parse(s, framerate)

if __name__ == '__main__':
	from fractions import Fraction
	# Open and parse 
	srt_filename = "q026.0_animatic00_english_v001.srt"
	subtitles = srt_parse_file(srt_filename, Fraction(60, 1))
	#save_subtitles(subtitles, "output.srt")
	
	input_file = open(srt_filename, "rb").read()
	assert input_file == subtitles.dump_srt(), "SRT differs when read compared to written"
