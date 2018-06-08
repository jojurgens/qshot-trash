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

	import test_api_asset as t;            run(t)
	import test_api_base as t;             run(t)
	#import test_api_conditions as t;       run(t)
	import test_api_fetch as t;            run(t)
	#import test_api_fetch_LIVE as t;       run(t)
	import test_api_filters as t;          run(t)
	import test_api_note as t;             run(t)
	import test_api_query as t;            run(t)
	import test_api_query_asset as t;      run(t)
	import test_api_task as t;             run(t)
	import test_lib_helpers as t;          run(t)
	import test_qpath as t;                run(t)
	import test_qpath_imseq as t;          run(t)
	import test_sql_model_note as t;       run(t)
	import test_sql_model_query as t;      run(t)
	import test_sql_model_shotgroup as t;  run(t)
	import test_sql_model_validators as t; run(t)
	import test_sql_model__task as t;      run(t)

	if COVERAGE:
		cov.stop()
		cov.html_report(directory=cov_dir,
		                omit=r'C:\qvisten_pipeline\qshot-dev\external*')
		Path(cov_dir, 'index.html').startfile()
