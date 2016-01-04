import subprocess, os, sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------
from qshot import Path
import qshot.api._base as api
import qshot.sql.model as m
from qshot.api.find import fancyfind
import qshot.programs.dragon.paths as takepaths

"""
DIFF C:/qvisten/solan2/footage/q009.0/shots/q009.0_s013.5/take/q009-0_s013-5.dgn/q009-0_s013-5_Take_clean1-t1/q009-0_s013-5_clean1-t1_X1/q009-0_s013-5_clean1-t1_X1_%04d.%s
     //SMUNIT08/qvisten/solan2/shooting/q009-0_s013-5.dgn/q009-0_s013-5_Take_clean1-t1/q009-0_s013-5_clean1-t1_X1/q009-0_s013-5_clean1-t1_X1_%04d.%s

DIFF C:/qvisten/solan2/footage/q009.0/shots/q009.0_s013.5/take/q009-0_s013-5.dgn/q009-0_s013-5_Take_clean1-t1/q009-0_s013-5_clean1-t1_X1_exr/q009-0_s013-5_clean1-t1_X1_%04d.%s
     //SMUNIT08/qvisten/solan2/shooting/q009-0_s013-5.dgn/q009-0_s013-5_Take_clean1-t1/q009-0_s013-5_clean1-t1_X1_exr/q009-0_s013-5_clean1-t1_X1_%04d.%s

DIFF C:/qvisten/solan2/footage/q017.0/shots/q017.0_s004.0/take/q017-0_s004-0.dgn/q017-0_s004-0_Take_clean1-t1/q017-0_s004-0_clean1-t1_X1_exr/q017-0_s004-0_clean1-t1_X1_%04d.%s
     //SMUNIT06/qvisten/solan2/shooting/q017-0_s004-0.dgn/q017-0_s004-0_Take_clean1-t1/q017-0_s004-0_clean1-t1_X1_exr/q017-0_s004-0_clean1-t1_X1_%04d.%s

DIFF C:/qvisten/solan2/footage/q017.0/shots/q017.0_s004.0/take/q017-0_s004-0.dgn/q017-0_s004-0_Take_clean1-t1/q017-0_s004-0_clean1-t1_X1/q017-0_s004-0_clean1-t1_X1_%04d.%s
     //SMUNIT06/qvisten/solan2/shooting/q017-0_s004-0.dgn/q017-0_s004-0_Take_clean1-t1/q017-0_s004-0_clean1-t1_X1/q017-0_s004-0_clean1-t1_X1_%04d.%s

DIFF C:/qvisten/solan2/footage/q036.0/shots/q036.0_s037.0/take/q036-0_s037-0.dgn/q036-0_s037-0_Take_anim1-t1/q036-0_s037-0_anim1-t1_X1/q036-0_s037-0_anim1-t1_X1_%04d.%s
     //SMUNIT05/qvisten/solan2/shooting/q036-0_s037-0.dgn/q036-0_s037-0_Take_anim1-t1/q036-0_s037-0_anim1-t1_X1/q036-0_s037-0_anim1-t1_X1_%04d.%s

DIFF C:/qvisten/solan2/footage/q036.0/shots/q036.0_s037.0/take/q036-0_s037-0.dgn/q036-0_s037-0_Take_clean1-t1/q036-0_s037-0_clean1-t1_X1/q036-0_s037-0_clean1-t1_X1_%04d.%s
     //SMUNIT05/qvisten/solan2/shooting/q036-0_s037-0.dgn/q036-0_s037-0_Take_clean1-t1/q036-0_s037-0_clean1-t1_X1/q036-0_s037-0_clean1-t1_X1_%04d.%s

"""

COMMIT = True
#
takes = fancyfind('Take', moved=True)#, m.Take.code.like('q002.0_s007.0%'), moved=True)
for take in takes.records:
	if not take.moved:
		take
	for v in take.versions:
		paths = takepaths.get_paths(**take.extract())
		if v.step=='shoot':
			version_path_template = paths['exposure_dir'] + '/' + paths['frame_name']
			filetype = 'cr2'
		else:
			version_path_template = paths['exposure_dir'] + '_exr/' + paths['frame_name']
			filetype = 'exr'

		if Path(version_path_template % (0001, filetype)).exists():
			if v.path_base != version_path_template:
				print 'DIFF', version_path_template
				print '    ', v.path_base
				if COMMIT:
					v.path_base = version_path_template
				print

if COMMIT:
	v.commit()