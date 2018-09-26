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

# Qube env vars:
#   QBJOBID....................... 207228
#   QBPGRPID...................... 207228
#   QBSUBID....................... 0
#   QB_ALLOCATIONS................ host.processors=1
#   QB_DIR........................ C:\Program Files\pfx\qube\
#   QB_DOMAIN..................... qube
#   QB_JOBSLOTS................... 1
#   QB_SUPERVISOR................. qb.qvisten.no
##for k in sorted(os.environ.keys()):
##	print k.ljust(30,'.'),os.environ[k]

def PRINT(text):
	print text
	sys.stdout.flush()

def go_baby(projects, steps=None, shotnames=None,
            do_scan=DO_SCAN, do_thumbnails=DO_THUMBNAILS,
            metadata = None):
	LOG.important('projects=%s, steps=%s, shotnames=%s' % (projects, steps, shotnames))
	tm = time.time()
	found_versions = []
	if do_scan:
		for projectname in projects:
			#project = resolve('Project', projectname)
			for step in steps:
				# dont use resolve; it fires separate queries for each entry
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

	PRINT('.'*100)
	PRINT('FINISHED SCANNING IN %i SECONDS' % (time.time()-tm))


def scan_versions_command(entities, steps=None, projectname='', execute=True, debug=False):
	if not projectname:
		if len(set([x['project']['code'] for x in entities])) > 1:
			raise qshot.ArgumentError('entities belong to more than one project')
		projectname = entities[0]['project']['code']

##	if not steps:steps = steps or ['layout', 'block', 'anim', 'sim', 'render', 'comp']
##	if projectname == 'odd' and 'color2d' not in steps:
##		steps.append('color2d')
##	if projectname in ('solan2','hakkebakke'):
##		steps = ['comp']

	args = {'python': qshot.PYTHON,
            'root': qshot.ROOT,
            'projectname': projectname or entities[0]['project']['code'],
            'steps': ','.join(steps),
            'shotnames': ','.join([e['code'] for e in entities])}

	if debug:
		raise DeprecationWarning('esodeodedo')
##		import qshot.entities.version.scan_folders_command_4 as scan
##		scan.go_baby([entities[0]['projectname']],
##	                 steps,
##	                 [e['code'] for e in entities])
	elif execute:
		raise DeprecationWarning('asdas;d80oasyd')
##		command = ''
##		if projectname  in ('solan2','solan3','hakkebakke'):
##			command = ''
##			if 'comp' in steps:
##				command += ('{python} {root}/entities/version/scan_folders_command_4.py '
##				            ' {projectname} {steps} {shotnames}').format(**args)
##			if 'denoise' in steps:
##				command += ('\n{python} {root}/sm/footage/scan_plate_footage.py '
##					       'denoise {projectname} {shotnames} x x').format(**args)
##			if 'cleanup' in steps:
##				command += ('\n{python} {root}/sm/footage/scan_plate_footage.py '
##					       'cleanup {projectname} {shotnames} x x').format(**args)
##		else:
##			command = ('{python} {root}/entities/version/scan_folders_command_4.py '
##			           ' {projectname} {steps} {shotnames}').format(**args)
##
##		if execute:
##			bat = Path().tempfile(suffix='.bat').write(command)
##			print command
##			bat.startfile()
##			if os.getenv('USERNAME',os.getenv('USER')) in ('jo','joju'):
##				clipboard = QtGui.QApplication.clipboard()
##				clipboard.setText(command)
##		return command
	else:
		commands = []

		if projectname  in ('solan2','solan3','hakkebakke'):
##			if 'denoise' in steps:
##				commands.append([qshot.ROOT+'/sm/footage/scan_plate_footage.py',
##			                 'denoise {projectname} {shotnames} x x'.format(**args)])
			if 'denoise' in steps:
				commands.append([qshot.ROOT+'/sm/footage/scan_plate_footage.py',
				                 'denoise',
				                 args['projectname'], args['shotnames'], 'x', 'x'])
			if 'cleanup' in steps:
				commands.append([qshot.ROOT+'/sm/footage/scan_plate_footage.py',
				                 'cleanup',
				                 args['projectname'], args['shotnames'], 'x', 'x'])
			if 'comp' in steps:
				commands.append([qshot.ROOT+'/entities/version/scan_folders_command_4.py',
			                 args['projectname'], 'comp', args['shotnames']])
		else:
			commands.append([qshot.ROOT+'/entities/version/scan_folders_command_4.py',
			                 args['projectname'], args['steps'], args['shotnames']])
		return commands
	print('.'*100)
	LOG.important('FINISHED SCANNING IN %i SECONDS' % (time.time()-tm))

# kutoppen vfx q001.0_s006.0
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
	#else:
	#	qshot.attach_rollbar(swallow_stdout=False)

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

	go_baby(projects, steps, shotnames, metadata=metadata)

	#print('Did whole thing in %i seconds' % (time.time()-TM))
	print __file__