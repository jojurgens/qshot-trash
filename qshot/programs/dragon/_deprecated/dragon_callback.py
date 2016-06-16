"""

In Dragonframe, go to the Advanced tab of Preferences and choose this file
for Action Script.

Example script showing input arguments arguments should be obvious:


  * Production
  * Scene
  * Take
  * Action
  * Frame
  * Exposure
  * Exposure Name
  * Image Path

*Action* can be one of the following:

 * **POSITION** is sent whenever Dragonframe moves to a new frame. This is
   probably what you want to use. After shooting frame 10, when Dragonframe is
   ready to capture frame 11, it sends *POSITION 11*.

 * **SHOOT** happens immediately before shooting.

 * **DELETE** happens immediately before deleting.

 * **CC** is capture complete. There is an additional argument, the file name of
   the main downloaded image.

 * **FC** is frame complete. There is an additional argument, the file name of the
   main downloaded image.

 * **TEST** is test shot complete. There is an additional argument, the file name
   of the main downloaded image.

 * **EDIT** means a timeline edit (cut/copy/paste frames) is complete.

 * **CONFORM** means a conform edits is complete.
"""



import os, sys

if __name__=='__main__':
	if sys.argv[4] not in ('CC', 'DELETE', 'EDIT'):
		sys.exit(0)
import subprocess
command = (r'"C:/Python2x/python.exe" "C:\qvisten_pipeline\qshot\qshot\programs\dragon'
           r'\dragon_callback_worker.py" '+' '.join(sys.argv[1:]))
print command
pr = subprocess.Popen(command)
sys.exit(0)

import pprint
import datetime as dt

# ------------------------------------------------------------------------------
# set sys.path
import imp, sys, os
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot import Path
time.sleep(1)
import qshot.loggers as loggers
loggers.start()
logname = loggers.get_logname(__file__)
log = loggers.register_logger(logname)
critical = log.critical
log = log.debug

##class LoggerWriter:
##    def write(self, message):
##        log.debug(20, message)
##sys.stout = LoggerWriter()
##sys.stderr = LoggerWriter()

import qshot.programs.dragon.paths as paths
import qshot.programs.dragon.scan_scene as scan

def handle_things():
	tm = time.time()
	if 1:
		takedata_pprint = paths.resolve_takedata_from_path(sys.argv[-1])
		takedata_pprint = pprint.pformat(takedata_pprint)

		if sys.argv[4] not in ('CC', 'DELETE'):
			log(sys.argv[4] +' ' + ', '.join(sys.argv[1:]))
			sys.exit(0)

		text = ('''\
Production    : {1}
Scene         : {2}
Take          : {3}
Action        : {4}
Frame         : {5}
Exposure      : {6}
Exposure Name : {7}
Image Path    : {8}'''.format(*sys.argv))
		text += '\n\n'+takedata_pprint
		for i, k in enumerate(['Production', 'Scene', 'Take', 'Action', 'Frame',
		                      'Exposure', 'Exposure Name', 'Image Path']):
			log('    sys.arg '+k.ljust(1)+': '+sys.argv[i+1])
			time.sleep(0.002)

		#Path('c:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\shot.txt').write(text)
		#log(text)
		takedir = Path(sys.argv[-1]).parent
		log('Takedir: '+takedir)

		takedata = paths.resolve_takedata_from_path(takedir)
		for k,v in takedata.items():
			log('    %s: %s' % (k,v))
			time.sleep(0.002)

		#log("code: '%s'" % takedata['code'])

		scan.do_take_doodah(takedata)
		log('Handled shit in %s sec' % round(time.time()-tm, 3))
##	except Exception as err:
##		log('ERROR: %s' % err)
##		Path('c:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\shot.txt').write(text)


if __name__=='__main__':
	if sys.argv[4] not in ('CC', 'DELETE'):
		log(sys.argv[4] +' ' + ', '.join(sys.argv[1:]))
		#sys.exit(0)

	critical(' '.join(sys.argv[1:]))
	handle_things()
	#except Exception as err:
	#	critical('%s: %s' % (err.__class__.__name__, str(err)))
