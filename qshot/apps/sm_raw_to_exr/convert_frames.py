"""
convert <dng-file> -define quantum:format=floating-point -define quantum:polarity=min-is-black -depth 16 -background black -gravity center -filter Lanczos2 -define filter:lobes=3 -define filter:blur=0.75 -filter Gaussian -distort resize 2103 >output.exr>
convert <dng-file> -define quantum:format=floating-point -define quantum:polarity=min-is-black -depth 16 -background black -gravity center -filter Lanczos2 -define filter:lobes=2 -define filter:blur=0.75 -filter Gaussian -distort resize 2103 >output.exr>
"""
import sys, time, subprocess
import apps.qube as qb

cmd = "S:/pipeline/qscripts/qshot/qshot_2_2_9/qshot/apps/sm_raw_to_exr/convert_frame.py N:/solan2/footage/q009.0/shots/q009.0_s020.0/take/q009-0_s020-0.dgn/q009-0_s020-0_Take_anim1-t1/q009-0_s020-0_anim1-t1_X1/q009-0_s020-0_anim1-t1_X1_QB_FRAME_NUMBER.cr2"
args = {
		#'agenda':    qb.genchunks(chunksize, framerange_str),
		'cpus':      20,
		'name':      'solan2 resize shit2',
		'prototype': 'cmdrange',
		'priority':  30,
		#'groups':    groups,
		#'hosts': 'stasjon50',
        'omit': 'SM01,SM02,SM03,SM04,SM05,SM06,SMROOM,SMUNIT01,SMUNIT02,SMUNIT03,SMUNIT04,SMUNIT05,SMUNIT06,SMUNIT07,SMUNIT08,SMUNIT09,SMUNIT10,SMUNIT11,SMUNIT12,SMUNIT13,SMUNIT14',
		'reservations': 'host.processors=1+',
		'package' : {
		    'cmdline':        cmd,
		    #'simpleCmdType':  'Nuke (cmdline)',
            'prototype':     'cmdrange',
		    #'script':         source,
		    #'rangeChunkSize': 5,
		    #'rangeExecution': 'chunks:5',
		    #'frameCount': 	  (framerange[1]-framerange[0]+1),
		    'range':          '1-125',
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

job = qb.submit(args)


if __name__=='__main__':
	import os, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

from qshot import Path
import qshot.apps.sm_raw_to_exr.convert_frame as cnv

if __name__=='__main__':
	sourcedir = sys.argv[1]
	# List all raw files in given folder
	files_raw = Path(sourcedir).files(['*.cr2','*.nef'])
	for i, raw in enumerate(files_raw):
		# run raw > dng > exr > jpg on each frame
		cnv.convert_frame(raw.fslash, False)