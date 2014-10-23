import sys, time, subprocess, uuid
sys.path.insert(0, r'S:\pipeline\qscripts\qScripts_beta\qscripts')
import apps.qube as qb
sys.path.pop(0)
try:
	from qrender import config as rconfig
except:
	sys.path.append(r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_2')
	from qrender import config as rconfig

def submit_move_job(shotname):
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
		    }
		}
	job_exr = qb.submit(args)
	return job_exr[0]