"""
Contains scripts for converting raw frames to exr, using Adobe DNG
Converter and ImageMagick. This is deprecated, as doing the whole thing with
Nuke is more practical, now that Nuke supports raw.
"""


"""
convert <dng-file> -define quantum:format=floating-point -define quantum:polarity=min-is-black -depth 16 -background black -gravity center -filter Lanczos2 -define filter:lobes=3 -define filter:blur=0.75 -filter Gaussian -distort resize 2103 >output.exr>
convert <dng-file> -define quantum:format=floating-point -define quantum:polarity=min-is-black -depth 16 -background black -gravity center -filter Lanczos2 -define filter:lobes=2 -define filter:blur=0.75 -filter Gaussian -distort resize 2103 >output.exr>
"""
from __future__ import print_function
import os, sys, time, subprocess, uuid
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

sys.path.insert(0, r'S:\pipeline\qscripts\qScripts_beta\qscripts')
import apps.qube as qb
sys.path.pop(0)
try:
	from qrender import config as rconfig
except:
	sys.path.append(r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_2')
	from qrender import config as rconfig

import qshot
UUID = str(uuid.uuid1())
CONVERT_FRAME_SCRIPT = qshot.QSHOT_SERVER + "qshot/apps/sm_raw_to_exr/convert_frame.py "
OMIT_HOSTS = 'rb25,Stasjon78,'
HOSTS = 'SM01,SM02,SM03,SM04,SM05,SM06,SMROOM,SMUNIT01,SMUNIT02,SMUNIT03,SMUNIT04,SMUNIT05,SMUNIT06,SMUNIT07,SMUNIT08,SMUNIT09,SMUNIT10,SMUNIT11,SMUNIT12,SMUNIT13,SMUNIT14'


def submit_exr_job(take, frame_path, keep_dng=False):
	range_str = '1-%i' % take['length_real']
	args = {
		    'name': str('solan2: convert '+take['code']),
		    'agenda':    qb.genchunks(1, range_str),
		    'agenda_timeout': 60,
		    'retrysubjob':    5,
		    'retrywork':      5,
		    'cpus':          36,
		    'prototype':     'cmdrange',
		    'priority':      20,
		    'prod_show':     'solan2',
		    'label':         UUID,
		    'hosts':         HOSTS,
	        #'hosts': 'rb25,Stasjon78',
		    'reservations':  'host.processors=1+',
		    'package' : {
		        'cmdline':        str(CONVERT_FRAME_SCRIPT + ' ' + frame_path),
		        'prototype':     'cmdrange',
		        'instances':       36,
		        'priority':        30,
		        'padding':         4,
		        'range':          range_str,
		        'regex_highlights': r'^\b(EXR)',
		        'regex_outputPaths': r'Converting to (.*)'
		        },
		    'env': {
		        'ADOBE_DNG_CONVERTER': 'S:/pipeline/programfiles/graphics/Adobe DNG Converter.exe',
		        'IMAGEMAGICK': 'C:/qvisten_pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1/convert.exe',
		        'LOBES':       '2',
		        'BLUR':        '0.75',
		        'RESIZE':      '2103',
	            'KEEP_DNG':    ['0','1'][keep_dng],
		    }
		}
	job_exr = qb.submit(args)
	return job_exr[0]


def submit_movie(take_name, exr_path, movie_path, dependency=None):
	RVIO_MOV = (r'"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" '
		         r'[ "{exr_path}"  -crop 0 131 2102 1267 ] '
		         r'-outsrgb -outfps 24  -codec "avc1"  -quality 1.0  -outgamma 0.8  '
	             '-rthreads 6 -overlay frameburn .4 1 15 -resize 1280 720 -v '
		         r'-o "{movie_path}"').format(**locals())
	print(RVIO_MOV)

	args = {
		'name': str('solan2: convert '+take_name+' rvio mov'),
		'cpus': 1,
	    'agenda_timeout': 60,
	    'retrysubjob':    5,
	    'retrywork':      5,
		#'groups': 'rvio', # yeah yeah watev
		'prototype': 'cmdline',
		'priority': 25,
		'reservations': 'host.processors=1+,global.rvio=1',
	    'prod_show':     'solan2',
	    'label':         UUID,
	    'hosts':         HOSTS,
	    'package': { 'cmdline': str(RVIO_MOV),
	                 '-v': 1,  # verbose
		            'executable':        'S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe',
		            'rangeExecution':    'individual',
		            'simpleCmdType':     'RV (rvio)',
		            'regex_errors':      rconfig.get_regex_errors('rvio'),
		            'regex_highlights':  rconfig.regex_highlights['rvio'],
		            'regex_outputPaths': rconfig.regex_outputPaths['rvio']
		        }}
	if dependency:
		args['dependency'] =  'link-complete-job-%s' % dependency
	job_mov = qb.submit(args)[0]
	return job_mov


def submmit_jpeg(take_name, exr_path, jpeg_path, dependency=None):

	cmdline = (r'"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" '
	           r'"{exr_path}" '
	           r'-outsrgb -v -o "{jpeg_path}"').format(**locals())
	args = {
		'name': str('solan2: convert '+take_name+' rvio jpg'),
		'cpus': 1,
		#'groups': 'rvio',
		'prototype': 'cmdline',
		'priority': 30,
		'reservations': 'host.processors=1+,global.rvio=1',
	    'prod_show':     'solan2',
	    'label':         UUID,
	    'hosts':         HOSTS,
		'package': {
		            'cmdline': str(cmdline),
		            '-rthreads':  8,
		            '-v': 1,  # verbose
		            '-vv': 1, # very verbose
		            'executable':        'S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe',
		            'rangeExecution':    'individual',
		            'simpleCmdType':     'RV (rvio)',
		            'regex_errors':      rconfig.get_regex_errors('rvio'),
		            'regex_highlights':  rconfig.regex_highlights['rvio'],
		            'regex_outputPaths': rconfig.regex_outputPaths['rvio']
		        }}
	if dependency:
		args['dependency'] =  'link-complete-job-%s' % dependency
	job_mov = qb.submit(args)[0]
	return job_mov

#scan_shot('solan2', 'q009.0_s020.0', 'resize')
def submit_qshot(projectname, shotname, step='resize', *dependencies):
	cmdline = (qshot.QSHOT_SERVER + "qshot/programs/dragon/scan_scene.py "
	           '{projectname} {shotname}').format(**locals())

	args = {
		'name': str('solan2: convert '+shotname+' qshot'),
		'cpus': 1,
	    'agenda_timeout': 60,
	    'retrysubjob':    5,
	    'retrywork':      5,
		'prototype': 'cmdline',
		'priority': 25,
	    'prod_show':     'solan2',
	    'label':         UUID,
	    'hosts':         HOSTS,
		'package': { 'cmdline': str(cmdline),
	                '-v': 1,  # verbose
		            'rangeExecution': 'individual'
		        }}
	if dependencies:
		args['dependency'] = ''
		for dep in dependencies:
			args['dependency'] +=  'link-complete-job-%s,' % dep
	job_mov = qb.submit(args)[0]
	return job_mov

def main(take_id):
	from qshot.sql.model import Take
	from qshot import Path
	import qshot.programs.dragon.paths as take_paths

	take = Take.find_one(Take.id==take_id).extract()
	paths = take_paths.get_paths(**take)
	raw_frame = Path(paths['frame'].replace('%04d', 'QB_FRAME_NUMBER') % 'cr2')
	#raw_frame = Path(raw_frame.replace('C:/qvisten/','N:/'))
	exr_frame = Path(raw_frame.parent.parent, raw_frame.parent.name+'_exr',
	                 raw_frame.stem.replace('QB_FRAME_NUMBER','#.exr'))
	jpeg_frame = Path(raw_frame.parent.parent, raw_frame.parent.name+'_exr',
	                 raw_frame.stem.replace('QB_FRAME_NUMBER','#.jpeg'))
	movie_path = raw_frame.parent.parent.parent + '/' + raw_frame.parent.name+'.mov'

	print(take)
	print(raw_frame)
	print(exr_frame)
	print(jpeg_frame)
	print(movie_path)

	exr_job = submit_exr_job(take, raw_frame)
	mov_job = submit_movie(take['code'], exr_frame, movie_path, exr_job['id'])
	jpg_job = submmit_jpeg(take['code'], exr_frame, jpeg_frame, exr_job['id'])
	qsh_job = submit_qshot(take['projectname'], take['code'], mov_job['id'],jpg_job['id'])

	print('Submitted jobs', exr_job['id'], mov_job['id'], jpg_job['id'], qsh_job['id'])

if __name__=='__main__':
	from qshot.sql.model import Take
	from qshot import Path
	import qshot.programs.dragon.paths as take_paths

	take = Take.find_one(Take.id==sys.argv[1]).extract()
	paths = take_paths.get_paths(**take)
	raw_frame = Path(paths['frame'].replace('%04d', 'QB_FRAME_NUMBER') % 'cr2')
	#raw_frame = Path(raw_frame.replace('C:/qvisten/','N:/'))
	exr_frame = Path(raw_frame.parent.parent, raw_frame.parent.name+'_exr',
	                 raw_frame.stem.replace('QB_FRAME_NUMBER','#.exr'))
	jpeg_frame = Path(raw_frame.parent.parent, raw_frame.parent.name+'_exr',
	                 raw_frame.stem.replace('QB_FRAME_NUMBER','#.jpeg'))
	movie_path = raw_frame.parent.parent.parent + '/' + raw_frame.parent.name+'.mov'

	print(take)
	print(raw_frame)
	print(exr_frame)
	print(jpeg_frame)
	print(movie_path)

	exr_job = submit_exr_job(take, raw_frame)
	mov_job = submit_movie(take['code'], exr_frame, movie_path, exr_job['id'])
	jpg_job = submmit_jpeg(take['code'], exr_frame, jpeg_frame, exr_job['id'])
	qsh_job = submit_qshot(take['projectname'], take['code'], mov_job['id'],jpg_job['id'])

	print('Submitted jobs', exr_job['id'], mov_job['id'], jpg_job['id'], qsh_job['id'])
	time.sleep(1)