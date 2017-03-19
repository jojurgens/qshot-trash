# -*- coding: utf-8-*-

"""
Quick hack to offset the dialogue in an xsheet before any frames are shot.
Copy the offending text from take.xml and paste it below, run the script, 
then paste the result back into take.xml.
"""


# set the offset frames value here
OFFSET = 20

# Paste the xsheet text here, inside the triple quotes - """ <scen ... /> """
TEXT = u"""
   <scen:note alert="false" frame="23" message="T"/>
   <scen:note alert="false" frame="25" message="TI"/>
   <scen:note alert="false" frame="26" message="I"/>
   <scen:note alert="false" frame="29" message="L"/>
   <scen:note alert="false" frame="35" message="LE"/>
   <scen:note alert="false" frame="36" message="ÆØÅ"/>
"""

if __name__=='__main__':
	frames = TEXT.strip().split('\n')
	for i, line in enumerate(frames):
		splat = line.split('"')
		framenum_index = splat.index(' frame=') + 1
		framenum = int(splat[framenum_index]) + OFFSET
		splat[framenum_index] = str(framenum)
		frames[i] = '"'.join(splat)
	print '   ' + '\n'.join(frames)
