# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot
from qshot import Path
import qshot.api as api

def check_cut_duration(projectname):
	shots = api.find('Shot',
	                 [['seqname','is_not', ['q100.0','q200.0','q300.0']]],
	                  project=projectname,
	                  query_name='q::check_cut_duration')
	for s in shots:
		isinstance(s, api.ShotEntity)
		if s.cut_duration != (s.cut_out - s.cut_in + 1):
			print s, s.cut_duration, (s.cut_out - s.cut_in + 1)

def check_shot_version_difference(projectname):
	shots = api.find('Shot',
	                 [['seqname','is_not', ['q100.0','q200.0','q300.0']]],
	                  project=projectname,
	                  query_name='q::check_shot_version_difference')
	shots.fetch_master_versions()

	for s in shots: # s=shots[0]; v=s.version_latest
		v = s.version_latest
		if v.step != 'animatic':
			diff = v.length - s.cut_duration
			if diff > 30:
				print s.code, 'shot/take: %s/%s - diff: %s' % (s.cut_duration, v.length, diff)


if __name__=='__main__':
	check_cut_duration('hakkebakke')
	#check_shot_version_difference('hakkebakke')


"""

q006.0_s001.0 shot/take: 88/150  - diff: 62
q007.0_s010.0 shot/take: 528/605 - diff: 77
q008.7_s064.0 shot/take: 623/666 - diff: 43
q008.3_s030.0 shot/take: 56/95   - diff: 39
q009.0_s009.0 shot/take: 121/182 - diff: 61
q009.7_s066.0 shot/take: 83/151  - diff: 68
q011.7_s049.0 shot/take: 158/220 - diff: 62
q015.0_s011.5 shot/take: 187/272 - diff: 85
q017.0_s015.5 shot/take: 148/222 - diff: 74
q020.4_s034.0 shot/take: 109/162 - diff: 53
q020.4_s110.0 shot/take: 105/151 - diff: 46

q001.0_s035.0 shot/take: 96/130  - diff: 34
q006.0_s029.0 shot/take: 43/75   - diff: 32
q008.0_s015.5 shot/take: 130/164 - diff: 34
q008.3_s026.0 shot/take: 35/67   - diff: 32
q013.0_s029.0 shot/take: 145/178 - diff: 33
"""