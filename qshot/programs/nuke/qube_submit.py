import os, sys
import qscripts
from qshot.lib.qpath import Path
from qshot.programs.nuke.main import get_nuke_version
import apps.qube as qb
from qshot.solan.solan_projectpaths import SolanProjectPaths
USERNAME = os.getenv('USER', os.getenv('USERNAME'))

import qconfig.render as qrender_config
import qscripts_config as qsconfig
reload(qsconfig)


#DENOISE_TEMPLATE = "N:/solan/footage/templates/solan_denoise_template.nk"
CPUS = 5

def submit(source, framerange, name='', nuke=None, cpus=5, chunksize=5,
           sapphire=False, neatvideo=False):
	#Path(dest_exr).parent.mkdir()
	#Path(dest_jpg).parent.mkdir()

##	try:
##		[p.remove() for p in Path(dest_exr).parent.files()]
##	except:
##		pass
##	try:
##		[p.remove() for p in Path(dest_jpg).parent.files()]
##	except:
##		pass

##	prinxt '%s\nqscripts.NUKE_PATH: %s\nNUKE_INPUT: %s\nNUKE_OUTPUT_EXR %s\nNUKE_OUTPUT_JPEG %s\nDAY_NIGHT: %s\nFRAME_RANGE:%s' \
##		  % (sys.executable, qscripts.NUKE_PATH, source, dest_exr, dest_jpg, day_night, framerange)

##	name = 'solan: denoise - %s (nuke, %s)' %\
##		(Path(source).stem.split('#')[0][:-1].split('.%')[0],
##		 os.environ.get('USER', os.environ.get('USERNAME')))

	nuke = nuke or get_nuke_version(render=True)

	name = name or Path(source).name
	if ('(nuke, %s)' % USERNAME) not in name:
		name += (' (nuke, %s)' % USERNAME)

	writenodes = 'qWrite_master,qWrite_lowres'
	framerange_str = '%i-%i' % framerange

	cmd = (r'"%(nuke)s" -t -x -X "%(writenodes)s" '
	          '-- "%(source)s"  '
	          'QB_FRAME_START,QB_FRAME_END,QB_FRAME_STEP') % locals()
	cmd = str(cmd)

	reservations = 'host.processors=1+,global.nuke=1'
	groups = 'nuke'
	if neatvideo:
		reservations += ',global.neatvideo=1'
		groups = 'nuke_neatvideo'
	if sapphire:
		reservations += ',global.sapphire=1'
		groups = 'nuke_sapphire'


	args = {
		'agenda':    qb.genchunks(chunksize, framerange_str),
		'cpus':      cpus,
		'name':      str(name),
		'prototype': 'cmdrange',
		'priority':  qrender_config.priorities['nuke'],
		'groups':    groups,
		#'hosts': 'stasjon50',
		'reservations': reservations,
		'package' : {
		    '_input':         str(source),
		    #'_output':        str(dest_exr),
		    'executable':     nuke,
		    'cmdline':        cmd,
		    'simpleCmdType':  'Nuke (cmdline)',
		    'script':         source,
		    'rangeChunkSize': 5,
		    'rangeExecution': 'chunks:5',
		    'frameCount': 	  (framerange[1]-framerange[0]+1),
		    'range':          framerange_str,
		    'executeNodes':   writenodes,
		    'allNodes_Write': writenodes,
		    'regex_highlights': r'qSubmit*|qread*|qnuke*',
		    'regex_outputPaths': r'Writing (.*) took [0-9.\-]+ seconds'
		    },
		'env': {
##		    'NUKE_INPUT':       str(source),
##		    'NUKE_OUTPUT_EXR':  str(dest_exr),
##		    'NUKE_OUTPUT_JPEG': str(dest_jpg),
##		    'NUKE_STARTFRAME':  str(framerange[0]),
##		    'NUKE_ENDFRAME':    str(framerange[1]),
#'NUKE_PATH':        qscripts.NUKE_PATH,
	        'NUKE_PATH': 'S:/pipeline/qscripts/qScripts_jj/qscripts/apps/nuke_pelle2',
	        'NUKE_SKIP_QREAD':  True,
##		    'NUKE_EXECUTE_ON_STARTUP': 'set_denoise_framerange'
		}
	}
	for stupid_qube in (args, args['package']):
		for k, v in stupid_qube.items():
			if isinstance(v, unicode):
				stupid_qube[k] = str(v)

	jobs = qb.submit(args)
	return jobs

##def submit(seqname, shotname, layer, take, version=''):
##	prp = SolanProjectPaths()
##	pth_source = prp.get_layer(seqname, shotname, layer, take, location='grExports')
##	pth_dest = prp.get_layer(seqname, shotname, layer, take, version)
##	pth_dest_jpeg = pth_dest.replace('.exr', '.jpeg').replace('.dpx', '.jpeg')
##	framerange = pth_source.framerange#'%s-%s' % (pth_source.framerange[0], pth_source.framerange[1])
##	pth_source, pth_dest, pth_dest_jpeg = map(str, (pth_source, pth_dest, pth_dest_jpeg))
##
##	import time
##	tm = time.time()
##	jobs = qube_submit(pth_source,
##	                   pth_dest,
##	                   pth_dest_jpeg,
##	                   framerange,
##	                   'day')
##	prinxt '%s\nSubmitted job in %s seconds\n%s' % (('-'*80), round(time.time()-tm, 4), ('-'*80))
##	return jobs[0]


#def submit(seq, shot, layer, take, framerange=None, pth_source='', pth_dest='', pth_dest_jpeg='')

if __name__=='__main__':
	from qshot.solan.solan_projectpaths import SolanProjectPaths

	SEQ, SHOT = ('q002.0', 'q005.0_s001.0')
	args = {'layer': 'animation', 'version': '', 'take':''}

	prp = SolanProjectPaths()
	pth_source = prp.get_layer('q002.0', 'q002.0_s001.0',
		                       layer='animation',
		                       take=1,
		                       location='grExports')
	pth_dest = prp.get_layer('q002.0', 'q002.0_s001.0',
		                     #version = 1,
		                     layer='animation',
		                     take=1)
	pth_dest_jpeg = pth_dest.replace('.exr', '.jpeg').replace('.dpx', '.jpeg')

	import time
	TM = time.time()
	jobs = 10
	for i in range(jobs):
		tm = time.time()
		qube_submit(pth_source, pth_dest, pth_dest_jpeg, pth_source.framerange, 'day')
		print '%s\nSubmit %i in  %s seconds\n%s' % (('-'*80), i, round(time.time()-tm, 4), ('-'*80))
	print 'Submitted all in %s seconds' % round(time.time()-TM, 4)
