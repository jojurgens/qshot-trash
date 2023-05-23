from __future__ import print_function

from . import slatepaths
from . import slatepaths2

def test_slatepaths(module, local_shoot, slate_root=slatepaths2.SLATE_DIR_OSLO):
	pth = module.get_paths('kardemommeby', 'myslate',
						   layer='beauty', takenum=1,
						   local_shoot=local_shoot)

	EXPECT = {
		'backup_dir':     slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_backup',
		'dgn_parent':     slate_root + '',
		'drive':          'N:/',
		'exposure_dir':   slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X1',
		'exposure_dir_x': slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X%i',
		'feed_dir':       slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed',
		'footage_dir':    'N:/kardemommeby/FeaTurE/FooTagE',
		'frame':          slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X1/myslate_beauty-t1_X1_%04d.%s',
		'frame_feed':     slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/feed_myslate_beauty-t1_X1_%04d.%s',
		'frame_hq':       slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq/myslate_beauty-t1_X1_%04d.%s',
		'frame_hq_x':     slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq/myslate_beauty-t1_X%i_%04d.%s',
		'frame_x':        slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X%i/myslate_beauty-t1_X%i_%04d.%s',
		'hq_dir':         slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq',
		'plate_dir':      'N:/kardemommeby/FeaTurE/OutPuT/plate/myslate/myslate_beauty-t1_X%i',
		'project_root':   'N:/kardemommeby/FeaTurE',
		'scene_dir':      slate_root + '/myslate.dgn',
		'take_dir':       slate_root + '/myslate.dgn/myslate_Take_beauty-t1',
		'usd_file':       slate_root + '/myslate.dgn/myslate_Take_beauty-t1/rtshoot/camera.usda',
		'xml':            slate_root + '/myslate.dgn/myslate_Take_beauty-t1/take.xml',

		'exposure_name':   'myslate_beauty-t1_X1',
		'exposure_name_x': 'myslate_beauty-t1_X%i',
		'exposure_num':    1,
		'frame_feed_name': 'feed_myslate_beauty-t1_X1_%04d.%s',
		'frame_name':      'myslate_beauty-t1_X1_%04d.%s',
		'frame_name_x':    'myslate_beauty-t1_X%i_%04d.%s',
		#'hostname':        '',
		'layer':           'beauty',
		'plate_name':      'myslate_beauty_t1_X1.%04d.%s',
		'projectname':     'kardemommeby',
		'scene_name':      'myslate',
		'slate_name':      'myslate',
		#'slatecode':       'myslate',
		'take_name':       'beauty-t1',
		'takenum':         1

	}
	wrongnesses = []
	for k, v in EXPECT.items():
		if pth[k] != v:
			print("%s = %s\n%s   %s\n" % (k, pth[k], ' '*len(k), v))
			wrongnesses.append(k)
	if wrongnesses:
		raise AssertionError('%i wrongnesses' % len(wrongnesses))
	return pth


if __name__=='__main__':
	test_slatepaths(slatepaths, local_shoot=False)
	test_slatepaths(slatepaths2, local_shoot=False)

