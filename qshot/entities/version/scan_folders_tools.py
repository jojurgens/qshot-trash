


##if __name__=='__main__':
##	from qshot.sql.model import Version
##	versions = Version.find(Version.shot_id.in_([25734, 25735, 25729, 25731, 25763, 25730]),
##	                        Version.step=='render')
##	for v in versions:
##		pr int CODE('odd', 'render', v.shotname, v.path_base)

##if __name__=='__main__':
##	versions = Version.find(Version.projectname=='knutsen',
##	                        Version.step=='render')
##	for v in versions:
##		versiondir, code, layer = CODE(v.projectname, v.step, v.code[:13], v.path_base)
##
##		if v.layer != layer:
##			pr int v.shot.code, versiondir.ljust(20), v.layer.ljust(15), '>', layer
##			v.layer = layer
##		if v.code != code:
##			pr int v.shot.code, versiondir.ljust(20), v.code.ljust(15), '>',  code
##			v.code != code
##	Version.commit()


##def CODE2(projectname, step, shotname, path):
##
##	if step=='anim':
##		dirname = Path(path).parent.name
##		code = shotname+'_anim'
##		name = 'v001'
##		if dirname.startswith('v') and all([x.isdigit() for x in dirname[1:]]):
##			code += '_'+dirname
##			name = dirname
##		if all([x.isdigit() for x in dirname]):
##			code += '_v'+dirname
##			name = 'v'+dirname
##		return name, code, 'main'
##
##	if projectname=='rulletrappen':
##		path = Path(path)
##		version, rendername = path.parent.stem, path.stem
##		layer = 'main'
##		if '_' in version:
##			layer = '_'.join(version.split('_')[1:])
##
##		code = '%s_%s_%s' % (shotname, step, version)
##		return version, code, layer





##if __name__=='__main__':
##	from qshot.sql.model import Version
##	versions = Version.find(Version.step=='render',
##	                        Version.projectname=='odd')
##	versions_by_shot = dict((v.shot_id, []) for v in versions)
##	for v in versions:
##		versions_by_shot[v.shot_id].append(v)
####		Version.shot_id==25734,
####	                        #in_([25734, 25735, 25729, 25731, 25763, 25730]),
####	                        Version.step=='render')
##	for shot_id, shotversions in versions_by_shot.items():
##		set_master(shotversions, 'render', commit=False)
##	versions[0].commit()

##if __name__=='__main__':
##	purged_versions = Version.find(Version.projectname=='knutsen',
##	                               Version.master==True,
##	                               Version.status.in_(('purge','purged','omt','missing')),
##	                               Version.step=='render')
##	for v in purged_versions:
##		v.master = False
##	allversions = Version.find(Version.projectname=='knutsen',
##	                           #Version.code.like('q058.0%'),
##	                           #Version.master==False,
##	                           Version.step=='render')
##	versions = {}
##	for v in allversions:
##		versions.setdefault(v.shot_id, [])
##		versions[v.shot_id].append(v)
##	for shot_id, shotversions in versions.items():
##		set_master(shotversions, 'render', False)
##	Version.commit()
# hmmm
"""
q006.0_s007.0
q009.0_s004.0
q012.0_s003.0
q015.5_s002.0
q015.5_s017.0
q006.0_s002.0

q002.5_s029.0 padding
q046.0_x last version no bg
q071.0_s005.0_render_main-amandaPass
"""


##if __name__=='__main__':
##	purged_versions = Version.find(Version.projectname=='knutsen',
##	                               Version.master==True,
##	                               Version.status.in_(('purge','purged','omt','missing')),
##	                               Version.step=='render')
##	for v in purged_versions:
##		v.master = False
##	allversions = Version.find(Version.projectname=='knutsen',
##	                           #Version.code.like('q058.0%'),
##	                           Version.master==False,
##	                           Version.step!='render')
##	versions = {}
##	for v in allversions:
##		versions.setdefault(v.shot_id, [])
##		versions[v.shot_id].append(v)
##	for shot_id, shotversions in versions.items():
##		set_master(shotversions, 'render', False)
##	Version.commit()
##
####	versions = {}
####	for v in allversions:
####		versions.setdefault(v.code, [])
####		versions[v.code].append(v)
####	dupes = [vers for k, vers in versions.items() if len(vers)>1]
####	for v in allversions:
####		versions.setdefault(v.shot_id, [])
####		versions[v.shot_id].append(v)
####	versions