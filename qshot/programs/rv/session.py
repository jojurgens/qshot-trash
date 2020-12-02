'''
Simple example: ::

    CUT_TEMPLATE = """
    sourceGroup{i:>06d}_source : RVFileSource (1)
    {{
        media
        {{
            string movie = [ "{source}" ]
        }}

        cut
        {{
            int in = {cut_in}
            int out = {cut_out}
        }}
    }}
    """

    cuts = []
    for i, (source, cut_in, cut_out) in enumerate([
        ('N:/knutsen2/output/render/q003.0/shots/q003.0_s002.0/main-v001/q003.0_s002.0-main-v001-beauty.%04d.png', 2001, 2001),
        ('N:/knutsen2/output/render/q003.0/shots/q003.0_s002.0/main-v002/q003.0_s002.0-main-v002-beauty.%04d.png', 2001, 2001)]):
        cuts.append(CUT_TEMPLATE.format(**locals()))

    print('GTOa (4)\nrv : RVSession (4)\n{}\n\n' + '\n\n'.join(cuts))

'''
import os
from fnmatch import fnmatch
import qshot
from qshot import constants as c
BETA = qshot.__version__.startswith('3')
OVERLAY = True
import qshot.config as CONFIG
from qshot import Path
from random import randint
import qshot.programs.rv
import qshot.programs.rv.overlay as overlay_hud

HEADER = """GTOa (4)
rv : RVSession (4)
{{
    foo
    {{
        string bar = "{fuck}"
    }}

"""
MATTE = """
    matte
    {{
        int show = 1
        float aspect = {aspect}
        float opacity = {opacity}
        float heightVisible = -1
        float[2] centerPoint = [ [ 0 0 ] ]
    }}
"""

##    session
##    {{
##        string viewNode = "defaultSequence"
##        int[2] range = [ [ 1 140 ] ]
##        int[2] region = [ [ 1 140 ] ]
##        float fps = 24
##        int realtime = 1
##        int inc = 1
##        int currentFrame = 1
##        int marks = [ ]
##        int version = 2
##    }}

CUT_TEMPLATE__MOVIE = """
sourceGroup{i:>06d}_source : RVFileSource (1)
{{
    media
    {{
        string movie = [ "{source}" ]
    }}
}}
"""


CUT_TEMPLATE = u"""
sourceGroup{i:>06d}_source : RVFileSource (1)
{{
    media
    {{
        string movie = [ "{source}" "{audio}" ]
    }}"""
if OVERLAY:
	CUT_TEMPLATE += u"""

    {metadata}
    {hud_bottom_left}
    {hud_bottom_right}"""

# float fps = {fps}
CUT_TEMPLATE += u"""
    {cut_in_out}

group
    {{
        float audioOffset = {audio_offset_seconds}
    }}
}}


sourceGroup{i:>06d}_transform2D : RVTransform2D (1)
{{
    transform
    {{
        float rotate = {rotate}
    }}
}}
"""

CUT_IN_OUT_TEMPLATE = '''
    cut
    {{
        int in = {cut_in}
        int out = {cut_out}
    }}
'''

CROP_TEMPLATE = """
sourceGroup{i:>06d}_format : RVFormat (1)
{{
    crop
    {{
        int active = 1
        int xmin = 0
        int ymin = 131
        int xmax = 2102
        int ymax = 1267
    }}
}}
"""

CROP_SHIT = False # use crop instead of matte. Hard coded (I think)

def session(cutlist, write=True, path='', options=None, matte=None, rvio=False):
	for x in cutlist:
		if 'audio_offset_seconds' not in x:
			# Last minute bugfix. Of course this doesnt belong here!
			x['audio_offset_seconds'] = ''
	options = options or {}
	session_cuts = []

	for i, cut in enumerate(cutlist):
		if cut.get('format') == 'movie':
			session_cuts.append(CUT_TEMPLATE__MOVIE.format(i=i, **cut))
		else:
			cut_text = _do_cut(cut, options, i, rvio)

		if cut_text:
			session_cuts.append(cut_text)
		else:
			print 'no cut' # breakpoint 2015-08-05

	path = path or _session_path()

	sessionfile = Path(path)
	#print sessionfile.str.replace('/','\\')
	header = HEADER.format(fuck='oh yeah')

	if (not rvio
	    and (('solan' in cutlist[0]['source'] or 'hakkebakke' in cutlist[0]['source'])
	         and isinstance(options.get('matte'), str)
	         and options['matte'].startswith('matte'))):
		if options['matte']  == 'matte_185_66':
			header += MATTE.format(aspect='1.85', opacity='0.66')
		else:
			header += MATTE.format(aspect='1.85', opacity='1')
	header += '\n}'

	text = ('%s%s' % (header, '\n'.join(session_cuts)))
	#if CONFIG.IS_DEV:
	#	print text
	sessionfile.write(text)

	return sessionfile

def _session_path():
	import os, uuid, datetime
	now = datetime.datetime.now()
	tempdirpath = (qshot.STORAGE + '/rv/rv_%s/%s/%s' \
	               % (os.getenv('USER', os.getenv('USERNAME')),
	                  now.strftime('%Y-%m-%d'), now.strftime('%H')))

	filename = str(uuid.uuid1()) + '.rv'
	path = '%s/%s' % (tempdirpath, filename)
	return path


def last_second_hacks(cut):
	"""Apply changes to cut before we add it to session"""
	if os.getenv('DISABLE_STUPID_HACKS_JO_DID_JUST_BEFORE_THE_HOLIDAYS')=='1':
		return cut
	source = cut['source']
	if qshot._LOCATION=='kristiansand' and 'kardemommeby' in source:
		if 'qshot_import' in source:
			replace = source.lower().replace('n:/kardemommeby/feature/editorial',
											 'G:/My Drive')
			if Path(replace).exists():
				cut['source'] = replace
		elif 'previz' in source.lower():
			replace = source.lower().replace('n:/kardemommeby/feature/output',
											 'G:/My Drive')
			if Path(replace).parent.exists():
				cut['source'] = replace
	return cut


def _do_cut(cut, options, i, rvio=False):
	cut = cut.copy()
	cut = last_second_hacks(cut)

	cut_entity = cut.get('_entity',{})
	# local vars for debugging tracebacks
	_debug_cut_source = cut['source']
	_debug_cut_in_out = (cut.get('cut_in'),  cut.get('cut_out'))
	if cut_entity:
		_debug_entity = [cut_entity.get('entity_type'),
		                 cut_entity.get('code'),cut_entity.get('id')]
		_debug_projectname = cut_entity.get('projectname')

	for k in ('cut_in', 'cut_out', 'cut_in_out'):
		if k not in cut or cut[k] in ('', None, '-1',-1):
			if k != 'cut_in_out':
				qshot.RAISE_HELL(k+' is None')
			cut[k] = 0

	if cut.get('audio_offset_seconds') in ('', None, '-1',-1):
		#qshot.RAISE_HELL('audio_offset_seconds is None')
		cut['audio_offset_seconds'] = 0
##	if not isinstance(cut['audio_offset_frames'], qshot.programs.rv._AudioOffset):
##		qshot.RAISE_HELL('cut.audio_offset_frames should be _AudioOffset')
##	if not isinstance(cut['audio'], qshot.programs.rv._AudioPath):
##		qshot.RAISE_HELL('cut.audio should be _AudioPath')

##		if cut.get('audio') in ('',None, '-1',-1)\
##		   or options.get('play_audio') is False:
##			cut['audio'] = ''

	if not cut['source']:
		return

	if 'q064-0_s001-0_anim1-t1_X1' in cut['source']\
	   or 'q064-0_s004-0_Take_anim1-t1' in cut['source']: # knut hack
		cut['source'] = cut['source'].replace('X1','X2')
		_debug_cut_source3 = cut['source']

	if cut.get('rotate') is None:
		cut['rotate'] = 0

	if cut['source'].startswith('\\\\'):
		# session files handle double backward slashes incorrectly
		cut['source'] = str(cut['source'].replace('\\','/'))
		_debug_cut_source4 = cut['source']

	if cut['cut_in'] not in (None,'') and cut['cut_out'] not in (None,''):
		cut['cut_in_out'] = CUT_IN_OUT_TEMPLATE.format(**cut)

	cut['source'] = cut['source'].replace('\\','/')
	# WHATKINDOFFUCKINGBUGFIXISTHIS
	###cut['source'] = cut['source'].replace('%06d','%05d')
	if options.get('play_audio'): # MovieDrop is missing this
		cut['audio']  = cut['audio'].replace('\\','/')
	else:
		cut['audio']  = ''

	cut['fps'] = options['outfps']

	# -------------------------------------------------------------------------
	# @we093ye30 Playback from alternative server. Deprecated, but keep it
	# in case we need to test something w different servers
	##if options.get(c.RV_FAST) and cut['source'].lower().startswith('n:/sabeltann'):
	##	newpath = cut['source'].replace('N:/', '//qfile02/production/')
	##	#if Path(newpath).parent.exists():
	##	# Suddenly ot issues with \output\render turning into /output/ender
	##	cut['source'] = unicode(newpath).replace('\\','/')
	# -------------------------------------------------------------------------

	if not rvio and not cut.get('entity_type')=='Playlistentry':
		_do_hud(cut, options)
	else:
		cut.update({'metadata': '', 'hud_bottom_left':'', 'hud_bottom_right':''})

	cut_text = CUT_TEMPLATE.format(i=i, **cut)
	cut_text = cut_text.replace('" "" ]', '" ]')

	if ('solan' in cut['source'] or 'hakkebakke' in cut['source'])\
	   and options.get('matte') == 'crop_185':
		crop = CROP_TEMPLATE.format(i=i, **cut)
		cut_text += crop

	return cut_text



def _do_hud(cut, options):
	try:
		huds = overlay_hud.Huds(cut, options)
		cut.update(huds.text)
	except Exception as err:
		huds = overlay_hud.Huds(cut, options)
		cut.update(huds.text)
		cut.update({'metadata': '',
		            'hud_bottom_left':'',
		            'hud_bottom_right':'',
		            'fuckfail': repr(err)})

if __name__=='__main__':
	session(cutlist).startfile()