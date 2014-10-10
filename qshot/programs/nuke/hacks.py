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

def is_local_drive(path):
	'''Simply returns True if ``path`` starts with c, d or e. Very very hacky'''
	path = path.lower()
	if len(path)==1:
		return path in ('c', 'd', 'e')
	elif ':' in path:
		return path[0] in ('c', 'd', 'e')
	return False