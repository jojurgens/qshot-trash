HEADER = 'GTOa (4)'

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
    {cut_in_out}
    group
    {{
        float fps = {fps}
        float audioOffset = {audio_offset_seconds}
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

cutlist = [
    {'cut_in': 1001, 'cut_out': 1116, 'audio_offset_seconds': 0,         'source': 'N:/rulletrappen/footage/q003.0/shots/q003.0_s001.0/output_anim/v001/q003.0_s001.0_anim_v001.%04d.jpg', 'audio': 'N:/rulletrappen/editorial/sequences/q003.0/audio/q003.0_v01.wav', 'fps':  24},
    {'cut_in': 1301, 'cut_out': 1379, 'audio_offset_seconds': -4.83333,  'source': 'N:/rulletrappen/footage/q003.0/shots/q003.0_s002.0/output_anim/v001/q003.0_s002.0_anim_v001.%04d.jpg', 'audio': 'N:/rulletrappen/editorial/sequences/q003.0/audio/q003.0_v01.wav', 'fps':  24},
    {'cut_in': 1501, 'cut_out': 1590, 'audio_offset_seconds': -8.125,    'source': 'N:/rulletrappen/footage/q003.0/shots/q003.0_s003.0/output_anim/v001/q003.0_s003.0_anim_v001.%04d.jpg', 'audio': 'N:/rulletrappen/editorial/sequences/q003.0/audio/q003.0_v01.wav', 'fps':  24},
    {'cut_in': 1701, 'cut_out': 1812, 'audio_offset_seconds': -11.875,   'source': 'N:/rulletrappen/footage/q003.0/shots/q003.0_s004.0/output_anim/v001/q003.0_s004.0_anim_v001.%04d.jpg', 'audio': 'N:/rulletrappen/editorial/sequences/q003.0/audio/q003.0_v01.wav', 'fps':  24},
    {'cut_in': 2001, 'cut_out': 2119, 'audio_offset_seconds': -16.5417,  'source': 'N:/rulletrappen/footage/q003.0/shots/q003.0_s005.0/output_anim/v001/q003.0_s005.0_anim_v001.%04d.jpg', 'audio': 'N:/rulletrappen/editorial/sequences/q003.0/audio/q003.0_v01.wav', 'fps':  24},
    {'cut_in': 2301, 'cut_out': 2559, 'audio_offset_seconds': -21.5,     'source': 'N:/rulletrappen/footage/q003.0/shots/q003.0_s006.0/output_anim/v001/q003.0_s006.0_anim_v001.%04d.jpg', 'audio': 'N:/rulletrappen/editorial/sequences/q003.0/audio/q003.0_v01.wav', 'fps':  24}
]


def session(cutlist, write=True, path=''):
	session_cuts = []

	for i, cut in enumerate(cutlist):
		if cut.get('format') == 'movie':
			session_cuts.append(CUT_TEMPLATE__MOVIE.format(i=i, **cut))
		else:
			cut = cut.copy()
			for k in ('audio_offset_seconds', 'audio', 'cut_in', 'cut_out', 'cut_in_out'):
				if k not in cut or cut[k] is None:
					cut[k] = ''

			if cut.get('audio_offset_seconds') in ('',None):
				cut['audio_offset_seconds'] = 0

			if cut.get('audio') in ('',None):
				cut['audio'] = ''

			if not cut['source']:
				continue

			if cut['cut_in'] not in (None,'') and cut['cut_out'] not in (None,''):
				cut['cut_in_out'] = CUT_IN_OUT_TEMPLATE.format(**cut)

			cut['source'] = cut['source'].replace('\\','/')
			cut['source'] = cut['source'].replace('%06d','%05d')
			cut['audio'] = cut['audio'].replace('\\','/')

			cut = CUT_TEMPLATE.format(i=i, **cut)
			cut = cut.replace('" "" ]', '" ]')
			session_cuts.append(cut)

	from qshot import Path
	from random import randint
	if not path:
		#import tempfile
		#path = Path().tempfile(suffix='.rv')
		from socket import gethostname
		import os
		path = r'S:\pipeline\qube\temp\rvio_%s_%s-%s.rv' \
		    % (os.getenv('USER', os.getenv('USERNAME')),
		       gethostname(),
		       randint(10000,99999))
		path = Path(path).append_date(now=True)
	sessionfile = Path(path)
	#print ('%s%s' % (HEADER, '\n'.join(session_cuts)))
	print sessionfile.str.replace('/','\\')
	text = ('%s%s' % (HEADER, '\n'.join(session_cuts)))
	if 'jj' in __file__:
		print text
	sessionfile.write(text)

	return sessionfile

if __name__=='__main__':
	session(cutlist).startfile()