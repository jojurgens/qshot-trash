import sys, random
from uuid import uuid4
import create_take as crtake
from qshot import Path

SCENEDIR = 'C:/qvisten/kardemommeby/SHOOTING/q666-0_s001-0.dgn'
LAYER = str(uuid4()).replace('-', '')[:15]
ARGS = {
	'animator': u'',
	'aperture': u'0.75',
	'arg1': u'kardemommeby',
	'camera': u'02 - Canon 7d',
	'camera_assistant': u'',
	'comment': u'\n',
	'copy_xsheet': False,
	'exposure_num': 1,
	'hostname': None,
	'include_audio': None,
	'iso': u'160',
	'layer': u'{layer}',
	'lens': u'14 CM',
	'lighting_camera': u'',
	'local_shoot': True,
	'overwrite': False,
	'paths': None,
	'require_audio': False,
	'seqname': u'q666.0',
	'shotname': u'q666.0_s001.0',
	'shutter': u'1/8',
	'takenum': 1,
	'paths': {#'_args': 'get_audio=True, shot=None',
			  #'_cache_accessed': 0,
			  #'audio_dir': 'N:/kardemommeby/featurekardemommeby/editorial/sequences/q666.0/audio',
			  #'audio_output_dir': 'N:/kardemommeby/featurekardemommeby/footage/.test/q666.0/audio',
			  #'backup_dir': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_backup',
			  #'cached': None,
			  #'comp_dir': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0/comp',
			  #'dgn_parent': 'C:/qvisten/kardemommeby/SHOOTING',
			  #'dont_use_db': False,
			  #'drive': 'N:/kardemommeby/feature',
			  #'editorial_dir': 'N:/kardemommeby/featurekardemommeby/editorial/sequences/q666.0/',
			  #'editorial_root': 'N:/kardemommeby/featurekardemommeby/editorial',
			  'exposure_dir': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_X1',
			  #'exposure_dir_x': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_X%i',
			  #'exposure_name': 'q666-0_s001-0_{layer}-t1_X1',
			  #'exposure_name_x': 'q666-0_s001-0_{layer}-t1_X%i',
			  #'exposure_num': 1,LAYER
			  #'feed_dir': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_feed',
			  #'footage_dir': 'N:/kardemommeby/featurekardemommeby/footage',
			  #'frame': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_X1/q666-0_s001-0_{layer}-t1_X1_%04d.%s',
			  #'frame_feed': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_feed/feed_s001-0_{layer}-t1_X1_%04d.%s',
			  #'frame_feed_name': 'feed_s001-0_{layer}-t1_X1_%04d.%s',
			  #'frame_hq': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_feed/hq/q666-0_s001-0_{layer}-t1_X1_%04d.%s',
			  #'frame_hq_x': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_feed/hq/q666-0_s001-0_{layer}-t1_X%i_%04d.%s',
			  #'frame_name': 'q666-0_s001-0_{layer}-t1_X1_%04d.%s',
			  #'frame_name_x': 'q666-0_s001-0_{layer}-t1_X%i_%04d.%s',
			  #'frame_x': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_X%i/q666-0_s001-0_{layer}-t1_X%i_%04d.%s',
			  #'get_audio': True,
			  #'hostname': False,
			  #'hq_dir': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_feed/hq',
			  #'layer': '{layer}',
			  #'local_shoot': True,
			  #'machine': False,
			  #'moved': False,
			  #'output_comp': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0/output_comp/v%03d',
			  #'output_comp_root': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0/output_comp',
			  #'plate_dir': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0/plate/{layer}_t1/v001',
			  #'plate_name': 'q666.0_s001.0_{layer}_t1_X1.%04d.%s',
			  #'plate_root': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0/plate',
			  #'project_root': 'N:/kardemommeby/featurekardemommeby',
			  #'projectname': 'kardemommeby',
			  'scene_dir': SCENEDIR,
			  #'scene_name': 'q666-0_s001-0',
			  #'seq_dir': 'N:/kardemommeby/featurekardemommeby/footage/q666.0',
			  #'seq_dir_test': 'N:/kardemommeby/featurekardemommeby/footage/.test/q666.0',
			  #'seqname': 'q666.0',
			  #'shot': None,
			  #'shot_dir': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0',
			  #'shot_shortname': 's001-0',
			  #'shotname': 'q666.0_s001.0',
			  'take_dir': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1',
			  #'take_name': '{layer}-t1',
			  #'takenum': 1,
			  #'use_path_cache': True,
			  'xml': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/take.xml',
			  #'xsheet': 'N:/kardemommeby/featurekardemommeby/footage/.test/q666.0/xsheets/xsheet_q666.0.dgn/xsheet_q666.0_Take_s001-0/take.xml',
			  #'xsheet_dir': 'N:/kardemommeby/featurekardemommeby/footage/.test/q666.0/xsheets/xsheet_q666.0.dgn/xsheet_q666.0_Take_s001-0',
			  #'xsheet_root': 'N:/kardemommeby/featurekardemommeby/footage/.test/q666.0/xsheets')
			  }
}
for k, v in ARGS['paths'].items():
	if SCENEDIR in v:
		ARGS['paths'][k] = Path(v.format(layer=LAYER))


# Mocks
crtake.create_scene_folder = lambda *x, **xx: x

def write_take_xml(*x, **xx):
	x
crtake.write_take_xml = write_take_xml



crtake.create_take_db(**ARGS)
ARGS['paths']['take_dir'].startfile()