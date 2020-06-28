HEAD = 10
TAIL = 10
DESKTOP_INI = False
FPS = 24
RAW_EXT = 'cr3'
CAMERA = 'Canon EOS 90D'

# dragon starts on frame 1, premiere/qshot on 0, what to do
OFFSET = 1
OVERWRITE = False

ISO = 100, 125, 160, 200, 250, 320, 400, 800, 1600
APERTURE = 1.8, 2, 2.2, 2.5, 2.8, 3.2, 3.5, 4, 4.5, 5, 5.6, 6.3, 7.1, 8, 9, 10, 11, 13, 14, 16, 18, 20, 22
SHUTTER = ("30'' 25'' 20'' 15'' 13'' 10'' 8'' 6'' 5'' 4'' 3''2 2''5 2'' 1''6 1''3 1'' 0''8 0''6 0''5 0''4 0''3"
           " 1/4 1/5 1/6 1/8 1/10 1/13 1/15 1/20 1/25 1/30 1/40 1/50 1/60 1/80 1/100"
           " 1/125 1/160 1/200 1/250 1/320 1/400 1/500 1/640 1/800 1/1000").split(' ')


DRAGON_SET_APERTURE = False
"""When shooting with completely manual lenses (eg Canon cameras with Nikon
lenses), Dragon can't set the aperture, so the aperture value in
take.xml will be wrong.

If ``True``, aperture settings are extracted from take.xml, while setting
aperture is disabled in gui.

If ``False``, setting aperture is enabled in gui not extracted from take.xml. """

def get_cameras(projectname):
	cameras = ['%02d - Canon 7d' % i for i in range(2,18)]
	cameras.extend(['%02d - Canon 7d II' % i for i in range(21,25)])
	from qshot import api
	cameras2 = api.execute_query(("SELECT camera FROM take where projectname='%s' "
	                              "and camera is not NULL and retired=0 "
	                              "GROUP BY camera") % projectname, as_dict=False)
	cameras = sorted(set(cameras + [c[0] for c in cameras2 if c[0]]))
	return cameras

def get_lenses():
	#lenses = ('14 CM,18 CM,18 LT,20 TM,24 LT,24 CM,28 CM,28 TM,35 CM,35 LT,35 TM,50 CM,50 LT,55 CM,55 LT,55 TM,85 CM,85 LT,'
	#'24 TM, 28 JH, 35 BG, 35 SY, 45 TM, 55 JH, 60 JH, 85 JH').split(',')
	lenses = """
14 CM
18 CM
18 LT
20 TM
24 CM
24 LT
24 TM
24 TS
24 Q
28 CM
28 JH
28 TM
35 CM
35 S11
35 S14
35 S15
35 SY
35 TM
35 Q1
35 Q2
35 Q3
35 Q4
45 TM
50 CM
50 TM
55 CM
55 LT
55 S25
55 S27
55 TM
60 JH
85 CM
85 JH
85 TM
105 TM
135 CM
""".strip().split('\n')
	from qshot import api
	lenses2= api.execute_query(("SELECT lens FROM take where projectname='solan3' "
	                            "and lens is not NULL and retired=0 "
	                            "GROUP BY lens"), as_dict=False)
	lenses3 = set(lenses + [c[0].strip() for c in lenses2 if c[0]])
	import qshot.lib.helpers as h
	return h.natural_sort(lenses3)

##PROJECT_CONFIG = {
##  'hakkebakke_pilot': {
##    'take_padding':  1,
##    'head':      0,
##    'tail':      0,
##    'format_fullres': 'cr2',
##    'format_proxy':  'jpg',
##    'camera':     'Canon EOS 7D',
##    'fps':      24
##  },
##  'solan2': {
##    'take_padding':  1,
##    'head':      10,
##    'tail':      10,
##    'format_fullres': 'cr2',
##    'format_proxy':  'jpg',
##    'camera':     'Canon EOS 7D',
##    'fps':      24
##  }
##}