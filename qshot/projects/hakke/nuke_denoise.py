import os, sys
from qpath import Path
import database_config as qsconfig
import apps.qube as qb
#from qrender.config import priorities


import qshot.loggers as loggers
debug = loggers.register_logger('projects.solan.nuke_denoise').debug


#NUKE = r'C:/Program Files/Nuke6.3v8/Nuke6.3.exe'
NUKE_EXE = r"S:\pipeline\programfiles\applications\Nuke7.0v8\Nuke7.0.exe"
DENOISE_TEMPLATE = r"N:\hakkebakke_pilot\footage\template\hbs_denoise_template.nk"

def qube_submit(source, dest_exr, dest_jpg, framerange, day_night='day',
               nuke_template = DENOISE_TEMPLATE,
               nuke = NUKE_EXE,
               cpus = 5,
               chunksize = 1,
               test = False):
	#for k, v in locals().items():
	#	debug('%s: %s' % (k,v))

	if test:
		dest_exr = dest_exr.replace('_v001', '_test_'+day_night+'_v001')
		dest_jpg = dest_jpg.replace('_v001', '_test_'+day_night+'_v001')
		nuke_template = nuke_template = nuke_template.replace('.nk', '_test.nk')

	Path(dest_exr).parent.mkdir()
	Path(dest_jpg).parent.mkdir()

	try:
		[p.remove() for p in Path(dest_exr).parent.files()]
	except:
		pass
	try:
		[p.remove() for p in Path(dest_jpg).parent.files()]
	except:
		pass

	print '%s\nNUKE_EXE: %s\nNUKE_INPUT: %s\nNUKE_OUTPUT_EXR %s\nNUKE_OUTPUT_JPEG %s\nDAY_NIGHT: %s\nFRAME_RANGE:%s' \
		  % (sys.executable, NUKE_EXE, source, dest_exr, dest_jpg, day_night, framerange)

	name = 'hakke: denoise - %s (nuke, %s)' %\
		(Path(source).stem.split('#')[0][:-1].split('.%')[0],
		 os.environ.get('USER', os.environ.get('USERNAME')))

	writenodes = 'Write_%s_exr,Write_%s_jpeg' % (day_night, day_night)
	framerange_str = '%i-%i' % framerange

	cmd = (r'"%(nuke)s" -t -x -X "%(writenodes)s" '
		   '-- "%(nuke_template)s"  '
		   'QB_FRAME_START,QB_FRAME_END,QB_FRAME_STEP') % locals()

	args = {
		'agenda': qb.genchunks(chunksize, framerange_str),
		'cpus': cpus,
		'name'      : str(name),
		'prototype' : 'cmdrange',
		'priority': 33,
		#'hosts':      'rb04',
		'reservations': 'host.processors=1+,global.nuke=1,global.neatvideo=1',
		'package' : {
		    '_input':         str(source),
		    '_output':        str(dest_exr),
		    'executable':     r'C:\Program Files\Nuke7.0v4\Nuke7.0.exe',
		    'cmdline':        cmd,
		    'simpleCmdType':  'Nuke (cmdline)',
		    'script':         nuke_template,
		    'rangeChunkSize': chunksize,
		    'rangeExecution': 'chunks:%i'%chunksize,
		    'frameCount': 	  (framerange[1]-framerange[0]+1),
		    'range':          framerange_str,
		    'executeNodes':   writenodes,
		    'allNodes_Write': writenodes,
		    'regex_highlights': r'qArnold*|qSubmit*',
		    'regex_outputPaths': r'Writing (.*) took [0-9.\-]+ seconds'
		    },
		'env': {
		    'NUKE_INPUT':       str(source),
		    'NUKE_OUTPUT_EXR':  str(dest_exr),
		    'NUKE_OUTPUT_JPEG': str(dest_jpg),
		    'NUKE_STARTFRAME':  str(framerange[0]),
		    'NUKE_ENDFRAME':    str(framerange[1]),
		    'NUKE_PATH':        NUKE_EXE,
		    'NUKE_EXECUTE_ON_STARTUP': 'set_denoise_framerange'
		}
	}

	jobs = qb.submit(args)
	return jobs

if __name__=='__main__':
	qube_submit('N:/hakkebakke_pilot/footage/q001.0/q001.0_s022.0/output_anim/v001/HBS_022_01_X1.####.exr',
	            'N:/hakkebakke_pilot/footage/q001.0/q001.0_s022.0/output_anim/v002/q001.0_s022.0_t01_X1_v002.####.exr',
	            'N:/hakkebakke_pilot/footage/q001.0/q001.0_s022.0/output_anim/v002/q001.0_s022.0_t01_X1_v002.####.jpeg',
	            (1, 258))