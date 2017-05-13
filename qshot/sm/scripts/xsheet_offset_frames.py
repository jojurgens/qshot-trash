# -*- coding: utf-8-*-

"""
Quick hack to offset the dialogue in an xsheet before any frames are shot.
Copy the offending text from take.xml and paste it below, run the script,
then paste the result back into take.xml.
"""


# set the offset frames value here
OFFSET = 60

# Paste the xsheet text here, inside the triple quotes - """ <scen ... /> """
TEXT = u"""
    <scen:note frame="14" message="And now" alert="false"/>
    <scen:note frame="23" message="everybody is asking" alert="false"/>
    <scen:note frame="57" message="if the moon landing" alert="false"/>
    <scen:note frame="86" message="can be in jeopordy " alert="false"/>
"""

if __name__=='__main__':
	frames = TEXT.strip().split('\n')
	for i, line in enumerate(frames):
		splat = line.split('"')
		if 'scen:note frame=' in line:
			framenum_index = 1
		else:
			framenum_index = splat.index(' frame=') + 1
		framenum = int(splat[framenum_index]) + OFFSET
		splat[framenum_index] = str(framenum)
		frames[i] = '"'.join(splat)
	print '   ' + '\n'.join(frames)
