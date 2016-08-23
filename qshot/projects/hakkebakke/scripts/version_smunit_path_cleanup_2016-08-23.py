
import qshot.programs.dragon.paths as takepaths

def beyond_compare(projectname, seqname, shotname, machine):
	if not seqname:
		seqname = shotname.split('_')[0] # qvisten
	local_paths = takepaths.get_paths(projectname, seqname, shotname,
	                                  local_shoot=True, machine=machine)
	servr_paths = takepaths.get_paths(projectname, seqname, shotname)
	local_dir = local_paths['scene_dir']
	servr_dir = servr_paths['scene_dir']
	exe = r"C:\Program Files (x86)\Beyond Compare 4\BComp.exe"
	if not Path(exe).exists():
		exe = r"C:\Program Files\Beyond Compare 4\BComp.exe"
	if not Path(exe).exists():
		raise OSError(exe)
	command = r'"{exe}" "{local_dir}" "{servr_dir}"'.format(**locals())
	subprocess.Popen(command)

if __name__=='__main__':
	from qshot.sql.model import Version
	versions = Version.find(Version.projectname=='hakkebakke',
		                 Version.path_base.like('%smunit%'),
		                 joinedload=['take'])
	for v in versions:
		t = v.take
		servr_paths = takepaths.get_paths(t.projectname,
			                              t.seqname,
			                              t.shotname,
			                              t.layer,
			                              t.takenum)
		if not servr_paths.frame.parent.exists():
			print t.code, t.status, t.moved
		else:
			v.path_base = servr_paths.frame
	Version.commit()
##		print v.path_base
##		print servr_paths.frame
##		print
