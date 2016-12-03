import sys,os
root = os.path.dirname(__file__)
import test_api_asset

sys.path.insert(0, root)

def run(module):
	module.run()

COVERAGE = 1
if __name__=='__main__':
	if COVERAGE:
		import coverage
		from qshot import Path
		cov_dir = Path(__file__).parent / 'coverage'
		cov_dir.mkdir()
		cov_dir = str(cov_dir)
		cov = coverage.coverage()
		cov.start()

	import test_api as m;                  run(m)
	import test_api_asset as m;            run(m)
	import test_api_base as m;             run(m)
	import test_api_conditions as m;       run(m)
	#import test_api_entitylist as m;       run(m)
	import test_api_fetch as m;            run(m)
	import test_api_note as m;             run(m)
	import test_api_query as m;            run(m)
	import test_api_task as m;             run(m)
	import test_lib_helpers as m;          run(m)
	#import test_linked_task_grouping as m; run(m)
	import test_qpath as m;                run(m)
	import test_qpath_imseq as m;          run(m)
	import test_sql_model__note as m;      run(m)
	import test_sql_model__query as m;     run(m)
	import test_sql_model__shotgroup as m; run(m)
	import test_sql_model__task as m;      run(m)

	if COVERAGE:
		cov.stop()
		cov.html_report(directory=cov_dir,
		                omit=r'C:\qvisten_pipeline\qshot-dev\external*')
		Path(cov_dir, 'index.html').startfile()
