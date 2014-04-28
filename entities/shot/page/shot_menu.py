#!/usr/bin/python
# -*- coding: utf-8-*-

# knut
import os, sys
import time
from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qu
from qshot.qt import Qt
QtCore, QtGui = Qc, Qu

import qshot.qt.icons as qicons
from qshot.qt.qthelpers import makeAction
from qshot.qgrid.menus import BaseMenu
import qshot.loggers
import qshot.config as CONFIG


class ViewContextMenu(BaseMenu):
	play = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export = QtCore.pyqtSignal()
	export_data = QtCore.pyqtSignal(str)
	send_mail = QtCore.pyqtSignal(unicode)
	refresh_thumbnails = QtCore.pyqtSignal(bool)
	reload_data = QtCore.pyqtSignal()
	show_panel = QtCore.pyqtSignal(unicode)
	show_error = QtCore.pyqtSignal(unicode, unicode)
	switch_to = QtCore.pyqtSignal(unicode)

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def __init__(self, parent, position):
		super(ViewContextMenu, self).__init__(parent)
		self.__debug('')

		self.selected = parent.getSelected()
		self.single = len(self.selected)==1
		self.first = self.selected and self.selected[0] or {}

		if self.first: # hack
			self.data = self.first.sourcedata
			self.type = self.data['type']
		else:
			self.data = {}
			self.type = 'unknown type'
		self.setup_menu()

	#def add_column_specific_actions(self):
	#	'''Show extra menu items if it is defined for selected column'''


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

		sourcedata = self.first.sourcedata
		if sourcedata['projectname']=='solan' and sourcedata['type']=='Shot':
			self.addSeparator()
			#def bababa():
			#	self.switch_to.emit('Take')
			self.makeAction('Show Selected in Takes Page',
			                lambda: self.switch_to.emit('Take'),
		                    qicons.arrow.thin_right_12,
		                    enabled=somethingSelected)
			self.addSeparator()


		if somethingSelected:
			self.addSeparator()
##			if self.type in ('Sequence', 'Shot','Take'):
##				self.setup_mail_action()
##			self.addSeparator()
			#try:
			try:
				self.setup_path_actions()
			except:
				self.makeAction('Path Error', None, qicons.firebug)

		self.addSeparator()

		if self.type=='Shot':
			if self.first['sourcedata']['projectname']=='solan':
				self.makeAction('Show Take Info',
			                 lambda: self.show_panel.emit('take'),
			                 qicons.view.thumb_and_text)
				self.addSeparator()
			else:
				self.makeAction('Show Render Info',
					             lambda: self.show_panel.emit('render'),
					             qicons.view.thumb_and_text)

##		self.makeAction('Export to Csv',
##		                lambda: self.export_data.emit('csv'),
##		                qicons.filetypes.csv)
		self.makeAction('Reload Data', lambda: self.reload_data.emit(), qicons.actions.refresh)



	def setup_rv_actions(self, somethingSelected):
		self.makeAction('Play All in Rv',
				    lambda x: self._emit_signal('play'),
				    qicons.film.play_darktheme)

		if somethingSelected:
			#if self.type == 'Shot' and self.first.columnConfig['name'] == 'takes'
			self.makeAction('Play Selected in Rv',
						lambda x: self._emit_signal('play_selected'),
						qicons.film.play_smallArrow_darktheme)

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

		if d['projectname']=='pelle2':
			self.addSeparator()
			self.setup_folder_actions()
			self.setup_quicktime_actions()
			if 'maya' in sys.executable:
				self.setup_nuke_actions()
				self.setup_maya_actions()
			else:
				self.setup_maya_actions()
				self.setup_nuke_actions()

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