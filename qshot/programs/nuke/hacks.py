try:
	import nuke
except:
	import dummy_nuke as nuke

import qread as qr
import qshot.projectpaths as prp
reload(prp)

"""
DeepRead

node = nuke.selectedNodes()[0]
node['q_layer'].value()

"""


def copy_path_from_masterRead_to_other_readNodes():
	readNodes = nuke.allNodes('Read')
	master = [n for n in readNodes if 'master' in n.name().lower()]
	if len(master) == 0:
		nuke.message("One of the readNodes must include the word 'master' in its name")
	if len(master) > 1:
		nuke.message("Only <i>one</i> readNode may have the word master in its name. \nFound "+', '.join([m.name() for m in master]))

	path = master[0]['file'].value()

	for rn in readNodes:
		if 'master' not in rn.name():
			rn['file'].setValue(path)

def helpWindow():
	p = nuke.Panel('HesteHyl')
	p.addMultilineTextInput('Distribute masterRead Path', "Copy file path on readNode whose name contains 'master' to all other readNodes")
	p.addMultilineTextInput('Pelle WriteNode Hack', 'Set default file path on <i>two</i> writeNodes, based on name of Nuke file ')
	ret = p.show()



def assert_nuke_version(quiet=False):
	return True
##	_debug('')
##	projectname = get_projectname()
##	nuke_version = qsconfig.nuke.get_version(projectname)
##	_debug('nuke version: %s, projectname: %s' % (nuke_version, projectname))
##
##	if 'nuke6' in nuke_version.lower() and 'nuke7' in sys.executable.lower():
##		if not quiet:
##			_debug('wrong version (6, not 7)')
##			nuke.message("This project is supposed to be done in Nuke 6, but you're using Nuke 7.")
##		return False
##
##	elif 'nuke7' in nuke_version.lower() and 'nuke6' in sys.executable.lower():
##		if not quiet:
##			_debug('wrong version (7, not 6)')
##			nuke.message("This project is supposed to be done in Nuke 7, but you're using Nuke 6.")
##		return False
##
##	_debug('correct version (%s)'%nuke_version.lower())
##	return True



# todo: fix pelle/solan hack
def get_nuke_version(render=True):
	return 'S:/pipeline/programfiles/applications/Nuke8.0v6/Nuke8.0.exe'
##	'''Get path to Nuke server install - automatically set to Nuke 6 or 7,
##     depending on which version of Nuke this is called from
##	 '''
##	_debug('')
##	projectname = get_projectname()
##	nuke_version = qsconfig.nuke.get_version(projectname)
##	_debug('nuke version: %s, projectname: %s' % (nuke_version, projectname))
##
##	if 'nuke6' in nuke_version.lower() and 'nuke7' in sys.executable.lower():
##		_debug('wrong version (6, not 7)')
##		ask = nuke.ask("The shot you\'re submitting is supposed to be rendered "
##				       "in Nuke 6, but you're using Nuke 7.\nDo you want to use Nuke 7?")
##		if ask:
##			return (qsconfig.nuke.exe_7, qsconfig.nuke.render_exe_7)[render]
##		else:
##			return (qsconfig.nuke.exe_6, qsconfig.nuke.render_exe_6)[render]
##
##	elif 'nuke7' in nuke_version.lower() and 'nuke6' in sys.executable.lower():
##		_debug('wrong version (7, not 6)')
##		ask = nuke.ask("The shot you\'re submitting is supposed to be rendered "
##				       "in Nuke 7, but you're using Nuke 6. Do you want to use Nuke 6?")
##		if ask:
##			return (qsconfig.nuke.exe_6, qsconfig.nuke.render_exe_6)[render]
##		else:
##			return (qsconfig.nuke.exe_7, qsconfig.nuke.render_exe_7)[render]
##
##	# return default version
##	return (qsconfig.nuke.exe, qsconfig.nuke.render_exe)[render]


##def pelle_load_shot():
##	import qshot.programs.nuke.gui.load_shot as gui
##	reload(gui)
##	gui.LoadShotGui()




def get_template(projectname='pelle2', seqname='', projectpaths=None):
	if projectname!='pelle2':
		raise ValueError('Only works with pelle2 for now')
	if not projectpaths:
		import qshot.projectpaths.projectpaths as prp
		projectpaths = prp.ProjectPaths(projectname, seqname)

	seqdir = self.projectpaths.get('seqdir', seqname=seqname)
	tpl_file = Path(seqdir+'/shots/templates/pelle2_%s_comp_template.nk' % seqname)
	return tpl_file

