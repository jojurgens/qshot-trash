import os, sys, random
from uuid import uuid4


os.environ['QSHOT_SQLITE'] = 'True'


if __name__=='__main__':
	sys.path.append(r'c:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\tests')

	import _setup_testdata
	_setup_testdata.create_current_user()

import qshot.sql.model as m
import scan_scene
import create_take as crtake
import paths as take_paths
import commands

import create_take_gui as gui
from qshot import Path

SCENEDIR = 'C:/qvisten/kardemommeby/SHOOTING/q666-0_s001-0.dgn'
LAYER = str(uuid4()).replace('-', '')[:15]

def create_sqlite_stuff(projectname, seqname, shotname):
	project = m.Project(projectname,
						technique='Stop Motion',
						status='Active',
						path_root='C:/qvisten/mock/%s' % projectname)
	seq = m.Sequence(seqname, project=project)
	shot = m.Shot(shotname, project=project, sequence=seq)
	project.add_to_session(True)
	return project, seq, shot


ARGS = {
	#'arg1': 'kardemommeby',
	'animator': 'Gromit',
	'aperture': '0.75',
	'camera': '02 - Canon 7d',
	'camera_assistant': 'Bobby Bang',
	#'comment': '\n',
	#'copy_xsheet': False,
	'exposure_num': 1,
	#'hostname': None,
	#'include_audio': None,
	#'iso': '160',
	#'layer': 'main',
	'lens': '14 CM',
	'lighting_camera': 'Benny Bazooka',
	'local_shoot': True,
	#'overwrite': False,
	#'paths': None,
	'require_audio': False,
	#'seqname': 'q666.0',
	#'shotname': 'q666.0_s001.0',
	'shutter': '1/8',
	#'takenum': 1,
##	'paths': {#'_args': 'get_audio=True, shot=None',
##			  #'_cache_accessed': 0,
##			  #'audio_dir': 'N:/kardemommeby/featurekardemommeby/editorial/sequences/q666.0/audio',
##			  #'audio_output_dir': 'N:/kardemommeby/featurekardemommeby/footage/.test/q666.0/audio',
##			  #'backup_dir': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_backup',
##			  #'cached': None,
##			  #'comp_dir': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0/comp',
##			  #'dgn_parent': 'C:/qvisten/kardemommeby/SHOOTING',
##			  #'dont_use_db': False,
##			  #'drive': 'N:/kardemommeby/feature',
##			  #'editorial_dir': 'N:/kardemommeby/featurekardemommeby/editorial/sequences/q666.0/',
##			  #'editorial_root': 'N:/kardemommeby/featurekardemommeby/editorial',
##			  'exposure_dir': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_X1',
##			  #'exposure_dir_x': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_X%i',
##			  #'exposure_name': 'q666-0_s001-0_{layer}-t1_X1',
##			  #'exposure_name_x': 'q666-0_s001-0_{layer}-t1_X%i',
##			  #'exposure_num': 1,LAYER
##			  #'feed_dir': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_feed',
##			  #'footage_dir': 'N:/kardemommeby/featurekardemommeby/footage',
##			  #'frame': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_X1/q666-0_s001-0_{layer}-t1_X1_%04d.%s',
##			  #'frame_feed': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_feed/feed_s001-0_{layer}-t1_X1_%04d.%s',
##			  #'frame_feed_name': 'feed_s001-0_{layer}-t1_X1_%04d.%s',
##			  #'frame_hq': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_feed/hq/q666-0_s001-0_{layer}-t1_X1_%04d.%s',
##			  #'frame_hq_x': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_feed/hq/q666-0_s001-0_{layer}-t1_X%i_%04d.%s',
##			  #'frame_name': 'q666-0_s001-0_{layer}-t1_X1_%04d.%s',
##			  #'frame_name_x': 'q666-0_s001-0_{layer}-t1_X%i_%04d.%s',
##			  #'frame_x': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_X%i/q666-0_s001-0_{layer}-t1_X%i_%04d.%s',
##			  #'get_audio': True,
##			  #'hostname': False,
##			  #'hq_dir': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/q666-0_s001-0_{layer}-t1_feed/hq',
##			  #'layer': '{layer}',
##			  #'local_shoot': True,
##			  #'machine': False,
##			  #'moved': False,
##			  #'output_comp': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0/output_comp/v%03d',
##			  #'output_comp_root': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0/output_comp',
##			  #'plate_dir': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0/plate/{layer}_t1/v001',
##			  #'plate_name': 'q666.0_s001.0_{layer}_t1_X1.%04d.%s',
##			  #'plate_root': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0/plate',
##			  #'project_root': 'N:/kardemommeby/featurekardemommeby',
##			  #'projectname': 'kardemommeby',
##			  'scene_dir': SCENEDIR,
##			  #'scene_name': 'q666-0_s001-0',
##			  #'seq_dir': 'N:/kardemommeby/featurekardemommeby/footage/q666.0',
##			  #'seq_dir_test': 'N:/kardemommeby/featurekardemommeby/footage/.test/q666.0',
##			  #'seqname': 'q666.0',
##			  #'shot': None,
##			  #'shot_dir': 'N:/kardemommeby/featurekardemommeby/footage/q666.0/shots/q666.0_s001.0',
##			  #'shot_shortname': 's001-0',
##			  #'shotname': 'q666.0_s001.0',
##			  'take_dir': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1',
##			  #'take_name': '{layer}-t1',
##			  #'takenum': 1,
##			  #'use_path_cache': True,
##			  'xml': SCENEDIR + '/q666-0_s001-0_Take_{layer}-t1/take.xml',
##			  #'xsheet': 'N:/kardemommeby/featurekardemommeby/footage/.test/q666.0/xsheets/xsheet_q666.0.dgn/xsheet_q666.0_Take_s001-0/take.xml',
##			  #'xsheet_dir': 'N:/kardemommeby/featurekardemommeby/footage/.test/q666.0/xsheets/xsheet_q666.0.dgn/xsheet_q666.0_Take_s001-0',
##			  #'xsheet_root': 'N:/kardemommeby/featurekardemommeby/footage/.test/q666.0/xsheets')
##			  }
}
##for k, v in ARGS['paths'].items():
##	if SCENEDIR in v:
##		ARGS['paths'][k] = Path(v.format(layer=LAYER))


def _mock_create_xsheet():
	orig = crtake.create_xsheet

	def mock(*args, **kwargs):
		orig(*args, **kwargs)
		for i in range(5):
			# Create some fake frames
			commands.create_mock_frame(kwargs['paths'],
									   delete_existing=i==0)
		crtake.create_xsheet = orig
	crtake.create_xsheet = mock

def test_create_take_on_disk(project, seq, shot, layer, takenum, REFACTOR):
	_mock_create_xsheet()
	paths = take_paths.get_paths(shot.projectname, shot.seqname, shot.code,
								 layer, takenum, local_shoot=True)
	args = ARGS.copy()
	args.update({
		'projectname': project.code,
		'seqname': seq.code,
		'shotname': shot.code,
		'layer': layer,
		'takenum': takenum
	})
	take, loc = crtake.create_take_db(project, REFACTOR = REFACTOR, DEBUG=True, **args)

	wrongnesses = []
	for k in args.keys():
		if k not in ('require_audio', 'local_shoot', 'exposure_num'):
			if args[k] != getattr(take, k):
				wrongnesses.append(k)
	if wrongnesses:
		raise AssertionError(', '.join(wrongnesses))

	assert take.length_real==5

	import json
	with open(loc['metafile'], 'r') as f:
		metadata = json.load(f)
	assert metadata['take']['id']
	return take




if __name__=='__main__':
	project, seq, shot = create_sqlite_stuff('kardemommeby', 'q001.0', 'q001.0_s001.0')
	#test_create_take_on_disk(project, seq, shot, 'test', 1, REFACTOR=False)
	test_create_take_on_disk(project, seq, shot, 'test', 2, REFACTOR=True)

	import qshot.gui.main
	qshot.gui.main.main()