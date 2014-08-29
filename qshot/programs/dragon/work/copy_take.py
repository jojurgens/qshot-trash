from qshot import Path
import qshot.programs.dragon.paths as drpaths



SOURCE = Path('N:/solan2/footage/q349.8/dragon_audio_test01/xsheet_q349.8.dgn/xsheet_q349.8_Take_s001-0/xsheet_q349.8_s001-0_X1')
DEST   =      'N:/solan2/footage/q349.8/takes/q349-8_s001-0.dgn/q349-8_s001-0_Take_test-t1/q349-8_s001-0_test-t1_X1'


source_data1 = drpaths.resolve_takedata_from_path(DEST)
source_paths1 = drpaths.get_paths(dragon_only=True, **source_data1)

source_data2 = drpaths.resolve_takedata_from_path(source_paths1['exposure_dir'])
source_paths2 = drpaths.get_paths(dragon_only=True, **source_data2)

for k,v in source_data1.items():
	assert source_data2[k] == v
for k,v in source_paths1.items():
	assert source_paths2[k] == v

def dang_doodle_doodle(SOURCE, DEST):
	source_data = drpaths.resolve_takedata_from_path(SOURCE)
	source_paths = drpaths.get_paths(dragon_only=True, **source_data)
	dest_data   = drpaths.resolve_takedata_from_path(DEST)
	dest_paths = drpaths.get_paths(dragon_only=True, **dest_data)

	for f in Path(SOURCE).files(types=('jpg','cr2')):
		path, num, ext = f.splitnum()
		target = dest_paths['frame'] % (int(num),ext[1:])
		f.copy(target)
		print target
dang_doodle_doodle('N:/solan2/footage/q349.8/dragon_audio_test01/xsheet_q349.8.dgn/xsheet_q349.8_Take_s001-0/xsheet_q349.8_s001-0_X1',
                   'N:/solan2/footage/q349.8/takes/q349-8_s001-0.dgn/q349-8_s001-0_Take_test-t1/q349-8_s001-0_test-t1_X1')