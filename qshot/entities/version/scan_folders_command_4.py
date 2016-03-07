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
import qshot
from qshot.api._base import resolve
import qshot.sql.model as m
import qshot.entities.version.scan_folders4 as scan
import qshot.thumbnail_party as thumbnail_party
#import qshot.cleanup as cleanup
TM = time.time()
DO_SCAN = True
DO_THUMBNAILS = True
REFRESH_THUMBNAIL = False

def PRINT(text):
	print text
	sys.stdout.flush()

def go_baby(projects, steps=None, shotnames=None,
            do_scan=DO_SCAN, do_thumbnails=DO_THUMBNAILS,
            metadata = None):
	tm = time.time()
	found_versions = []
	if do_scan:
		for projectname in projects:
			for step in steps:
				PRINT('\n\n'+('-'*80))
				# dont use resolve; it fires separate queries for each entry
##				shots = resolve('Shot', shotnames, project=project,
##				                joinedload=['versions'])
				shotquery = m.Shot.query(joinedload=['versions','sequence'])\
			                      .filter(m.Shot.projectname==projectname)
				if shotnames:
					shotquery = shotquery.filter(m.Shot.code.in_(shotnames))
				shots = shotquery.all()

				PRINT('Search %s for %s versions in %s' % (projectname, step, ', '.join(shotnames)))
				for shot in shots:
					found_versions.extend(
				        scan.scan_shot(None, shot, step, metadata=metadata))

	if do_thumbnails:
		for project in projects:
			PRINT('\n\nGENERATE THUMBNAILS AND FILMSTRIPS')
			if found_versions:
				thumbnail_party.create_filmstrip(found_versions, print_=True,
				                                 refresh=REFRESH_THUMBNAIL)

	PRINT('FINISHED SCANNING IN %i SECONDS' % (time.time()-tm))



# knutsen comp q005.0_s001.0
# hakkebakke comp q005.0_s001.0


if __name__=='__main__':
##	if 'qshot-2dev' in __file__:
##		try:
##			import qshot.gui.misc as misc
##			misc.wingDebug()
##		except:
##			pass
##	else:
##		qshot.attach_rollbar(swallow_stdout=False)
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
		print 'WARNING: Metadata shouldnt be passed with multiple shots'

	go_baby(projects, steps, shotnames, metadata=metadata)

	print('Did whole thing in %i seconds' % (time.time()-TM))
	print __file__

"""odd layout,block,anim,sim,render,comp,color2d q001.0_s001.0,q001.0_s001.5,q001.0_s002.0,q001.0_s002.5,q001.0_s003.0,q001.0_s004.0,q002.0_s001.0,q002.0_s001.5,q002.0_s002.0,q002.0_s003.0,q002.0_s004.0,q002.0_s005.0,q003.0_s001.0,q003.0_s002.0,q003.0_s003.0,q003.0_s004.0
"""