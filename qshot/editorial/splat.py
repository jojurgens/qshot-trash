"""Quick hack for splitting Hakkebakke shots into several shots"""

# -----------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
from qshot.api._base import resolve
from qshot.sql.model import Project, Sequence, Shot, Version, Activity


no_fuck_bang = ['id','sg','code','project_id', 'projectname', 'retired',
                'sm_puppet_count', 'sm_puppet',
                'created_at', 'created_by_id','created_by_str',
                'updated_at','updated_by_id','updated_by_str']

def split_shot(project, shot, start_second=1897):
	Shot.columns(False)
	project = resolve('Project', project)
	shot = resolve('Shot', shot, project)
	versions = shot.versions
	version = shot.versions[0]
	sequence = shot.sequence
	shot_columns = shot.columns(relationships=False)
	version_columns = version.columns(relationships=False)

	new_shot = Shot(code = shot.code+'-DUPE',
	                sequence = sequence,
	                project = project)
	new_shot.add_to_session()

	print '\nShot', new_shot
	for code in sorted(shot_columns.keys()):
		column = shot_columns[code]
		if code in no_fuck_bang:
			continue
		# more when splitting
		if code in ['title']: # edit_in edit_out cut_in cut_out title
			continue
		value = getattr(shot, code)
		if value not in (None, ''):
			print '    ',code.ljust(20), value
			setattr(new_shot, code, value)

	new_version = Version(version.code + '-duplicate',
	                      shot = new_shot,
	                      project = project)
	new_version.add_to_session()

	print '\nVERSION', version
	for code in sorted(version_columns.keys()):
		column = version_columns[code]
		if code in no_fuck_bang:
			continue
		# more when splitting
		if code in 'code length shot_id'.split(' '): #  source_in source_out
			continue
		value = getattr(version, code)
		if value not in (None, ''):
			print '    ',code.ljust(20), value
			setattr(new_version, code, value)

	shot.cut_out = start_second - 1
	shot.edit_out = start_second - 1
	version.source_out = start_second - 1

	new_shot.cut_in = start_second
	new_shot.edit_in = start_second
	new_version.source_in = start_second
	new_version.shot = new_shot

	Shot.commit()

##shots = Shot.find(Shot.projectname=='hakkebakke',
##                  Shot.seqname=='q018.0')
##for s in shots:
##	if '_s' not in s.code:
##		s.code = s.code.replace('_','_s')
##		print s.code
##Shot.commit()

if __name__=='__main__':
	split_shot('hakkebakke', 'q018.0_s033.0', 3497)
