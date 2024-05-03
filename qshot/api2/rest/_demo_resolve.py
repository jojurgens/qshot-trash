from __future__ import absolute_import
import os
DEBUG = True

os.environ['QSHOT_TESTDB'] = '1'


if __name__=='__main__': # Python 3 can go to Hell
	import pprint, sys
	from qshot.lib.qdebug import format_traceback
	if 'api2' in __file__:
		from qshot.api2.rest import resolve
	else:
		from qshot.api.rest import resolve # api2 ok

	resolve.resolve_path('Project', 'N:/heltsuper/feature/output/cache_anim/q901.0/shots/q901.0_s003.0/main/v001')
##	except Exception as err:
##		fuck = format_traceback(err)
##		fuck
##		fuck = format_traceback(err)