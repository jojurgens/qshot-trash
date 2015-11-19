

def assert_nuke_version(quiet=False):
	_debug('')
	projectname = get_projectname()
	nuke_version = qsconfig.nuke.get_version(projectname)
	_debug('nuke version: %s, projectname: %s' % (nuke_version, projectname))

	if 'nuke6' in nuke_version.lower() and 'nuke7' in sys.executable.lower():
		if not quiet:
			_debug('wrong version (6, not 7)')
			nuke.message("This project is supposed to be done in Nuke 6, but you're using Nuke 7.")
		return False

	elif 'nuke7' in nuke_version.lower() and 'nuke6' in sys.executable.lower():
		if not quiet:
			_debug('wrong version (7, not 6)')
			nuke.message("This project is supposed to be done in Nuke 7, but you're using Nuke 6.")
		return False

	_debug('correct version (%s)'%nuke_version.lower())
	return True


# todo: fix pelle/solan hack
def get_nuke_version(render=True):
	return 'S:/pipeline/programfiles/applications/Nuke8.0v6/Nuke8.0.exe'
	'''Get path to Nuke server install - automatically set to Nuke 6 or 7,
     depending on which version of Nuke this is called from
	 '''
	_debug('')
	projectname = get_projectname()
	nuke_version = qsconfig.nuke.get_version(projectname)
	_debug('nuke version: %s, projectname: %s' % (nuke_version, projectname))

	if 'nuke6' in nuke_version.lower() and 'nuke7' in sys.executable.lower():
		_debug('wrong version (6, not 7)')
		ask = nuke.ask("The shot you\'re submitting is supposed to be rendered "
				       "in Nuke 6, but you're using Nuke 7.\nDo you want to use Nuke 7?")
		if ask:
			return (qsconfig.nuke.exe_7, qsconfig.nuke.render_exe_7)[render]
		else:
			return (qsconfig.nuke.exe_6, qsconfig.nuke.render_exe_6)[render]

	elif 'nuke7' in nuke_version.lower() and 'nuke6' in sys.executable.lower():
		_debug('wrong version (7, not 6)')
		ask = nuke.ask("The shot you\'re submitting is supposed to be rendered "
				       "in Nuke 7, but you're using Nuke 6. Do you want to use Nuke 6?")
		if ask:
			return (qsconfig.nuke.exe_6, qsconfig.nuke.render_exe_6)[render]
		else:
			return (qsconfig.nuke.exe_7, qsconfig.nuke.render_exe_7)[render]

	# return default version
	return (qsconfig.nuke.exe, qsconfig.nuke.render_exe)[render]


##def pelle_load_shot():
##	import qshot.programs.nuke.gui.load_shot as gui
##	reload(gui)
##	gui.LoadShotGui()


def get_pelle2_template(projectname='pelle2', seqname='', projectpaths=None):
	if projectname!='pelle2':
		raise ValueError('Only works with pelle2 for now')
	if not projectpaths:
		import qshot.projectpaths.projectpaths as prp
		projectpaths = prp.ProjectPaths(projectname, seqname)

	seqdir = self.projectpaths.get('seqdir', seqname=seqname)
	tpl_file = Path(seqdir+'/shots/templates/pelle2_%s_comp_template.nk' % seqname)
	return tpl_file



def pelle_writeNodeFix():
	projectname, seqname, shotname = qr.get_projectname(), qr.get_seqname(), qr.get_shotname()

	writeNodes = nuke.allNodes('Write')
	if len(writeNodes)!=2:
		nuke.message('Must have exactly 2 writeNodes')
		return
	writeExr, writeJpeg = writeNodes

	writeExr['name'].setValue('qWrite_master')
	writeJpeg['name'].setValue('qWrite_jpeg')

	prpaths = prp.ProjectPaths(projectname, seqname, shotname, step='comp')
	pth = prpaths.get('image_sequence_comp', format='exr')
	writeExr['file'].setValue(pth)
	writeExr['file_type'].setValue('exr')
	writeExr['beforeRender'].setValue("qnuke.create_output_dir('%s')" % pth)

	writeJpeg['file'].setValue(prpaths.get('image_sequence_comp', format='jpeg'))
	writeJpeg['file_type'].setValue('jpeg')
	writeJpeg['_jpeg_quality'].setValue(0.95)
	writeJpeg['beforeRender'].setValue("qnuke.create_output_dir('%s')" % pth)



def is_local_drive(path):
	'''Simply returns True if ``path`` starts with c, d or e. Very very hacky'''
	path = path.lower()
	if len(path)==1:
		return path in ('c', 'd', 'e')
	elif ':' in path:
		return path[0] in ('c', 'd', 'e')
	return False