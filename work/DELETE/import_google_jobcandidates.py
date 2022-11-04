"""
Helper script that runs `qshot.entities.candidate.scripts.import_candidates`
using the Qvisten Python version that contains Pandas, etc
"""

if __name__=='__main__':
	import os,sys,imp;
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

	import qshot.entities.candidate.scripts.import_candidates as impcand
	pyfile = impcand.__file__.replace('.pyc','.py')
	os.system(r'"C:\qvisten_pipeline\Miniconda64\python.exe" '+pyfile)