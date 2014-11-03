import os, sys, time, imp, uuid
sys.path.insert(0, r'S:\pipeline\qscripts\qScripts_beta\qscripts')
import apps.qube as qb
sys.path.pop(0)

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

import qshot.programs.dragon.paths as take_paths
USERNAME = os.getenv('USERNAME',os.getenv('USER'))

def submit_denoise(take):
	paths = take_paths.get_paths(**take)

	range_str = '1-%i' % take['length_real']
	nuke_exe = 'S:/pipeline/programfiles/applications/Nuke8.0v6/Nuke8.0.exe'
	nukefile = 'N:/solan2/footage/templates/solan2_denoise_template_v001.nk'
	output = paths['plate_dir'] / paths['plate_name'][:-3]
	output.parent.mkdir()
	camera = take['camera'] or ''
	if camera:
		camera = ' - camera ' + take['camera'][:2]

	cmd = str((r'"%(nuke_exe)s" -t -x '
	           '-- "%(nukefile)s"  '
	           'QB_FRAME_START,QB_FRAME_END,QB_FRAME_STEP') % locals())
	args = {
		    'name': str('solan2: denoise %s (nuke, %s)%s' % (take['code'],USERNAME, camera)),
		    'agenda':         qb.genchunks(1, range_str),
		    'agenda_timeout': 60,
		    'retrysubjob':     5,
		    'retrywork':       5,
		    'cpus':            5,
		    'prototype':      'cmdrange',
		    'priority':       20,
		    'prod_show':      'solan2',
	        'groups':         'sm',
		    #'label':         UUID,
		    #'hosts':         HOSTS,
	        #'hosts': 'rb25,Stasjon78',
		    'reservations':  'host.processors=1+,global.nuke=1',
		    'package' : {
	            'executable':     nuke_exe,
		        'cmdline':        cmd,
	            'simpleCmdType':  'Nuke (cmdline)',
	            'script':         nukefile,
	            'rangeChunkSize': 10,
	            'rangeExecution': 'chunks:10',
	            'range':          range_str,
	            'allNodes_Write': 'WriteEXR,WriteJPEG'
		        },
		    'env': {
	            'NUKE_EXECUTE_ON_STARTUP': 'solan2_denoise',
		        'NUKE_INPUT':       str(paths['frame'].replace('%s','cr2')),
		        'NUKE_STARTFRAME':  '1',
		        'NUKE_ENDFRAME':    str(take['length_real']),
		        'NUKE_OUTPUT_EXR':  str(output)+'.exr',
		        'NUKE_OUTPUT_JPEG': str(output)+'.jpeg',
	            'NUKE_PATH':       'S:/pipeline/qscripts/qscripts_current/qscripts/apps/nuke',
	            'FOUNDRY_LICENSE_FILE': '\\\\qlicense\\license\\foundry_client.lic',
		    }
		}
	job_exr = qb.submit(args)
	return job_exr[0]


if __name__=='__main__':
	import qshot.api.find as api_find
	#for t in ('q002.0_s004.0_anim1_t1','q009.0_s003.0_anim1_t1','q009.0_s004.0_anim1_t1','q009.0_s007.0_anim1_t1','q009.0_s009.0_anim1_t1',
	#          'q009.0_s010.0_anim1_t1','q009.0_s011.0_anim1_t1','q009.0_s020.0_anim1_t1','q009.0_s020.0_anim1_t1','q009.0_s026.0_anim1_t1'):
	#'q012.0_s002.0_anim1_t1','q016.0_s001.0_anim1_t1','q016.0_s003.0_anim1_t1','q027.0_s020.0_anim1_t1',
	#          'q036.0_s023.0_anim1_t1','q040.0_s006.0_anim1_t1','q042.0_s002.0_anim1_t1', 'q043.0_s001.0_anim1_t1',
##	for t in (
##	          'q043.0_s002.0_anim1_t1','q051.0_s001.0_anim1_t1','q063.0_s002.0_anim1_t1','q092.0_s008.0_anim1_t1',
##	          'q092.0_s013.0_anim1_t1','q092.0_s015.0_anim1_t1','q092.0_s016.0_anim1_t1','q092.0_s023.0_anim1_t1',
##	          'q092.0_s027.0_anim1_t1','q124.0_s002.0_anim1_t1'):
	for t in ('q092.0_s023.0_bg1_t1','q002.0_s004.0_clean1_t1','q009.0_s003.0_clean1_t1','q009.0_s004.0_clean1_t1',
	          'q009.0_s007.0_clean1_t1','q009.0_s009.0_clean1_t1','q009.0_s010.0_clean1_t1','q009.0_s011.0_clean1_t1',
	          'q009.0_s020.0_clean1_t1','q012.0_s002.0_clean1_t1','q016.0_s001.0_clean1_t1','q016.0_s003.0_clean1_t1',
	          'q036.0_s023.0_clean1_t1','q042.0_s002.0_clean1_t1','q043.0_s001.0_clean1_t1','q092.0_s015.0_clean1_t1',
	          'q092.0_s027.0_clean1_t1','q124.0_s002.0_clean1_t1','q043.0_s001.0_fg1_t1','q092.0_s015.0_fg1_t1',
	          'q092.0_s027.0_fg1_t1'
	          ):
		take = api_find.fancyfind('Take',
			                      projectname='solan2',
			                      code=t)
		submit_denoise(take.data[0])