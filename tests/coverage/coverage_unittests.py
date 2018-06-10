import os, sys
from coverage import Coverage
HERE = os

COV_DIR = os.path.dirname(__file__)
ROOT_DIR = os.path.dirname(os.path.dirname(COV_DIR))
OUT_DIR = (COV_DIR+'/unittests')

def main():
	sys.path.append(ROOT_DIR+'/tests')

	import test_api_asset as t;            t.run()
	import test_api_base as t;             t.run()
	#import test_api_conditions as t;       t.run()
	import test_api_fetch as t;            t.run()
	#import test_api_fetch_LIVE as t;       t.run()
	import test_api_filters as t;          t.run()
	import test_api_note as t;             t.run()
	import test_api_query as t;            t.run()
	import test_api_query_relations as t;  t.run()
	import test_api_task as t;             t.run()
	import test_lib_helpers as t;          t.run()
	import test_qpath as t;                t.run()
	import test_qpath_imseq as t;          t.run()
	import test_sql_model_note as t;       t.run()
	import test_sql_model_query as t;      t.run()
	import test_sql_model_shotgroup as t;  t.run()
	import test_sql_model_validators as t; t.run()
	import test_sql_model__task as t;      t.run()

if __name__=='__main__':
	os.chdir(ROOT_DIR)
	sys.path.append(ROOT_DIR)

	if not os.path.exists(OUT_DIR):
		os.mkdir(OUT_DIR)
	cover = Coverage(config_file=COV_DIR+'/coverage.ini')
	cover.start()

	main()

	print 'Writing coverage report. Please wait...'
	cover.stop()
	cover.html_report(directory=OUT_DIR,
                      omit=r'C:\qvisten_pipeline\qshot-dev\external*')
	os.startfile(OUT_DIR + '/index.html')