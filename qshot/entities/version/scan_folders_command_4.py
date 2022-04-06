# EVIL CODE. TO BE DEPRECATED
from __future__ import print_function
import sys, time
from qshot.apps.scan_versions import scan_shot

# ------------------------------------------------------------------------------
# set sys.path
if __name__=='__main__':
	import os, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del imp, startup

	import _qshot_bootstrap
	#_qshot_bootstrap.STDOUT_TO_LOGGING = True
	_qshot_bootstrap.setup_logging(level=10,
	                               add_socket_handler=True,
	                               add_stdout_handler=True,
	                               format_template='%(levelname)6s: %(funcName)s: %(message)s')

	import qshot
	if qshot.DEBUGMODE:
		try:
			import qshot.lib.debug as debug
			debug.wing()
		except:
			pass
	##else:
	##	qshot.attach_rollbar(swallow_stdout=False)

# ------------------------------------------------------------------------------
##import qshot.sql.model as m
##import qshot.entities.version.scan_folders4 as scan
##import qshot.thumbnail as thumbnail_party

from qshot import loggers
LOG = loggers.getLogger(__name__)



def main(projects, steps=None, shotnames=None,
            do_scan=True, do_thumbnails=True,
            metadata = None):
	# This is the OLD main() - which is called from
	# c:\qvisten_pipeline\qshot\qshot\entities\version\scan_folders_command_4.py
	# Removing as soon as Qshot has been updated
	import qshot.sql.model as m
	import qshot.thumbnail as thumbnail_party
	TM = time.time()
	DO_SCAN = True
	DO_THUMBNAILS = True
	REFRESH_THUMBNAIL = False

	LOG.important('projects=%s, steps=%s, shotnames=%s' % (projects, steps, shotnames))
	if isinstance(projects, basestring):
		projects = [projects]
	if isinstance(steps, basestring):
		steps = [steps]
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
				        scan_shot(None, shot, step, metadata=metadata))

	if do_thumbnails and found_versions:
		print('thumbnail_party.create_filmstrip2')
		thumbnail_party.create_filmstrip2(found_versions, refresh=False)
		#print('DRA TIL HELVETE')
		#thumbnail_party.refresh_thumbnails('Version', found_versions)
	print('.'*100)
	LOG.important('FINISHED SCANNING IN %i SECONDS' % (time.time()-tm))


if __name__=='__main__':
	print('"' + '"'.join(sys.argv) + '"')
	print('-' * 100)
	args = sys.argv
	print('"' + '" "'.join(sys.argv) + '"')
	print('-' * 100)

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

	steps = steps and steps.split(',')
	shotnames = shots.replace(' ','').split(',')
	if shotnames == ['']:
		shotnames = []

	if metadata and len(shotnames)>1:
		print('WARNING: Metadata shouldnt be passsed with multiple shots')
	for shot in shotnames:
		for step in steps:
			scan_shot(projects, shot, step, metadata=metadata)