from __future__ import print_function, division
import os, sys, imp, time
from qshot.qsix import range2

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import qshot
from qshot35 import api
from qshot35 import Path

if __name__=='__main__':
	assets = api._fnd('Asset', projectname='kardemommeby')
	shots = assets.shots
	shots.assets

	lines = ['asset	type	seq	shot	frames	seconds	sets']
	print(lines[-1])
	for ass in assets:
		if ass.shots:
			for s in ass.shots:
				sets = ','.join([shot_ass.code for shot_ass in s.assets if shot_ass.type.lower()=='set'])
				lines.append(
					'{ass}	{type}	{seq}	{shot}	{frames}	{seconds:.1f}	{sets}'
					  .format(ass=ass.code, type=ass.type, seq=s.seqname, shot=s.code,
							  frames=s.cut_duration, seconds=s.cut_duration/24, sets=sets))
				print(lines[-1])
	csv = Path('C:/qvisten_pipeline/qshot_dump/kardemomme_assets_shots.csv')
	csv.write('\n'.join(lines))
	csv.parent.startfile()
	
	print('\nSaved csv to '+csv)
	print('This window will self destruct in 5 seconds.\n')
	
	time.sleep(0.3)
	for i in range2(1, 6):
		print(i)
		time.sleep(1)