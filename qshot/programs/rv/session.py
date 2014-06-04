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


def session(cutlist, write=True, path='', options=None):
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


"""
"c:\qvisten_pipeline\programfiles\rv\bin\rv.exe"   "S:\rvio_dani_STASJON57-26594_2014-04-15_14.52.32.rv"



"S:\pipeline\programfiles\rv\rv-win64-x86-3.12.20\bin\rv.exe" S:\pipeline\qube\temp\rvio_jo_STASJON70-14277_2014-05-14_15.31.24.rv

"c:\qvisten_pipeline\programfiles\rv\bin\rv.exe"   "S:\pipeline\qube\temp\rvio_jo_STASJON70-14277_2014-05-14_15.31.24.rv"
"c:\qvisten_pipeline\programfiles\rv\bin\rv.exe"   "C:\qvisten_pipeline\rvio_jo_STASJON70-14277_2014-05-14_15.31.24.rv"

"c:\qvisten_pipeline\programfiles\rv\bin\rv.exe"   "\\qfile01\pipeline\pipeline\qube\temp\rvio_jo_STASJON70-14277_2014-05-14_15.31.24.rv"
"""