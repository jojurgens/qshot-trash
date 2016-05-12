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
                'sm_puppet_count', 'sm_puppet',
                'created_at', 'created_by_id','created_by_str',
                'updated_at','updated_by_id','updated_by_str']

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
	#version = shot.versions[0]
	#sequence = shot.sequence
	shot_columns = shot.columns(relationships=False)
	version_columns = versions[0].columns(relationships=False)

	new_shot = Shot(code = second_shot_name or shot.code+'-DUPE',
	                assets = shot.assets,
	                sequence = shot.sequence,
	                project = project,
	                cut_in = second_shot_startframe,
	                edit_in = second_shot_startframe)
	print new_shot
	for k in ('project','sequence','assets','cut_in','edit_in','cut_duration'):
		try:
			print '    ',k.ljust(20), getattr(new_shot, k)
		except:
			pass

	for code in sorted(shot_columns.keys()):
		column = shot_columns[code]
		if code in DONT_COPY_COLUMNS\
		   or code in ['title','cut_in','edit_in',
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
##		print '    ','source_in'.ljust(20), new_version.source_in
##		print '    ','length'.ljust(20), new_version.length
##		print '    ','shot'.ljust(20), new_version.shot

	versions = versions + new_versions

	shot.cut_out = second_shot_startframe - 1
	shot.edit_out = second_shot_startframe - 1
	version.source_out = second_shot_startframe - 1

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

##if __name__=='__main__':
##	split_shot('hakkebakke', 'q014.7_s059.0',
##	           second_shot_startframe = 176,
##	           second_shot_name = 'q014.7_s060.0',
##	           versions = ['q014.7_s059.0_animatic1_v004'])


if __name__=='__main__':
	# FIX: version length
	split_shot('hakkebakke', 'q014.7_s063.0',
	           second_shot_startframe = 716,
	           second_shot_name = 'q014.7_s063.3',
	           versions = ['q014.7_s063.0_animatic1_v004'])
