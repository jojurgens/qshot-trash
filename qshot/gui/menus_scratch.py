from random import randint
from qshot.qt.qthelpers import makeAction
import qshot.qt.icons as qicons
from qshot.lib.qpath import Path

def setup_menu(self):
	projectname, seqname, shotname, rows = self.get_shit_from_main_gui()
	projectpaths, imseqpaths = self.get_projectpaths(projectname, seqname, rows)
	something_selected = len(rows)>0

	if shotname or seqname:
		makeAction(self, (shotname or seqname), enabled=False)

	#if not rows:
	#if projectname:
	self.make_folder_action(self, 'Project', 'project',
                            projectpaths.get('projectdir'),
                            selected_rows=rows, enabled=projectname!='')
	#self.make_folder_action(self, 'Editorial', 'editorial',
	#                        projectpaths.get('editorial'),
	#                        selected_rows=rows, enabled=projectname!='')
	self.make_folder_action(self, 'Footage', 'footage',
                            projectpaths.get('footage'),
                            selected_rows=rows, enabled=projectname!='')
	self.addSeparator()

	# sequence folder - if something selected or self.seqname set
	seqpath, seq_enabled, seq_icon = '', False, ''
	#if seqname:
##		seqpath = projectpaths.get('seqdir')
##		make_folder_action = True
##		seq_icon = (qicons.filetypes.folders.folder_missing,
##		            qicons.filetypes.folders.folder_missing, )

	#self.make_folder_action(self, 'Sequence', 'seq', seqpath,
	#                       selected_rows=rows, enabled=seqname not in (None, ''))
	#def do_doggy2(self, name, path, enabled=True, open_parent=False, **kwargs):

	do_doggy2(self, 'Sequence',
	          projectpaths.get('seqdir', quiet=True),
	          seqname not in (None, ''))


	if projectname != 'solan':
		ppget = projectpaths.get
		for name, path in (
	        ('Anim files', ppget('animdir', quiet=True)),
	        ('Comp files', ppget('compdir', quiet=True)),
		    ('',''),
	        ('Playblast output',ppget('output_anim', quiet=True)),
	        ('Render output',   ppget('output_render', quiet=True)),
	        ('Comp Output',     ppget('output_comp', quiet=True)),
		    ('',''),
	        ('Playblast movies', ppget('movie_shotdir', step='block', quiet=True)),
	        ('Render movies',   ppget('movie_shotdir', step='light', quiet=True)),
	        ('Comp movies',     ppget('movie_shotdir', step='comp', quiet=True))):

			if not name:
				self.addSeparator()
			else:
				if name == 'Anim': # seq based
					#if 'jj' in __file__:
					#	name = '%s (%s)' % (name, path)
					do_doggy2(self, name, path, enabled=seqname not in (None, ''))
				else:
					#name = '%s (%s)' % (name, path)
					do_doggy2(self, name, path, enabled = shotname not in (None, ''))

##			self.make_folder_action(self, name, key, path, open_parent, rows,
##			                        enabled=seqname not in (None, ''))
	else:
##		if shotname:
##			pthx = projectpaths.get('compdir')
##		else:
##			pthx = ''
##		except:
##			pthx = '!'
##
####		args = dict(name='Comp: '+pthx,
####		            key='compdir',
####		            path = None,
####		            open_parent=False,
####		            selected_rows=rows)
##		self.make_folder_action(self, **args)
		#def do_doggy2(self, name, path, enabled=True, open_parent=False, **kwargs):

		do_doggy2(self, 'Comp',
		         projectpaths.get('compdir', quiet=True),
		         enabled = shotname!='')

		#do_doggy(self, 'Comp Output', 'compdir', folders['comp_dir'])

	#if not self.selected_rows:
	#	first_seq = is_same_seq = all([row.item.getValue('seqname')==)

	folders = {}
	if rows:
		get_latest_sucker = imseqpaths.get_latest_sucker
		cut_in = rows[0].sourcedata['cut_in']

		if projectname != 'solan': # if project_technique is CG, whatev
			blast_dir = get_latest_sucker(step='block', cut_in=cut_in)
			rend_dir  = get_latest_sucker(step='light')
			folders['blast_dir'] = blast_dir and blast_dir[0].path or ''
			folders['rend_dir']  = rend_dir  and rend_dir[0].path  or ''
		else:
			folders['blast_dir'], folders['rend_dir'] = '',''

		folders['comp_dir']  = get_latest_sucker(step='comp')
		if isinstance(folders['comp_dir'], list):
			folders['comp_dir'] = folders['comp_dir'][0]
		folders['comp_dir'] = folders['comp_dir'].parent
	else:
		folders['comp_dir'] = ''

	enabled = True
	icon = qicons.filetypes.folders.folder_open

	if projectname != 'solan':
		1
##		for name, key, path in (
##	        ('Playblast Output', 'output_anim', folders.get('blast_dir')),
##	        ('Render Outout', 'output_render',  folders.get('rend_dir')),
##	        ('Comp Output', 'output_comp',     folders.get('comp_dir'))):
##			#path = path or self.projectpaths.get(key)
##			self.make_folder_action(self, name, key, path, -1, rows)
	else:
		do_doggy(self, 'Comp Output', 'x',
		         folders['comp_dir'],
		         enabled=shotname!='')
		do_doggy(self, 'Plate', 'x', projectpaths.get('platedir', quiet=True))

##	if projectname == 'solan':
##		self.addSeparator()
##		grExports = r'\\rendermanager\feature\solan_askim_backup\grExports\vfx\solan\footage'
##		if seqname:
##			grExports += '\%s\shots' % seqname
##
##		if len(rows)==1:
##			shotname = rows[0].item.getValue('shotname')
##			grExports += '\%s\plate' % shotname
##
##		grExports_askim = grExports.replace(
##	        r'\\rendermanager\feature\solan_askim_backup\grExports\vfx\solan\footage',
##	        r'\\10.0.0.1\srv\grExports\vfx\solan\footage')
##
##		makeAction(self, 'grExports',
##	                   callback = lambda: self.open_dir(grExports, False),
##	                   icon = qicons.filetype_folder_open)
##		makeAction(self, 'grExports Askim',
##	                   callback = lambda: self.open_dir(grExports_askim, False),
##	                   icon = qicons.filetype_folder_open)
##


def do_doggy(self, name, key, path, enabled=True, **kwargs):
	icon = qicons.filetypes.folders.folder_open
	if enabled and path:
		try:
			exists = not path.missing
		except:
			import os
			exists = os.path.exists(path)
		if not exists:
			icon = qicons.filetypes.folders.folder_missing

	else:
		enabled = False

	self.make_folder_action(self,
	                        name,
                            key,
                            icon = icon,
                            path = path,
                            enabled = enabled,
	                        **kwargs)

def do_doggy2(self, name, path, enabled=True, open_parent=False, **kwargs):
	icon = qicons.filetypes.folders.folder_open
	if enabled and path:
		try:
			exists = not path.missing
		except:
			import os
			exists = os.path.exists(path)
		if not exists:
			icon = qicons.filetypes.folders.folder_missing

	else:
		enabled = False

	makeAction(self, name,
	           lambda: self.open_dir(path, open_parent),
	           icon = icon,
	           enabled = enabled)