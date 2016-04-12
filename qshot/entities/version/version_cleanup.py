import scan_folders4 as scan
from qshot.sql.model import Version

def set_layer(projectname='', step='', versions=None, commit=True):
	from qshot.sql.model import Version
	if not versions:
		versions = Version.find(Version.step==step,
		                        Version.projectname==projectname)

	for v in versions:
		versiondir, code, layer = scan.CODE('odd', 'render', v.shotname, v.path_base)
		if v.layer != layer:
			print 'Change %s %s > %s' % (v, v.layer, layer)
			v.layer = layer
		#print versiondir, code, layer
	if commit:
		versions[0].commit()
	return versions


def set_shotname(projectname='', step='', versions=None, commit=True):
	if not versions:
		versions = Version.find(Version.step==step,
			                    Version.projectname==projectname,
			                    joinedload='shot')
	elif not projectname:
		raise Exception('shotname')

	for v in versions:
		if not v.shotname:
			print 'set shotname',v, v.shot.code
			v.shotname = v.shot.code
		else:
			'shotname ok', v
	if commit:
		Version.commit()
	return versions

if __name__=='__main__':
	set_layer('odd', 'render')