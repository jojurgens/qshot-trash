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


DONT_COPY_COLUMNS = ['id','sg','code','project_id', 'projectname', 'retired',
                     'sm_puppet_count',
                     'created_at', 'created_by_id','created_by_str',
                     'updated_at','updated_by_id','updated_by_str']

# todo: still some bugs with Version out etc
# update thumbnail?
def split_shot(project, shot,
               second_shot_startframe=1897,
               second_shot_name='', versions=None, commit=True):
	project = resolve('Project', project)
	shot = resolve('Shot', shot, project)
	if versions:
		if not isinstance(versions, (list,tuple)):
			versions = [versions]
		versions = resolve('Version', versions, project)
	else:
		versions = shot.versions

	if len(versions) > 50:
		raise Exception('Too many versions. Maybe try using database id instead of version name')

	shot_columns = shot.columns(relationships=False)
	version_columns = versions[0].columns(relationships=False)

	# todo: compensate for play_in/play_out?
	new_shot = Shot(code = second_shot_name or shot.code+'-DUPE',
	                assets = shot.assets,
	                sequence = shot.sequence,
	                project = project,
	                cut_in = second_shot_startframe,
	                edit_in = second_shot_startframe,
	                cut_out = shot.cut_out,
	                edit_out = shot.edit_out)
	shot.cut_out = second_shot_startframe - 1
	shot.edit_out = second_shot_startframe - 1

	print new_shot
	for k in ('project','sequence','assets','cut_in','edit_in','cut_duration'):
		try:
			print '    ',k.ljust(20), getattr(new_shot, k)
		except:
			pass

	for code in sorted(shot_columns.keys()):
		column = shot_columns[code]
		if code in DONT_COPY_COLUMNS\
		   or code in ['title','cut_in','edit_in','cut_out','edit_out',
		               'play_in','play_out',
		               'cut_duration']:
			continue
		value = getattr(shot, code)
		if value not in (None, ''):
			print '    ',code.ljust(20), value
			setattr(new_shot, code, value)


	new_versions = []
	for version in versions:
		new_version = Version(version.code + '-duplicate',
		                      shot = new_shot,
		                      project = project)
		new_versions.append(new_version)
##		print new_version

		#print '\nVERSION', version
		for code in sorted(version_columns.keys()):
			column = version_columns[code]
			if code in DONT_COPY_COLUMNS\
			   or code in ('length','shot_id','source_in'):
				continue
			value = getattr(version, code)
			if value not in (None, ''):
				print '    ',code.ljust(20), value
				setattr(new_version, code, value)
		new_version.source_in = second_shot_startframe
		new_version.shot = new_shot
		version.source_out = second_shot_startframe - 1

##		print '    ','source_in'.ljust(20), new_version.source_in
##		print '    ','length'.ljust(20), new_version.length
##		print '    ','shot'.ljust(20), new_version.shot

	versions = versions + new_versions

##	shot.cut_out = second_shot_startframe - 1
##	shot.edit_out = second_shot_startframe - 1
##	version.source_out = second_shot_startframe - 1

##	for new_version in new_versions:
##		new_version.source_in = second_shot_startframe
##		new_version.shot = new_shot

	print '-'*80
	print 'Old shot/versions:'
	print '  '+shot.code+'.cut_in:      ', shot.cut_in
	print '  '+shot.code+'.cut_out:     ', shot.cut_out
	print '  '+shot.code+'.edit_out:    ', shot.edit_out
	print '  '+shot.code+'.cut_duration:', shot.cut_duration
	for v in shot.versions:
		print
		print '  '+v.code+'.source_in: ', v.source_in
		print '  '+v.code+'.source_out:', v.source_out
		print '  '+v.code+'.length:    ', v.source_out - v.source_in + 1

	print '-'*80
	print 'New shot/versions:'
	print '  '+new_shot.code+'.cut_in:      ', new_shot.cut_in
	print '  '+new_shot.code+'.cut_out:     ', new_shot.cut_out
	print '  '+new_shot.code+'.edit_out:    ', new_shot.edit_out
	print '  '+new_shot.code+'.cut_duration:', new_shot.cut_duration
	for v in new_shot.versions:
		print
		print '  '+v.code+'.source_in: ', v.source_in
		print '  '+v.code+'.source_out:', v.source_out
		print '  '+v.code+'.length:    ', v.source_out - v.source_in + 1


	new_shot.add_to_session()
	if commit:
		Shot.commit()

##shots = Shot.find(Shot.projectname=='hakkebakke',
##                  Shot.seqname=='q018.0')
##for s in shots:
##	if '_s' not in s.code:
##		s.code = s.code.replace('_','_s')
##		print s.code
##Shot.commit()

def merge_shots(project, shots, new_shotname, versions=None, commit=True):
	project = resolve('Project', project)
	shots = resolve('Shot', shots, project)
	#if not create_shot:
	#	new_shotname = resolve('Shot', shots, project)

	if versions:
		if not isinstance(versions, (list,tuple)):
			versions = [versions]
		versions = resolve('Version', versions, project)
	else:
		versions = shot.ver2sions

	if len(versions) > 50:
		raise Exception('Too many versions. Maybe try using database id instead of version name')

	shot_columns = shots[0].columns(relationships=False)
	version_columns = versions[0].columns(relationships=False)

	assets, notes = [], []
	for s in shots:
		assets.extend(s.assets)
		notes.extend(s.notes)
	assets = list(set(assets))
	notes = list(set(notes))

	# todo: compensate for play_in/play_out?
	new_shot = Shot(code = new_shotname or shot.code+'-DUPE',
	                assets = assets,
	                sequence = shots[0].sequence,
	                project = project,
	                cut_in = shots[0].cut_in,
	                edit_in = shots[0].edit_in,
	                cut_out = shots[-1].cut_out,
	                edit_out = shots[-1].edit_out)

	print new_shot
	for k in ('project','sequence','assets','cut_in','edit_in','cut_duration'):
		try:
			print '    ',k.ljust(20), getattr(new_shot, k)
		except:
			pass

	new_version = duplicate.duplicate_version(versions[0], new_shot, commit=False)
	new_version.source_in = versions[0].source_in
	new_version.source_out = versions[-1].source_out


	new_shot.add_to_session()
 	if commit:
		Shot.commit()

##if __name__=='__main__':
##	merge_shots('solan3', shots=['q022.3_s077.3','q022.3_s077.7'],
##	           new_shotname = 'q022.3_s077.8',
##	           versions = [62182, 62183])

##if __name__=='__main__':
##	split_shot('solan3', 'q014.0_s019.3',
##	           second_shot_startframe = 54457,
##	           second_shot_name = 'q014.0_s019.5',
##	           versions = [54249])
