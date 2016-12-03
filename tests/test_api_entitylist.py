import os, time, unittest
from qshot.lib.helpers import assert_raises, run_test

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import qshot.api
from qshot.sql.model_sqlite import Project, Asset, Sequence, Shot, Take, Version

##
##def run():
##	run_test(test_api_Create)
##
##if __name__=='__main__':
##	run()