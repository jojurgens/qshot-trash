import sys,os
root = os.path.dirname(__file__)
import test_api_asset

sys.path.insert(0, root)
import test_api_base
import test_api_note
import test_api_query
import test_api_retire

sys.path.insert(0, root)
import test_api_task
#import test_bbb_task
import test_qpath
#import test_sql_model__events
import test_sql_model__shotgroup
import test_sql_model__note
import test_sql_model__task
import qshot.api.query_condition_test as query_condition_test
#import test_sql_model__version
#import _test_api_shot_collection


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
	test_api_asset.run()
	test_api_base.run()
	test_api_note.run()
	test_api_retire.run()
	test_api_task.run()
	#test_bbb_task.run()
	test_qpath.run()
	#test_sql_model__events.run()
	test_sql_model__shotgroup.run()
	test_sql_model__note.run()
	test_sql_model__task.run()
	#test_sql_model__version.run()
	#_test_api_shot_collection.run()
	query_condition_test.run()

	if COVERAGE:
		cov.stop()
		cov.html_report(directory=cov_dir,
		                omit=r'C:\qvisten_pipeline\qshot-dev\external*')
		Path(cov_dir, 'index.html').startfile()
