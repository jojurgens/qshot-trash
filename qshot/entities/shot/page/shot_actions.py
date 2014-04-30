#!/usr/bin/python
# -*- coding: utf-8-*-




def open_version_folders(parent, versions):
	if len(versions)>10:
		parent.signal_show_message.emit('warn', 'Too many folders selected',
		                                'Can\'t open more than 10 folders at a time')
		return
	versions = versions[:4]

	for version in versions:
		pth = Path(version['path_root'],
                   version['path_base']).parent
		if pth.exists():
			pth.startfile()

def scan_versions(parent):
	import qshot.gui.misc
	qshot.gui.misc.scan_versions(self.selected)
	parent.signal_show_message.emit('info', 'Searching',
	                                ('Searching for renders. \n'
	                                 'Refresh the shotlist when the command window closes'))



def setup_path_actions(self):
	self.__debug('')
	import qshot.projectpaths.projectpaths as prp

	d = self.first['sourcedata']
	self.projectpaths = prp.ProjectPaths(d['projectname'], d['seqname'], d['code'],
                                         shotdir=d['path_root'])
	self.imseqpaths = prp.GetImageSequence(d['projectname'], d['seqname'], d['code'])

	#if d['projectname']=='pelle2':
	self.addSeparator()
	self.setup_folder_actions()


def open_maya_scene(self, scenefile, this_maya):
	self.__debug('')
	if this_maya:
		import pymel.all as p
		try:
			p.mel.svnSave()
		except:
			p.mel.eval('file -save')
		p.openFile(unicode(scenefile), f=True)
	else:
		cmd = r'"C:\Program Files\Autodesk\Maya2012\bin\maya.exe" "%s"' % scenefile
		print scenefile
		from qshot.lib.qpath import Path
		import subprocess
##		prinxt 'start subprocess'
##		#process = subprocess.Popen(cmd)
##		prinxt 'leave subprocess'
##		prinxt process.communicate()
##		prinxt 'subprocess done'
		Path().tempfile(suffix='.bat').write(cmd).startfile()
##		self.setup_quicktime_actions()
##		if 'maya' in sys.executable:
##			#self.setup_nuke_actions()
##			self.setup_maya_actions()
##		else:
##			#self.setup_maya_actions()
##			self.setup_nuke_actions()

##		else:
##			import qshot.solan.solan_projectpaths as prp
##			projectpaths = prp.SolanProjectPaths(seqname=d['seqname'],
##						                         shotname=shotname)
##
##			compdir = projectpaths.get('compdir')
##			self.make_folder_action('Comp',
##						            lambda x: self.open_dir(compdir, False))
##
##			if d['image_sequence'] and 'comp' in d['image_sequence']: # ugly hack
##				comp_output = d['image_sequence']
##			else:
##				comp_output = projectpaths.get('image_sequence_comp').parent
##
##			self.make_folder_action('Comp output',
##						            lambda x: self.open_dir(comp_output))

def setup_folder_actions(self):
	self.__debug('')
	ff = self.make_folder_action3
	d = self.first['sourcedata']

	shotfolder = d['path_root'] or self.projectpaths.get('shotdir')
	ff(self, 'Open Main Shot Folder', shotfolder, enabled = Path(shotfolder).exists())

	folders_submenu = QtGui.QMenu(self)
	folders_submenu.setTitle('Folders')
	folders_submenu.setIcon(qicons.filetype_folder_open.getQIcon())
	self.addAction(folders_submenu.menuAction())

##		for name, key, path, open_parent in (
##	        ('Anim', 'animdir', None, False),
##	        ('Comp', 'compdir', None, False)):
##			self.make_folder_action2(folders_submenu, name, key, path, open_parent)


	animdir = self.projectpaths.get('animdir')
	ff(folders_submenu, 'Open Anim Folder', animdir, enabled=animdir.exists())

	compdir = self.projectpaths.get('compdir')
	ff(folders_submenu, 'Open Comp Folder', animdir, enabled=compdir.exists())

	get_imseq = self.imseqpaths.get_image_sequence
	cut_in = self.first.sourcedata['cut_in']

	blast_dir = ''#get_imseq(step='block', cut_in=cut_in).parent
	rend_dir  = ''#get_imseq(step='light').parent

	comp_dir  = ''#get_imseq(step='comp')
	if isinstance(comp_dir, list):
		comp_dir = comp_dir[0]
	#comp_dir = comp_dir.parent

	for name, key, path in (
        ('Playblast Output', 'output_anim', blast_dir),
        ('Render Output', 'output_render', rend_dir),
        ('Comp Output ', 'output_comp', comp_dir)):
		#path = path or self.projectpaths.get(key)
		self.make_folder_action2(folders_submenu, name, key, path)

	if CONFIG.debug['show_menu_labels']:
		makeAction(folders_submenu, 'm-98986')


def open_shotdir(shots. projetpaths):
