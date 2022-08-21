# -*- coding: utf-8 -*-
"""

// Spec:

1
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

kan prettyfies til
- hallo, her går det bra og vi skal banke opp politimesteren så han ikke kan gå på en uke
- Haha han skal få så bank
- Hei Bastian
- Hei JOnathan

En person snakker - ingen hyphen
To snakker på samme plakat - hyphen
Samme person snakker videre på neste plakat, da er det ...

MEN hvis siste plakat på et shot ender med ...
Og karakteren ssnakker videre i neste shot med ... først
Da skal vi ha splitta på tc og ... på begge i prettyfied

// end spec

"""
from __future__ import print_function
from . import srt_parse

# Alternative dialogue prefixes. Since most monowidth fonts can't show them, don't rely on how they look in this sourcecode
EM_DASH = u"\u2014"             # — A hyphen that is slightly wider
HORIZONTAL_DASH = u"\u2015"     # ―	Same as EM Dash, but very wide

# Invalid, but might be used
FIGURE_DASH = u"\u2012"         # ‒	Supposed to be used as a "blank" digit since it has the same width
EN_DASH = u"\u2013"             # –	Supposed to be used as a break in sentences, shorter than EM but wider than a hyphen

# And a list of all of them to match against. One letter only!
DIALOGUE_PREFIXES = ["-", HORIZONTAL_DASH, EN_DASH, FIGURE_DASH, EM_DASH]

# Read here if you want to know too much about horizontal lines in typography: https://en.wikipedia.org/wiki/Dash

def prettify_subtitles(subtitles, dialogue_prefix = "- "):
	output = []
	current_dialogue = None # String that will be added to and emitted when a new dialogue starts
	for subtitle_frame in subtitles:
		# Each subtitle frame consists of multiple lines of text
		for text_line in subtitle_frame.text:
			s = text_line.strip()
			# This already has a dialogue prefix
			if text_line[0] in DIALOGUE_PREFIXES:
				# Emit previous dialogue since we are starting a new line
				if current_dialogue:
					output.append(current_dialogue)
					current_dialogue = None
				s = s[1:].strip() # Remove prefix "-""
			# Remove prefix "..."
			if s.startswith("..") or s.startswith("..."):
				if not dialogue_continues:
					print("Warning, subtitle-frame {} starts with '...', when the previous frame does not end with '...'".format(subtitle_frame.idx))
				while s.startswith("."):
					s = s[1:]
			# Remove trailing "..."
			if s.endswith("..") or s.endswith("..."):
				while s.endswith("."):
					s = s[:-1]
				dialogue_continues = True
			else:
				dialogue_continues = False
			# Build the text to emit (later)
			if not current_dialogue:
				current_dialogue = dialogue_prefix + s
			else:
				current_dialogue = current_dialogue + " " + s

		# Emit unless we have a continuing line
		if not dialogue_continues:
			output.append(current_dialogue)
			current_dialogue = None

	# Emit any text we have
	if current_dialogue:
		output.append(current_dialogue)
		current_dialogue = None

	return output

if __name__ == '__main__':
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

	subtitles = srt_parse.srt_parse(EXAMPLE_SRT_QVISTEN_SYNTAX, 30)
	prettify_subtitles(subtitles)

