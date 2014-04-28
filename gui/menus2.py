import os, sys
import time
from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qu
QtCore, QtGui = Qc, Qu

import qshot.qt.icons as qicons
from qshot.qt.qthelpers import makeAction
from qshot.qgrid.menus import BaseMenu
import qshot.loggers
import qshot.config as CONFIG
import qshot.projectpaths.projectpaths as prp

PATHACTIONS = False

class PlaybackOptionsMenu(QtGui.QMenu):
	set_playback_option = QtCore.pyqtSignal(str, str)
	load_vfxdesktop = QtCore.pyqtSignal(bool)

	def __init__(self, parent, global_config, exclude=None):
		super(PlaybackOptionsMenu, self).__init__(parent)
		#self.setTearOffEnabled(True)
		self.global_config = global_config
		self.exclude = exclude or []

	def showEvent(self, *args):
		[self.removeAction(ac) for ac in self.actions()]
		self.setup_menu()

	def setup_menu(self):

		self.load_vfxdesktop_all = \
		    makeAction(self, 'Load All in VfxDesktop',
		               lambda x: self.load_vfxdesktop.emit(False))

		self.load_vfxdesktop_selected = \
		    makeAction(self, 'Load Selected in VfxDesktop',
		               lambda x: self.load_vfxdesktop.emit(True))
		self.addSeparator()


		settings = self.global_config['playback']

		if 'play_audio' in self.exclude:
			self.play_audio = None
		else:
			self.play_audio = makeAction(self, 'Play Audio',
			                             lambda x: self.set_playback_option.emit(
			                                 'play_audio', str(not settings['play_audio'])),
			                             checkable=True,
			                             checked = settings['play_audio'])
			self.addSeparator()

		if 'play_format' in self.exclude:
			self.play_full, self.play_proxy = None, None
		else:
			self.play_full = makeAction(self, 'Play Fullres (dpx/exr)',
			                            lambda x: self.set_playback_option.emit(
			                                'playback_format', 'fullres'),
			                            checkable=True,
			                            checked = settings['playback_format']!='proxy')
			self.play_proxy = makeAction(self, 'Play Proxy (png/jpeg)',
				                        lambda x: self.set_playback_option.emit(
				                            'playback_format', 'proxy'),
				                        checkable=True,
				                        checked = settings['playback_format'] == 'proxy')
			actionGroup = QtGui.QActionGroup(self)
			actionGroup.addAction(self.play_full)
			actionGroup.addAction(self.play_proxy)
			actionGroup.setExclusive(True)
			self.addSeparator()



		#makeAction(self, 'Playback default:', enabled=False)
		rvpush = self.global_config['playback'].get('rvpush_operation', 'set')
		c = makeAction(self, 'Replace current (r)',   lambda x: self.set_option('rvpush_operation', 'set'),  checkable=True, checked=rvpush=='set')
		b = makeAction(self, 'Merge with current (m)',lambda x: self.set_option('rvpush_operation', 'merge'),checkable=True, checked=rvpush=='merge')
		a = makeAction(self, 'Launch new player (n)', lambda x: self.set_option('rvpush_operation', 'new'),  checkable=True, checked=rvpush=='new')

		actionGroup = QtGui.QActionGroup(self)
		actionGroup.addAction(a)
		actionGroup.addAction(b)
		actionGroup.addAction(c)
		actionGroup.setExclusive(True)

	def set_option(self, key, value):
		self.global_config['playback'][key] = value
##		if key=='rvpush_operation' and value=='new':
##			import random
##			self.global_config['playback']['rvpush_operation'] = \
##			    str(random.randint(1000, 9999))
##		self.global_config['playback'][key] = value

#		self.addSeparator()
##		makeAction(self, 'Play Audio', lambda x: self.set_option.emit('play_audio'),
##		           checkable=True, checked=True)



class PathMenuBase(QtGui.QMenu):
	title = ''
	icon = None

	__debug = qshot.loggers.register_logger('qgui.menus.PathMenuBase').debug

	def __init__(self, parent, DADDY):
		QtGui.QMenu.__init__(self, parent)
		self.DADDY = DADDY

##		self.selected_rows = selected_rows
##		self.first = selected_rows and selected_rows[0] or None
##		self.single = not len(selected_rows) > 1

		self.setTitle(self.title)
		self.setIcon(self.icon)
		#self.setTearOffEnabled(True)

		#self.get_projectpaths()
		self.setup_menu()

	def showEvent(self, *args):
		[self.removeAction(ac) for ac in self.actions()]
		self.setup_menu()

	def get_shit_from_main_gui(self):
		# todo: Get project/seq on a shot by shot basis (major pain)
		projectname = self.DADDY.projectname
		seqname = self.DADDY.seqname
		shotname = ''
		rows = self.DADDY.view2().getSelected()
		if rows:
			projectname = rows[0].sourcedata['projectname']
			seqname = rows[0].sourcedata['seqname']
			shotname = rows[0].sourcedata['shotname']
		return projectname, seqname, shotname, rows

	def get_projectpaths(self, projectname=-1, seqname=-1, rows=-1):
		if CONFIG.reload_scripts: reload(prp)
		if projectname == -1:
			projectname, seqname, rows = self.get_shit_from_main_gui()

		self.projectpaths = None
		self.imseqpaths = None

		if not rows:
			projectpaths = prp.ProjectPaths(projectname, seqname)
			return projectpaths, None

		d = rows[0]['sourcedata']
		if d['type']=='Sequence':
			projectpaths = prp.ProjectPaths(d['projectname'], d['name'])
			return projectpaths, None

		# todo: data needs shotname, entity_type
		shotname = d.get('shotname', d.get('name'))#, d.get('name', ''))
		if not shotname:
			shotname = d.get('name') # hmm, this is a mess
		if not shotname:
			return

		self.projectpaths = prp.ProjectPaths(d['projectname'], d['seqname'], shotname)
		self.imseqpaths = prp.GetImageSequence(d['projectname'], d['seqname'], shotname)
		return self.projectpaths, self.imseqpaths


	def make_folder_action(self, parent, name, key,
                       path='',
                       open_parent=False,
                       suffix=' Folder',
                       single_selection_only = True,
                       icon = qicons.filetype_folder_open,
	                   selected_rows = None,
	                   enabled = True):
		#self.__debug('')
		selected_rows = selected_rows or []
		if name == '':
			return parent.addSeparator()

		elif enabled == -1 \
		     and single_selection_only \
		     and not len(selected_rows)==1:
			path = ''
			enabled = False

		elif self.projectpaths:
			path = path or self.projectpaths.get(key)
			#enabled = path.exists()

			#return self.makeAction('%s Folder' % name,  callback = None,
			#			       icon = qicons.filetype_folder_open, enabled = False)
##		if enabled:
##			missing = (' (?)','')[os.path.exists(path)]
##		else:
##			missing = ''
		action = makeAction(parent, name,
		                    callback = lambda: self.open_dir(path, open_parent),
		                    icon = icon,
		                    enabled = enabled)
		return action

	def open_dir(self, pth, open_parent=True):
		#self.__debug('')
		#self.__signal('open_dir: '+pth)
		print 'open_dir', pth
		if open_parent:
			pth = os.path.dirname(unicode(pth))

		while not os.path.exists(pth):
			self.__debug('dir not found; trying parent - '+pth)
			if pth == os.path.dirname(unicode(pth)):
				break
			pth = os.path.dirname(unicode(pth))

		if os.path.exists(pth):
			os.startfile(unicode(pth))
		else:
			# todo: qvisten specific
			if '192.168' in pth:
				self.show_error.emit('Oh darn',
				        ("Couldn't find any footage.\nYou may need permission to "
				         "access the qBackup server"))
			elif '10.0.0' in pth:
				self.show_error.emit('Oh darn',
				        ("Couldn't find any footage.\nYou may need to connect to the Askim VPN"))
			else:
				self.show_error.emit('Oh darn', 'No footage found')


#import qshot.gui.overrides as overrides

##def menus__FolderMenu__setup_menu(func):
##	def wrapper(*args, **kw):
##		self = args[0]
##		projectname = self.selected_rows \
##	        and self.selected_rows[0]['item'].get('projectname')['value'] or ''
##
##		res = func(*args, **kw)
##		return res
##	return wrapper

class FolderMenu(PathMenuBase):
	title = 'Folders'
	__debug = qshot.loggers.register_logger('qgui.menus.FolderMenu').debug

	def __init__(self, parent, DADDY):
		self.icon = qicons.filetype_folder_open.getQIcon()
		super(FolderMenu, self).__init__(parent, DADDY)
	#@menus__FolderMenu__setup_menu
	def setup_menu(self):
		import qshot.gui.menus_scratch as scratch
		reload(scratch)
		scratch.setup_menu(self)


class PathActions(object):

	__logname = 'qgui.menus.PathActions'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def __init__(self, selected_rows):
		selected_rows = selected_rows or []
		self.selected_rows = selected_rows
		self.first = selected_rows and selected_rows[0] or None
		self.single = not len(selected_rows) > 1

		if not selected_rows:
			return

		import qshot.projectpaths.projectpaths as prp
		if CONFIG.reload_scripts: reload(prp)

		d = self.first['sourcedata']
		if d['type']=='Sequence':
			self.projectpaths = prp.ProjectPaths(d['projectname'], d['name'])
			self.make_folder_action('Seq',
						            lambda x: self.open_dir(projectpaths.get('seqdir'), False))
			return

		# todo: data needs shotname, entity_type
		shotname = d.get('shotname', d.get('name'))#, d.get('name', ''))
		if not shotname:
			shotname = d.get('name') # hmm, this is a mess
		if not shotname:
			return

		self.projectpaths = prp.ProjectPaths(d['projectname'], d['seqname'], shotname)
		self.imseqpaths = prp.GetImageSequence(d['projectname'], d['seqname'], shotname)


	def make_folder_action(self, parent, name, key,
	                       path='',
	                       open_parent=False,
	                       suffix=' Folder',
	                       single_selection_only = True,
	                       icon = qicons.filetype_folder_open):
		self.__debug('')
		if name == '':
			return parent.addSeparator()

		elif single_selection_only and not len(self.selected_rows)==1:
			path = ''
			enabled = False

		else:
			path = path or self.projectpaths.get(key)
			enabled = path.exists()
			#return self.makeAction('%s Folder' % name,  callback = None,
			#			       icon = qicons.filetype_folder_open, enabled = False)
		return makeAction(parent, '%s Folder' % name,
		                   callback = lambda: self.open_dir(path, open_parent),
		                   icon = qicons.filetype_folder_open,
		                   enabled = enabled)

	def setup_path_actions(self):
		self.__debug('')

		if d['projectname']=='pelle2':
			self.addSeparator()
			self.setup_folder_actions()
			self.setup_quicktime_actions()
			if 'maya' in sys.executable:
				#self.setup_nuke_actions()
				self.setup_maya_actions()
			else:
				self.setup_maya_actions()
				#self.setup_nuke_actions()

		else:
			import qshot.solan.solan_projectpaths as prp
			projectpaths = prp.SolanProjectPaths(seqname=d['seqname'],
						                         shotname=shotname)

			compdir = projectpaths.get('compdir')
			self.make_folder_action('Comp',
						            lambda x: self.open_dir(compdir, False))

			if d['image_sequence'] and 'comp' in d['image_sequence']: # ugly hack
				comp_output = d['image_sequence']
			else:
				comp_output = projectpaths.get('image_sequence_comp').parent

			self.make_folder_action('Comp output',
						            lambda x: self.open_dir(comp_output))

	def setup_folder_actions(self, parent):
		self.__debug('')
		menu = FolderMenu(parent, self.selected_rows, self.first, self.single,
		                  self.projectpaths, self.imseqpaths)
		#basj = QtGui.QMenu(parent)
		#basj.setTitle('Folders')
		#basj.setIcon(qicons.filetype_folder_open.getQIcon())
		parent.addAction(menu.menuAction())
		#return

		for name, key, path, open_parent in (
	        ('Anim', 'animdir', None, False),
	        ('Comp', 'compdir', None, False)):
			self.make_folder_action(basj, name, key, path, open_parent)

		get_imseq = self.imseqpaths.get_image_sequence
		cut_in = self.first.sourcedata['cut_in']

		blast_dir = get_imseq(step='block', cut_in=cut_in).parent
		rend_dir  = get_imseq(step='light').parent

		comp_dir  = get_imseq(step='comp')
		if isinstance(comp_dir, list):
			comp_dir = comp_dir[0]
		comp_dir = comp_dir.parent

		for name, key, path in (
	        ('Playblast Output', 'output_anim', blast_dir),
	        ('Render Outout', 'output_render', rend_dir),
	        ('Comp Output ', 'output_comp', comp_dir)):
			#path = path or self.projectpaths.get(key)
			self.make_folder_action(basj, name, key, path)

	def setup_quicktime_actions(self, parent):
		self.__debug('')
		basj = QtGui.QMenu(parent)
		basj.setTitle('Quicktime')
		basj.setIcon(qicons.filetypes.mov.getQIcon())
		parent.addAction(basj.menuAction())
		getpath = self.projectpaths.get

		for name, key, path in (
	        ('Shot Anim movie',  'movie_shot_anim',   getpath('movie_shot',step='block')),
	        ('Shot Render movie','movie_shot_render', getpath('movie_shot',step='light')),
	        ('Shot Comp movie ', 'movie_shot_comp',   getpath('movie_shot',step='comp')),
	        ('','',''),
	        ('Seq Anim movie',  'movie_seq_anim',   getpath('movie_sequence',step='block')),
	        ('Seq Render movie','movie_seq_render', getpath('movie_sequence',step='light')),
	        ('Seq Comp movie ', 'movie_seq_comp',   getpath('movie_sequence',step='comp'))):
			if name == '':
				basj.addSeparator()
			else:
				makeAction(basj, name, lambda x, pth=path: os.startfile(pth), icon=qicons.filetypes.mov, enabled=path.exists())

	def setup_maya_actions(self, parent):
		self.__debug('')
		scene_name = self.first.sourcedata['scene'] + '.ma'
		anim_dir = self.projectpaths.get('animdir')# / scene_name

		if 'maya' not in sys.executable:
			basj = QtGui.QMenu(parent)
			basj.setTitle('Maya')
			basj.setIcon(qicons.maya_logo.getQIcon())
			parent.addAction(basj.menuAction())
		else:
			parent.addSeparator() # not here
			basj = parent

		scenes = {}

		for step in ('anim', 'light'):
			scene_name = scene_name.replace('anim', step)
			scene_path = anim_dir / scene_name.replace('anim', step)
			scenes[step] = scene_path, scene_name, scene_path.exists()

		# load actions inside maya
		if 'maya' in sys.executable:
			for step in ('anim', 'light'):
				scene_path, scene_name, exists = scenes[step]
				if scene_name and self.single:
					#if 'maya' in sys.executable:
					makeAction(basj, 'Load %s' % scene_name,
						        lambda x, p=scene_path: self.open_maya_scene(p, True),
						        qicons.filetypes.ma, enabled=exists)
			self.addSeparator()

		# open in new maya
		in_new_maya = ''#(' in new Maya', '')[sys.executable=='maya']
		for step in ('anim', 'light'):
			scene_path, scene_name, exists = scenes[step]
			makeAction(basj, 'Open %s%s' % (scene_name, in_new_maya),
		                lambda x, p=scene_path: self.open_maya_scene(p, False),
		                qicons.maya_logo, enabled=exists)


	def setup_nuke_actions(self, parent):
		self.__debug('')
		basj = QtGui.QMenu(parent)
		basj.setTitle('Nuke')
		basj.setIcon(qicons.apps.nuke.getQIcon())
		parent.addAction(basj.menuAction())

		makeAction(basj, 'Open Nuke file (v001)', None, qicons.apps.nuke, enabled=False)
		makeAction(basj, 'Open Shot in Template', None, qicons.apps.nuke, enabled=False)
		basj.addSeparator()
		makeAction(basj, 'Create Nuke File', None, qicons.apps.nuke, enabled=False)
		basj.addSeparator()
		makeAction(basj, 'Submit Comp v001', None, qicons.apps.qube, enabled=False)
		makeAction(basj, 'Submit Slap', None, qicons.apps.qube, enabled=False)

	def makeAction(self, *args, **kwargs):
		self.__debug('')
		return makeAction(self, *args, **kwargs)

	def open_dir(self, pth, open_parent=True):
		self.__debug('')
		self.__signal('open_dir: '+pth)
		print 'open_dir', pth
		if open_parent:
			pth = os.path.dirname(unicode(pth))

		while not os.path.exists(pth):
			self.__debug('dir not found; trying parent - '+pth)
			if pth == os.path.dirname(unicode(pth)):
				break
			pth = os.path.dirname(unicode(pth))

		if os.path.exists(pth):
			os.startfile(unicode(pth))
		else:
			# todo: qvisten specific
			if '192.168' in pth:
				self.show_error.emit('Oh darn',
				        ("Couldn't find any footage.\nYou may need permission to "
				         "access the qBackup server"))
			elif '10.0.0' in pth:
				self.show_error.emit('Oh darn',
				        ("Couldn't find any footage.\nYou may need to connect to the Askim VPN"))
			else:
				self.show_error.emit('Oh darn', 'No footage found')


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
##			print 'start subprocess'
##			#process = subprocess.Popen(cmd)
##			print 'leave subprocess'
##			print process.communicate()
##			print 'subprocess done'
			Path().tempfile(suffix='.bat').write(cmd).startfile()








class ViewContextMenu(BaseMenu):
	play = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export = QtCore.pyqtSignal()
	send_mail = QtCore.pyqtSignal(unicode)
	refresh_thumbnails = QtCore.pyqtSignal(bool)
	reload_data = QtCore.pyqtSignal()
	show_panel = QtCore.pyqtSignal(unicode)
	show_error = QtCore.pyqtSignal(unicode, unicode)

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def __init__(self, parent, position):
		super(ViewContextMenu, self).__init__(parent)
		self.__debug('')

		self.selected = parent.getSelected()
		self.single = len(self.selected)==1
		self.first = self.selected and self.selected[0] or {}

		self.path_actions = PathActions(self.selected)

		if self.first: # hack
			self.data = self.first.sourcedata
			self.type = self.data['type']
		else:
			self.data = {}
			self.type = 'unknown type'
		self.setup_menu()



	def setup_menu(self):
		self.__debug('')
		if self.type == 'Render':
			return

		somethingSelected = len(self.selected)>0
		if somethingSelected and self.first.columnConfig['datatype']=='image':
			self.setup_thumbnail_actions()
			self.addSeparator()

		if self.type in ('Shot','Take'):
			self.setup_rv_actions(somethingSelected) # only if shot!

		if somethingSelected:
			self.addSeparator()
			if self.type in ('Sequence', 'Shot','Take'):
				self.setup_mail_action()
			self.addSeparator()
			#try:
			try:
				self.setup_path_actions()
			except:
				self.makeAction('Path Error', None, qicons.firebug)

		self.addSeparator()

		if self.type=='Shot':
			self.makeAction('Show Render Info',
			                 lambda: self.show_panel.emit('render'),
			                 qicons.view.thumb_and_text)

			if self.first['sourcedata']['projectname']=='solan':
				self.makeAction('Show Take Info',
			                 lambda: self.show_panel.emit('take'),
			                 qicons.view.thumb_and_text)
				self.addSeparator()

		self.makeAction('Reload Data', lambda: self.reload_data.emit(), qicons.actions.refresh)



	def setup_mail_action(self):
		self.__debug('')

		def emit_sendmail(*x):
			try:
				names = ', '.join([item.row.get('name')['value'] \
								   for item in self.selected])
			except:
				names = ', '.join([item.row.get('Seq')['value'] \
								   for item in self.selected])

			#projectname = item.rowdata[0]['_row_sourcedata'].get('projectname')
			#if projectname:
			#	subject = projectname + ': ' + shotnames
			#else:
			#	subject = shotnames

			# signal is received by SeqwShotBase.cmd_send_mail
			# passed on to qshot.gui.misc.MailWindow
			self.send_mail.emit(names)

		self.makeAction('Send Message', emit_sendmail,
				    qicons.actions.mail)


	def setup_rv_actions(self, somethingSelected):
		self.makeAction('Play All in Rv',
				    lambda x: self._emit_signal('play'),
				    qicons.film.play_darktheme)

		if somethingSelected:
			#if self.type == 'Shot' and self.first.columnConfig['name'] == 'takes'
			self.makeAction('Play Selected in Rv',
						lambda x: self._emit_signal('play_selected'),
						qicons.film.play_smallArrow_darktheme)


	def setup_thumbnail_actions(self, refresh=True):
		self.__debug('')
		pth = self.first.treeItemx.get('thumbnail').get('value')

		#if refresh:
		self.makeAction('Refresh Thumbnails',
				    lambda x, pth=pth: self._emit_signal('refresh_thumbnails', False), # UUUUGLY
				    qicons.filetypes.jpg)

		#if len(self.selected)==1:
		self.makeAction('Open Thumbnail Folder',
				    lambda x, pth=pth: self.open_dir(pth),
				    qicons.filetype_folder_open,
				    enabled=self.single)
		self.addSeparator()

	def make_folder_action(self, what, callback, icon=qicons.filetype_folder_open):
		return self.makeAction('%s Folder' % what,
				           callback,
				           qicons.filetype_folder_open,
				           enabled = self.single)


	def make_folder_action2(self, parent, name, key,
	                        path='',
		                    open_parent=False,
		                    suffix=' Folder',
		                    single_selection_only = True,
		                    icon = qicons.filetype_folder_open):
		self.__debug('')
		if name == '':
			return parent.addSeparator()

		elif single_selection_only and not self.single:
			path = ''
			enabled = False

		else:
			path = path or self.projectpaths.get(key)
			enabled = path.exists()
			#return self.makeAction('%s Folder' % name,  callback = None,
			#			       icon = qicons.filetype_folder_open, enabled = False)
		return makeAction(parent, '%s Folder' % name,
		                   callback = lambda: self.open_dir(path, open_parent),
		                   icon = qicons.filetype_folder_open,
		                   enabled = enabled)

	def setup_path_actions(self):
		self.__debug('')
		import qshot.projectpaths.projectpaths as prp
		if CONFIG.reload_scripts: reload(prp)
		reload(prp)

		d = self.first['sourcedata']
		if d['type']=='Sequence':
			self.projectpaths = prp.ProjectPaths(d['projectname'], d['name'])
			self.make_folder_action('Seq',
						            lambda x: self.open_dir(projectpaths.get('seqdir'), False))
			return

		# todo: data needs shotname, entity_type
		shotname = d.get('shotname', d.get('name'))#, d.get('name', ''))
		if not shotname:
			shotname = d.get('name') # hmm, this is a mess
		if not shotname:
			return

		self.projectpaths = prp.ProjectPaths(d['projectname'], d['seqname'], shotname)
		self.imseqpaths = prp.GetImageSequence(d['projectname'], d['seqname'], shotname)

		if PATHACTIONS:
			if d['projectname']=='pelle2':
				self.addSeparator()
				#self.path_actions.setup_folder_actions(self)

				self.folder_menu = FolderMenu(self, self.selected)
				self.addAction(self.folder_menu.menuAction())

				self.path_actions.setup_quicktime_actions(self)
				if 'maya' in sys.executable:
					self.path_actions.setup_nuke_actions(self)
					self.path_actions.setup_maya_actions(self)
				else:
					self.path_actions.setup_maya_actions(self)
					self.path_actions.setup_nuke_actions(self)
		else:
			self.addSeparator()
			self.setup_folder_actions(self)
			self.setup_quicktime_actions()
			if 'maya' in sys.executable:
				self.setup_nuke_actions()
				self.setup_maya_actions()
			else:
				self.setup_maya_actions()
				self.setup_nuke_actions()

		if d['projectname']=='solan':
			import qshot.solan.solan_projectpaths as prp
			projectpaths = prp.SolanProjectPaths(seqname=d['seqname'],
						                         shotname=shotname)

			compdir = projectpaths.get('compdir')
			self.make_folder_action('Comp',
						            lambda x: self.open_dir(compdir, False))

			if d['image_sequence'] and 'comp' in d['image_sequence']: # ugly hack
				comp_output = d['image_sequence']
			else:
				comp_output = projectpaths.get('image_sequence_comp').parent

			self.make_folder_action('Comp output',
						            lambda x: self.open_dir(comp_output))

	def setup_folder_actions(self):
		self.__debug('')
		basj = QtGui.QMenu(self)
		basj.setTitle('Folders')
		basj.setIcon(qicons.filetype_folder_open.getQIcon())
		self.addAction(basj.menuAction())


		for name, key, path, open_parent in (
	        ('Anim', 'animdir', None, False),
	        ('Comp', 'compdir', None, False)):
			self.make_folder_action2(basj, name, key, path, open_parent)

		get_imseq = self.imseqpaths.get_image_sequence
		cut_in = self.first.sourcedata['cut_in']

		blast_dir = get_imseq(step='block', cut_in=cut_in).parent
		rend_dir  = get_imseq(step='light').parent

		comp_dir  = get_imseq(step='comp')
		if isinstance(comp_dir, list):
			comp_dir = comp_dir[0]
		comp_dir = comp_dir.parent

		for name, key, path in (
	        ('Playblast Output', 'output_anim', blast_dir),
	        ('Render Outout', 'output_render', rend_dir),
	        ('Comp Output ', 'output_comp', comp_dir)):
			#path = path or self.projectpaths.get(key)
			self.make_folder_action2(basj, name, key, path)

	def setup_quicktime_actions(self):
		self.__debug('')
		basj = QtGui.QMenu(self)
		basj.setTitle('Quicktime')
		basj.setIcon(qicons.filetypes.mov.getQIcon())
		self.addAction(basj.menuAction())
		getpath = self.projectpaths.get

		for name, key, path in (
	        ('Shot Anim movie',  'movie_shot_anim',   getpath('movie_shot',step='block')),
	        ('Shot Render movie','movie_shot_render', getpath('movie_shot',step='light')),
	        ('Shot Comp movie ', 'movie_shot_comp',   getpath('movie_shot',step='comp')),
	        ('','',''),
	        ('Seq Anim movie',  'movie_seq_anim',   getpath('movie_sequence',step='block')),
	        ('Seq Render movie','movie_seq_render', getpath('movie_sequence',step='light')),
	        ('Seq Comp movie ', 'movie_seq_comp',   getpath('movie_sequence',step='comp'))):
			if name == '':
				basj.addSeparator()
			else:
				makeAction(basj, name, lambda x, pth=path: os.startfile(pth), icon=qicons.filetypes.mov, enabled=path.exists())

	def setup_maya_actions(self):
		self.__debug('')
		scene_name = self.first.sourcedata['scene'] + '.ma'
		anim_dir = self.projectpaths.get('animdir')# / scene_name

		if 'maya' not in sys.executable:
			basj = QtGui.QMenu(self)
			basj.setTitle('Maya')
			basj.setIcon(qicons.maya_logo.getQIcon())
			self.addAction(basj.menuAction())
		else:
			self.addSeparator()
			basj = self

		scenes = {}

		for step in ('anim', 'light'):
			scene_name = scene_name.replace('anim', step)
			scene_path = anim_dir / scene_name.replace('anim', step)
			scenes[step] = scene_path, scene_name, scene_path.exists()

		# load actions inside maya
		if 'maya' in sys.executable:
			for step in ('anim', 'light'):
				scene_path, scene_name, exists = scenes[step]
				if scene_name and self.single:
					#if 'maya' in sys.executable:
					makeAction(basj, 'Load %s' % scene_name,
						        lambda x, p=scene_path: self.open_maya_scene(p, True),
						        qicons.filetypes.ma, enabled=exists)
			self.addSeparator()

		# open in new maya
		in_new_maya = ''#(' in new Maya', '')[sys.executable=='maya']
		for step in ('anim', 'light'):
			scene_path, scene_name, exists = scenes[step]
			makeAction(basj, 'Open %s%s' % (scene_name, in_new_maya),
		                lambda x, p=scene_path: self.open_maya_scene(p, False),
		                qicons.maya_logo, enabled=exists)


	def setup_nuke_actions(self):
		return
		self.__debug('')
		basj = QtGui.QMenu(self)
		basj.setTitle('Nuke')
		basj.setIcon(qicons.apps.nuke.getQIcon())
		self.addAction(basj.menuAction())

		makeAction(basj, 'Open Nuke file (v001)', None, qicons.apps.nuke, enabled=False)
		makeAction(basj, 'Open Shot in Template', None, qicons.apps.nuke, enabled=False)
		basj.addSeparator()
		makeAction(basj, 'Create Nuke File', None, qicons.apps.nuke, enabled=False)
		basj.addSeparator()
		makeAction(basj, 'Submit Comp v001', None, qicons.apps.qube, enabled=False)
		makeAction(basj, 'Submit Slap', None, qicons.apps.qube, enabled=False)

	def makeAction(self, *args, **kwargs):
		self.__debug('')
		return makeAction(self, *args, **kwargs)

	def open_dir(self, pth, open_parent=True):
		self.__debug('')
		self.__signal('open_dir: '+pth)
		print 'open_dir', pth
		if open_parent:
			pth = os.path.dirname(unicode(pth))

		while not os.path.exists(pth):
			self.__debug('dir not found; trying parent - '+pth)
			if pth == os.path.dirname(unicode(pth)):
				break
			pth = os.path.dirname(unicode(pth))

		if os.path.exists(pth):
			os.startfile(unicode(pth))
		else:
			# todo: qvisten specific
			if '192.168' in pth:
				self.show_error.emit('Oh darn',
				        ("Couldn't find any footage.\nYou may need permission to "
				         "access the qBackup server"))
			elif '10.0.0' in pth:
				self.show_error.emit('Oh darn',
				        ("Couldn't find any footage.\nYou may need to connect to the Askim VPN"))
			else:
				self.show_error.emit('Oh darn', 'No footage found')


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
##			print 'start subprocess'
##			#process = subprocess.Popen(cmd)
##			print 'leave subprocess'
##			print process.communicate()
##			print 'subprocess done'
			Path().tempfile(suffix='.bat').write(cmd).startfile()

	def _emit_signal(self, what, *args):
		self.__signal('viewContextMenu emit '+what)

		if what=='refresh_thumbnails':
			self.refresh_thumbnails.emit(*args)
		elif what=='play':
			self.play.emit()
		elif what=='play_selected':
			self.play_selected.emit()



###_status_icons = qicons.Shotgun().status
##
##class TaskMenu(ViewContextMenu):
##	set_status = QtCore.pyqtSignal(unicode, list, unicode)
##	set_task_artist_sig = QtCore.pyqtSignal(unicode, list, unicode)
##	set_comment_status = QtCore.pyqtSignal(unicode, list, unicode)
##
##	__debug = qshot.loggers.register_logger('qgui.menus.TaskMenu').debug
##
##	def __init__(self, parent, position, step):
##		self.__debug('')
##		self.step = step
##		super(TaskMenu, self).__init__(parent, position)
##
##
##	def setup_menu(self):
##		self.__debug('')
##		projectname = self.data['projectname']
##
##		statuses = CONFIG.page_defaults.tasks[projectname].status
##		statuses = dict([(v,k) for k,v in statuses.items()])
##		artists  = CONFIG.page_defaults.tasks[projectname].assignees.get(self.step)
##
##		if self.step=='render':
##			preview_statuses = [
##			    ('Preview', 'prw'),
##			    #('Preview to Approval', 'prw_rev'),
##			    ('Preview Approved', 'prw_apr'),
##			    #('Preview Rejected', 'prw_rej')]
##			    ]
##			statuses = preview_statuses + statuses.items()
##		elif self.step == 'comp':
##			statuses = [('Slap', 'slap')] + statuses.items()
##		else:
##			statuses = statuses.items()
##
##		ids = [x.sourcedata['id'] for x in self.selected]
##
##		icon = QtGui.QIcon(self.first.columnConfig['headerIcon'])
##		self.makeAction(self.step, icon=icon)
##		self.addSeparator()
##
##		task = self.data['tasks'].get(self.step, {})
##		if task.get('comment'):
##			if task['comment_status'] == 'closed':
##				self.makeAction('Reopen Comment',
##					            lambda x: self.emit_signal(
##				                    'set_comment_status', self.step, ids, 'open'),
##					            qicons.view.comments_light,
##				                enabled = (len(self.selected)==1))
##			else:
##				self.makeAction('Close Comment',
##			                    lambda x: self.emit_signal(
##				                    'set_comment_status', self.step, ids, 'closed'),
##			                    qicons.view.comments_light,
##			                    enabled = (len(self.selected)==1))
##			self.addSeparator()
##
##		for name, shortname in statuses:
##			#if shortname == 'prv':
##			#	icon = _status_icons(shortname).getQIcon()
##			try:
##				icon = _status_icons(shortname).getQIcon()
##			except:
##				icon = _status_icons('prw').getQIcon()
##
##			# label, callback=None, icon
##			self.makeAction(name + ' (%s)' % shortname,
##			                lambda x, sn=shortname: self.emit_signal('set_status', self.step, ids, sn),
##			                icon)
##
##		if not artists:
##			return
##
##		self.addSeparator()
##
##		for name in sorted(artists):
##			name = name.split(' ')[0]
##			icon = qicons.shotgun.HumanUser
##			self.makeAction(name,
##			                lambda x, n=name: self.emit_signal('set_artist', self.step, ids, n),
##			                icon)
##
##	def emit_signal(self, what, *args):
##		self.__debug('emit %s - %s' % (what, args))
##		if what=='set_comment_status':
##			self.set_comment_status.emit(*args)
##		elif what=='set_status':			self.set_status.emit(*args)
##		elif what=='set_artist':
##			self.set_artist.emit(*args)


class ConfigMenu(QtGui.QMenu):
	changed = QtCore.pyqtSignal(str)
	restore_defaults = QtCore.pyqtSignal()
	changed_beta_settings = QtCore.pyqtSignal(str, bool)
	export_csv = QtCore.pyqtSignal()
	set_shotpage_version = QtCore.pyqtSignal(str)

	__debug = qshot.loggers.register_logger('qgui.menus.TaskMenu').debug

	def __init__(self, parent, app_id):
		self.__debug('')
		QtGui.QMenu.__init__(self, parent)
		self._app_id = app_id
		self.parent = parent

		self.add_items()

	def qsettings(self):
		self.__debug('')
		settings = QtCore.QSettings(*self._app_id)

	def get_settings(self):
		self.__debug('')
		qt2py = variant_to_pyobject
		qsettings = QtCore.QSettings(*self._app_id)

		settings = {
			'beta_rv': qt2py(qsettings.value('beta_rv', False)),
			'beta_projectpaths': qt2py(qsettings.value('beta_projectpaths', False)),
			'beta_solan_sql': qt2py(qsettings.value('beta_solan_sql', False))
		}

		settings.update({
			'projectname': qt2py(qsettings.value('projectname')),
			'page': qt2py(qsettings.value('page')),
			'x_test': qt2py(qsettings.value('x_test'))
		})
		return settings


	def set_beta(self, name, value, action):
		self.__debug('')
		#settings = self.get_settings()
		#value = (not settings[name])
		print 'Set beta settings: %s = %s' % (name, value)
		#qsettings.setValue('beta_'+name, value)
		self.changed_beta_settings.emit(name, value)


	def show_logwindow(self, *x):
		self.__debug('')
		os.startfile(qicons.ROOT + '/external/logview/logview2.pyw')


	def batch_export_pelle_shots(self, scan):
		self.__debug('')
		if scan:
			here = os.path.dirname(os.path.dirname(__file__))
			os.startfile(here + '/tools/rvio_batch.py')
		else:
			import qshot.tools.rvio_batch
			qshot.tools.rvio_batch.main(False)

	def add_items(self):
		self.__debug('')
		MainWindow = self.parent
		settings = self.get_settings()

		tr = QtGui.QApplication.translate
		utf8 = QtGui.QApplication.UnicodeUTF8
		try:
			utf = QtCore.QString.fromUtf8
		except AttributeError:
			utf = lambda s: s

		#def makeAction(parent, label, callback=None, icon='', tooltip='', enabled=True):

		#self.addSeparator()

		makeAction(self,
				    'Batch Export Pelle Shots',
				    lambda x: self.batch_export_pelle_shots(True),
				    qicons.filetypes.mov)
		makeAction(self,
				    'Load Latest Pelle Batch',
				    lambda x: self.batch_export_pelle_shots(False),
				    qicons.filetypes.mov)
		self.addSeparator()

		import qshot
		makeAction(self,
				    'Update Pelle Shots in Shotgun',
				    lambda x: os.system(qshot.rootdir+'/publish/maya_shots.py'),
				    qicons.shotgun.logo)

		makeAction(self,
				    'Pelle Shot Status',
				    lambda x: show_pelle_status(self.parent),
				    qicons.icons.info_12)
		self.addSeparator()

		action = makeAction(self, 'Export Solan Takes to CSV', None, qicons.filetypes.csv)
		action.triggered.connect(self.export_csv)

		submenu = QtGui.QMenu(self)
		submenu.setTitle('Debug')
		self.setIcon(qicons.firebug.getQIcon())
		self.addAction(submenu.menuAction())

		makeAction(submenu, 'Show Log Window',
				    self.show_logwindow,
				    qicons.ROOT + '/external/logview/atagar.com__section_devLog.png')

		makeAction(submenu, 'Use old Shot Page',
				    lambda x: self.set_shotpage_version('Shot'),
				    qicons.shotgun.Shot)

		#if 'jj' not in __file__:
		#	action.setVisible(False)

		self.addSeparator()

##		action = makeAction(self, 'Rv Beta', None, qicons.firebug,
##				             checkable=True, checked=settings['beta_rv'])
##		action.triggered.connect(lambda x, a=action: self.set_beta('rv', x, a))
##		action.setVisible(False)
##
##		self.addSeparator()



		makeAction(self,
				    'Restore Defaults',
				    lambda x: self.restore_defaults.emit(),
				    qicons.actions.undo_blue_16)

		makeAction(self,
				    'Updates',
				    lambda x: show_updates(self.parent),
				    qicons.icons.info_12)

##		action = makeAction(self, 'Rv Beta', None, qicons.firebug,
##				             checkable=True, checked=settings['beta_rv'])
##		action.triggered.connect(lambda x, a=action: self.set_beta('rv', x, a))

##		action = self.makeAction('ProjectPaths Beta', None, qicons.firebug,
##		                     checkable=True, checked=settings['beta_projectpaths'])
##		action.triggered.connect(lambda x, a=action: self.set_beta('projectpaths', x, a))

##		action = self.makeAction('Solan MySql Beta', None, qicons.firebug,
##		                     checkable=True, checked=settings['beta_solan_sql'])
##		action.triggered.connect(lambda x, a=action: self.set_beta('solan_sql', x, a))



##		self.action_playback_server = QtGui.QAction(MainWindow)
##		self.action_playback_server.setCheckable(True)
##		self.action_playback_server.setChecked(False)
##
##		icon1 = QtGui.QIcon()
##		icon1.addPixmap(QtGui.QPixmap(utf(qicons.ROOT + '/packages/gui/resources/fileicons/drive_network_dark.png')),
##				        QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		self.setIcon(icon1)
##		self.action_playback_server.setIcon(icon1)
##
##		self.action_playback_local = QtGui.QAction(MainWindow)
##		self.action_playback_local.setCheckable(True)
##		icon2 = QtGui.QIcon()
##		icon2.addPixmap(QtGui.QPixmap(utf(qicons.ROOT + '/gui/resources/fileicons/drive_system_dark.png')),
##				        QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		self.action_playback_local.setIcon(icon2)
##
##		self.action_playback_sync_all = QtGui.QAction(MainWindow)
##		self.action_playback_sync_all.setEnabled(True)
##		icon3 = QtGui.QIcon()
##		icon3.addPixmap(QtGui.QPixmap(utf(qicons.ROOT + '/gui/resources/icons/actions/sync.png')),
##				        QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		self.action_playback_sync_all.setIcon(icon3)
##
##		self.action_playback_sync_seq = QtGui.QAction(MainWindow)
##		self.action_playback_sync_seq.setEnabled(True)
##		self.action_playback_sync_seq.setIcon(icon3)
##
##		self.action_check_renders_all = QtGui.QAction(MainWindow)
##		icon4 = QtGui.QIcon()
##		icon4.addPixmap(QtGui.QPixmap(utf(qicons.ROOT + '/gui/resources/icons/firebug_16.png')),
##				        QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		self.action_check_renders_all.setIcon(icon4)
##
##		self.action_check_renders_seq = QtGui.QAction(MainWindow)
##		self.action_check_renders_seq.setIcon(icon4)
##
##		self.addAction(self.action_playback_server)
##		self.addAction(self.action_playback_local)
##		self.addSeparator()
##		self.addAction(self.action_check_renders_all)
##		self.addAction(self.action_check_renders_seq)
##		self.addSeparator()
##		self.addAction(self.action_playback_sync_all)
##		self.addAction(self.action_playback_sync_seq)
##		#self.menubar.addAction(self.menuAction())
##
##		self.action_playback_server.setText(tr("MainWindow", "Play Footage from Server", None, utf8))
##		self.action_playback_local.setText(tr("MainWindow", "Play Footage from Local Mirror", None, utf8))
##		self.action_playback_sync_all.setText(tr("MainWindow", "Sync All Footage to Local", None, utf8))
##		self.action_playback_sync_seq.setText(tr("MainWindow", "Sync Current Seq to Local", None, utf8))
##		self.action_check_renders_all.setText(tr("MainWindow", "Check Renders (all)", None, utf8))
##		self.action_check_renders_seq.setText(tr("MainWindow", "Check Renders (currents seq)", None, utf8))
##
##		self.action_playback_server.setDisabled(True)
##		self.action_playback_local.setDisabled(True)
##		self.action_playback_sync_all.setDisabled(True)
##		self.action_playback_sync_seq.setDisabled(True)
##		self.action_check_renders_all.setDisabled(True)
##		self.action_check_renders_seq.setDisabled(True)


def show_updates(parent):
	from qshot.gui.misc import show_updates
	show_updates(parent)

def show_pelle_status(parent):
	from qshot.gui.misc import show_pelle_status
	show_pelle_status(parent)

##	from qshot.qgrid._dependencies.window2 import Dialog
##	from qshot.lib.qpath import Path
##	import qscripts_config as qsconfig
##	changelog = Path(qsconfig.scriptdir_current, 'packages/qshot/changelog.txt')
##	text = changelog.read()
##	print changelog
##	win = Dialog(parent, title='Updates', text=text, buttons=False, width=600, height=700, font='courier')
##	win.show()