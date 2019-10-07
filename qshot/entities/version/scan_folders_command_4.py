"""
import sys, time
# ------------------------------------------------------------------------------
# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------
os.environ['QSHOT_LOGGING'] = '1'
import qshot
from qshot.api._base import resolve
import qshot.sql.model as m
import qshot.entities.version.scan_folders4 as scan
import qshot.config as CONFIG
import qshot.thumbnail_party as thumbnail_party

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
LOG = register_logger(_LOGNAME)


import logging
ch = logging.StreamHandler(sys.stdout)
ch.setLevel(logging.INFO)
#formatter = logging.Formatter('%(levelname)s %(funcName)s/%(lineno)d - %(message)s')
formatter = logging.Formatter('%(funcName)s: %(message)s')
ch.setFormatter(formatter)
logging.getLogger().addHandler(ch)


#import qshot.cleanup as cleanup
TM = time.time()
DO_SCAN = True
DO_THUMBNAILS = True
REFRESH_THUMBNAIL = False

def main(projects, steps=None, shotnames=None,
            do_scan=DO_SCAN, do_thumbnails=DO_THUMBNAILS,
            metadata = None):
	LOG.important('projects=%s, steps=%s, shotnames=%s' % (projects, steps, shotnames))
	tm = time.time()
	found_versions = []
	if do_scan:
		for projectname in projects:
			for step in steps:
				LOG.debug('Do step %s' % step)
				print('\n'+('-'*80))

				# Don't use resolve - it fires separate queries for each entry
				shotquery = m.Shot.query(joinedload=['versions','sequence'])\
			        .filter(m.Shot.projectname==projectname)
				if shotnames:
					shotquery = shotquery.filter(m.Shot.code.in_(shotnames))
				shots = shotquery.all()

				for shot in shots:
					LOG.important("Search %s for %s versions in %s"
					              % (projectname, step, ', '.join(shotnames)))

					found_versions.extend(
				        scan.scan_shot(None, shot, step, metadata=metadata))
	if do_thumbnails:
		if found_versions:
			thumbnail_party.create_filmstrip(found_versions, refresh=REFRESH_THUMBNAIL)

	print('.'*100)
	LOG.important('FINISHED SCANNING IN %i SECONDS' % (time.time()-tm))


if __name__=='__main__':
	print '"' + '"'.join(sys.argv) + '"'
	print '-' * 100
	args = sys.argv
	print '"' + '" "'.join(sys.argv) + '"'
	print '-' * 100

	if 'qshot-dev' in __file__:
		try:
			import qshot.lib.debug as debug
			debug.wing()
		except:
			pass
	##else:
	##	qshot.attach_rollbar(swallow_stdout=False)

	tm = time.time()
	metadata = None
	args = sys.argv
	if len(args)==3:
		projects, steps = args[1:3]
		shots = ''
	if len(args)>5:
		projects, steps, shots = args[1:4]
	elif len(args)==5:
		projects, steps, shots, metadata = sys.argv[1:]
		try:
			metadata = eval(metadata)
		except:
			pass
	elif len(args)==4:
		projects, steps, shots = sys.argv[1:]
	elif len(args)==3:
		projects, steps = sys.argv[1:]
		shots = ''
	else:
		raise ValueError('No project specified')

	projects = projects.split(',')
	steps = steps and steps.split(',')
	shotnames = shots.replace(' ','').split(',')
	if shotnames == ['']:
		shotnames = []

	# Hackfix for bug in Qube qshot jobs 2018-02
	if projects==['kutoppen'] and steps==['render'] and len(shotnames)==1:
		steps = ['render','preview']

	if metadata and len(shotnames)>1:
		print 'WARNING: Metadata shouldnt be passsed with multiple shots'

	main(projects, steps, shotnames, metadata=metadata)

	#print('Did whole thing in %i seconds' % (time.time()-TM))
	print __file__
"""

import sys, time
# Ugly ass brute-force hack. Just use Qshot 3

sys.path.insert(0, r'C:\qvisten_pipeline\qshot_testing\qshot-3')
import qshot.entities.version.scan_folders_command_4 as qs3_command

if __name__=='__main__':
	print '"' + '"'.join(sys.argv) + '"'
	print '-' * 100
	args = sys.argv
	print '"' + '" "'.join(sys.argv) + '"'
	print '-' * 100

	tm = time.time()
	metadata = None
	args = sys.argv
	if len(args)==3:
		projects, steps = args[1:3]
		shots = ''
	if len(args)>5:
		projects, steps, shots = args[1:4]
	elif len(args)==5:
		projects, steps, shots, metadata = sys.argv[1:]
		try:
			metadata = eval(metadata)
		except:
			pass
	elif len(args)==4:
		projects, steps, shots = sys.argv[1:]
	elif len(args)==3:
		projects, steps = sys.argv[1:]
		shots = ''
	else:
		raise ValueError('No project specified')

	projects = projects.split(',')
	steps = steps and steps.split(',')
	shotnames = shots.replace(' ','').split(',')
	if shotnames == ['']:
		shotnames = []

	if metadata and len(shotnames)>1:
		print 'WARNING: Metadata shouldnt be passsed with multiple shots'

	qs3_command.main(projects, steps, shotnames, metadata=metadata)