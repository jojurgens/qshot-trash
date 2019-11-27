import os, sys
from coverage import Coverage
HERE = os

COV_DIR = os.path.dirname(__file__)
ROOT_DIR = os.path.dirname(os.path.dirname(COV_DIR))
OUT_DIR = (COV_DIR+'/unittests')

	
	
if __name__=='__main__':
	os.environ['BACKSLASH_REFACTOR'] = '1'
	from qshot import Path
	
	import coverage
	cov_dir = Path(OUT_DIR, Path(__file__).stem)
	cov_dir.mkdir()
	cov = coverage.coverage()
	cov.start()

	from qshot.lib import qpath
	sys.path.insert(0, os.path.dirname(COV_DIR))
	import test_qpath2
	import test_qpath_both
	import test_projectpaths
	sys.path.pop(0)
	#doctest.testmod(m=qpath, verbose=False)
	
	test_qpath2.run()
	test_qpath_both.run()
	test_projectpaths.run()
	
	cov.stop()
	cov.html_report(directory=cov_dir)
	(cov_dir / '_qvisten_pipeline_qshot-dev_qshot_lib_qpath_qpath_backslash_py.html').startfile()
	