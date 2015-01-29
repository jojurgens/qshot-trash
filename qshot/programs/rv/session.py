import qshot.config as CONFIG
from qshot import Path
from random import randint

HEADER = 'GTOa (4)'
MATTE = """
rv : RVSession (4)
{{
    matte
    {{
        int show = 1
        float aspect = {aspect}
        float opacity = {opacity}
        float heightVisible = -1
        float[2] centerPoint = [ [ 0 0 ] ]
    }}
}}
"""

##"""
##
##		if 'solan2' in source and 'plate' in source:
##			args['crop'] = '-crop 0 131 2102 1267'
##
##rv [ "\\smfile01\feature\solan2\footage\q019.0\shots\q019.0_s003.0\plate\anim1_t1\v001\q019.0_s003.0_anim1_t1_X1.#.jpeg" -crop 0 131 2102 1267 ] -fps 24 -play
##
##
##"""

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

sourceGroup{i:>06d}_tolinPipeline_0 : RVLinearize (1)
{{
    color
    {{
        int sRGB2linear = 1
    }}
}}

"""

CUT_TEMPLATE = """
sourceGroup{i:>06d}_source : RVFileSource (1)
{{
    media
    {{
        string movie = [ "{source}" "{audio}" ]
    }}

    {hud_bottom_left}
    {hud_bottom_right}

    {cut_in_out}
    group
    {{
        float fps = {fps}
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

sourceGroup{i:>06d}_tolinPipeline_0 : RVLinearize (1)
{{
    color
    {{
        int sRGB2linear = 1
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

##    proxy
##    {
##        int[2] range = [ [ {cut_in} {proxy_cut_out} ] ]
##        int inc = 1
##        int[2] size = [ [ {width} height} ] ]
##    }

# i from 0
# source N:/rulletrappen/footage/q003.0/shots/q003.0_s001.0/output_anim/v001/q003.0_s001.0_anim_v001.%04d.jpg
# audio N:/rulletrappen/editorial/sequences/q003.0/audio/q003.0_v01.wav
# fps
# audio_offset_seconds
# cut_in 1001
# cut_out 1116
# proxy_cut_out + 1

CROP_SHIT = True
def session(cutlist, write=True, path='', options=None, matte=None):
	options = options or {}
	session_cuts = []

	for i, cut in enumerate(cutlist):
		if cut.get('format') == 'movie':
			session_cuts.append(CUT_TEMPLATE__MOVIE.format(i=i, **cut))
		else:
			cut = cut.copy()
			for k in ('audio_offset_seconds', 'audio', 'cut_in', 'cut_out', 'cut_in_out'):
				if k not in cut or cut[k] is None:
					cut[k] = ''

			if cut.get('audio_offset_seconds') in ('',None, '-1',-1):
				cut['audio_offset_seconds'] = 0

			if cut.get('audio') in ('',None, '-1',-1)\
			   or options.get('play_audio') is False:
				cut['audio'] = ''

			if not cut['source']:
				continue

			if 'q064-0_s001-0_anim1-t1_X1' in cut['source']\
			   or 'q064-0_s004-0_Take_anim1-t1' in cut['source']: # knut hack
				cut['source'] = cut['source'].replace('X1','X2')

			if cut.get('rotate') is None:
				cut['rotate'] = 0

			if cut['source'].startswith('\\\\'):
				# session files handle double backward slashes incorrectly
				cut['source'] = str(cut['source'].replace('\\','/'))

			if cut['cut_in'] not in (None,'') and cut['cut_out'] not in (None,''):
				cut['cut_in_out'] = CUT_IN_OUT_TEMPLATE.format(**cut)

			cut['source'] = cut['source'].replace('\\','/')
			cut['source'] = cut['source'].replace('%06d','%05d')
			cut['audio'] = cut['audio'].replace('\\','/')
			cut['hud_bottom_left'] = """
			    hud_bottom_left
			    {{
			        string keys    = "Name,Version,Week"
			        string Name    = "{code}"
			        string Version = "{version_code}"
			        string Step    = "{version_step}"
			        string Date    = "{version_date}"
			        string Length  = "{version_length}"
			        string Week    = "{shoot_weeek}"
			    }}
			    """.format(code = cut['code'],
			               version_code = cut['_version']['code'],
			               version_date = cut['_version']['newest'],
			               version_step = cut['_version']['step'],
			               version_length = cut['_version']['length'],
			               shoot_weeek = cut['_entity'].get('shoot_week', ''))


			tasks = cut['_entity'].get('tasks')
			if tasks:
				tasks = dict((t['step'],t) for t in tasks)
				shoot = tasks.get('shoot')
				if shoot and shoot['usernames']:
					usernames = shoot['usernames'].split(',')
					if len(usernames)==1:
						anim,photo = usernames[0], ''
					else:
						anim,photo = usernames[0], usernames[1]
				else:
					anim,photo = '',''

				cut['hud_bottom_right'] = """
					hud_bottom_right
					{{
					    string keys    = "Anim,Photo,Comp"
					    string Anim    = "{Anim}"
					    string Photo   = "{Photo}"
					    string Comp    = "{Comp}"
					}}
					""".format(Anim  = anim,
					           Photo = photo,
					           Comp  = tasks.get('comp',{}).get('usernames'))
			else:
				cut['hud_bottom_right'] = ''

			cut_text = CUT_TEMPLATE.format(i=i, **cut)
			cut_text = cut_text.replace('" "" ]', '" ]')

			if CROP_SHIT and 'solan2' in cut['source']\
			   and ('resize' in cut['source'] or 'plate' in cut['source']):
				# rv [ "C:\QVISTEN\solan2\footage\q092.0\shots\q092.0_s024.0\plate\anim1_t1\v001\q092.0_s024.0_anim1_t1_X1.#.jpeg"  -crop 0 131 2102 1267  ] -play
				crop = CROP_TEMPLATE.format(i=i, **cut)
				cut_text += crop
			session_cuts.append(cut_text)

	if not path:
		import os, uuid, datetime
		now = datetime.datetime.now()
		tempdirpath = r'S:\pipeline\qube\temp\rv_%s\%s\%s' \
		    % (os.getenv('USER', os.getenv('USERNAME')),
		       now.strftime('%Y-%m-%d'), now.strftime('%H'))

		filename = str(uuid.uuid1()) + '.rv'
		path = '%s/%s' % (tempdirpath, filename)

	sessionfile = Path(path)
	#print sessionfile.str.replace('/','\\')
	header = HEADER
	if not CROP_SHIT:
		try:
			if 'solan2' in cutlist[0]['source']:
				if options.get('matte') not in (None,''):
					if options['matte']  == 'matte_185_66':
						header += MATTE.format(aspect='1.85', opacity='0.66')
					else:
						header += MATTE.format(aspect='1.85', opacity='1')
		except:
			pass

	text = ('%s%s' % (header, '\n'.join(session_cuts)))
	#if CONFIG.IS_DEV:
	#	print text
	sessionfile.write(text)

	return sessionfile

if __name__=='__main__':
	session(cutlist).startfile()