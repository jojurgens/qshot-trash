# -*- coding: utf-8 -*-
from __future__ import print_function
import sys, os
import unittest
sys.path.insert(1, os.path.abspath(__file__).split('tests')[0])
try: 
	import qshot
	from qshot.editorial.srt_parse import srt_parse, subtitle_prettify, subtitling, intervals
except:
	print("QShot not found, assuming local import")
	import srt_parse, subtitle_prettify, subtitling, intervals

EXAMPLE_SRT_QVISTEN_SYNTAX = """1
00:00:11,344 --> 00:00:14,320
hallo, her går det bra og vi
skal banke opp politimesteren...

2
00:00:14,320 --> 00:00:17,096
...så han ikke kan gå på en uke

3
00:00:17,090 --> 00:00:19,920
Haha han skal få så bank

4
00:00:19,976 --> 00:00:22,720
- Hei Bastian
- Hei JOnathan

"""

no_lastline = """1
00:00:11,344 --> 00:00:14,320
you lookin at me?
"""

no_text = """1
00:00:11,344 --> 00:00:14,320
"""

no_timecode = """1
"""

just_broken = """Vafler:
Melk
Juice
"""

invalid_timecode = """1
klokka ti --> ti over ti
you lookin at me?"""


class SRTParseTestCase(unittest.TestCase):
	def setUp(self):
		pass

	def test_srt(self):
		subtitles = srt_parse.srt_parse(EXAMPLE_SRT_QVISTEN_SYNTAX, warning_func=lambda x:None)
		srt = subtitles.dump_srt()
		self.assertEqual(srt.splitlines(), ("\xef\xbb\xbf"+EXAMPLE_SRT_QVISTEN_SYNTAX).splitlines()) # ouf

	def test_subtitle(self):
		# Parse SRT
		subtitles = srt_parse.srt_parse(EXAMPLE_SRT_QVISTEN_SYNTAX, warning_func=lambda x: None)
		# We have 4 lines
		self.assertEqual(len(subtitles), 4)
		# Get the third word of the first line, since it has UTF8
		subtitle_line = subtitles[0]
		first_word = subtitle_line.text[0].split()[2]
		self.assertEqual(first_word, u"går")

	def test_no_lastline(self):
		subtitles = srt_parse.srt_parse(no_lastline, warning_func=lambda x: None)
		# We have 4 lines
		self.assertEqual(len(subtitles), 1)
		self.assertEqual(subtitles.frames[0].text, ["you lookin at me?"])

	def test_no_text(self):
		subtitles = srt_parse.srt_parse(no_text, warning_func=lambda x: None)
		# We have 1 empty line
		self.assertEqual(len(subtitles), 1)
		self.assertEqual(subtitles.frames[0].text, [])

	def test_no_timecode(self):
		subtitles = srt_parse.srt_parse(no_timecode, warning_func=lambda x: None)
		# Gonna be empty because we break out early
		self.assertEqual(len(subtitles), 0)

	def test_just_broken(self):
		subtitles = srt_parse.srt_parse(just_broken, warning_func=lambda x: None)
		# Gonna be empty because we break out early
		self.assertEqual(len(subtitles), 0)

	def test_empty(self):
		subtitles = srt_parse.srt_parse("", warning_func=lambda x: None)
		# Gonna be empty because we break out early
		self.assertEqual(len(subtitles), 0)

	def test_empty(self):
		subtitles = srt_parse.srt_parse("", warning_func=lambda x: None)
		# Gonna be empty because we break out early
		self.assertEqual(len(subtitles), 0)

	# The above is just for cases where there's very basic issues or garbage at the end of the file. 
	# Other cases, like broken timecode, will just except

	# Run internal tests from subtitling
	def test_subtitling_timecode(self):
		subtitling.test_timecode()

	def test_subtitling_subtitle_frame(self):
		subtitling.test_subtitle_frame()

	def test_subtitling_subtitles(self):
		subtitling.test_subtitles()

	# Run internal tests from intervals
	def test_intervals(self):
		intervals.test_intervals()

EXAMPLE_SRT_QVISTEN_PRETTIFIED = [
u'- hallo, her g\xe5r det bra og vi skal banke opp politimesteren s\xe5 han ikke kan g\xe5 p\xe5 en uke',
u'- Haha han skal f\xe5 s\xe5 bank',
u'- Hei Bastian',
u'- Hei JOnathan'
]

class PrettifyTestCase(unittest.TestCase):
	def test_prettify(self):
		# Parse SRT
		subtitles = srt_parse.srt_parse(EXAMPLE_SRT_QVISTEN_SYNTAX, 30)
		prettified = subtitle_prettify.prettify_subtitles(subtitles)
		self.assertEqual(EXAMPLE_SRT_QVISTEN_PRETTIFIED, prettified)

if __name__ == '__main__':
	unittest.main()
