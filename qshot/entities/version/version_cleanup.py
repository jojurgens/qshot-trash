from __future__ import print_function
import qshot
import scan_folders4 as scan
from qshot.sql.model import Version


def get_versions(projectname, step):
	if projectname:
		query = Version.query(joinedload='shot')\
	                   .filter(Version.projectname==projectname)
	else:
		query = Version.query(joinedload='shot')
		
	if step:
		query = query.filter(Version.step==step)
	return query.all()
	

def set_layer(projectname='', step='', versions=None, commit=True):
	versions = versions or get_versions(projectname, step)

	for v in versions:
		if str(v.layer.lower())=='test':
			continue
		versiondir, code, layer = scan.CODE('odd', v.step, v.shotname, v.path_base)
		if v.layer != layer:
			print('Change %s %s > %s' % (v, v.layer, layer))
			x = v.step, v.shotname, v.path_base
			scan.CODE('odd', *x)
			v.layer = layer
		#print versiondir, code, layer
	if commit:
		versions[0].commit()
	return versions


def set_shotname(projectname='', step='', versions=None, commit=True):
	versions = versions or get_versions(projectname, step)

	for v in versions:
		if v.shotname != v.shot.code:
			print('set shotname',v, v.shot.code)
			v.shotname = v.shot.code
		#else:
		#	'shotname ok', v
	if commit:
		Version.commit()
	return versions

if __name__=='__main__':
	set_layer('odd', 'render')