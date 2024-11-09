from __future__ import print_function
from qshot import Path
from qshot import api
import qshot.thumbnail
from qshot.gui.main_config import _DRAGDROP_GLOBAL_PREFS_HACK
from . import entity_page
from qshot.qsix import basestring

if 1:
	def pageHandleDrop(self, view, receivingRow, dropped):
		"""Handle dropped thumbnail"""
		isinstance(self, entity_page.EntityPage)
		if not dropped:
			self._log.warn('%sPage received drop, but it was empty' % self.page_type)
			return

		if self.page_type=='Asset':
			# Handle dropping asset folders, Maya files etc on asset
			if isinstance(dropped, basestring):
				# hack, bohoo
				dropped = {'droppedFiles': [dropped]}
			elif isinstance(dropped, (list,tuple)) and isinstance(dropped[0], basestring):
				dropped = {'droppedFiles': dropped}

			import qshot.actions.drag_drop as drag_drop
			result = drag_drop.DragDropToAsset(self, self.selectedEntities(),
			                                   dropped['droppedFiles']).execute()
			if result:
				return
		"""
		if self.page_type == '____Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			# Drag'n drop a file from an image sequence - or a movie - to create
			# a Version. Broken and unsupported
			import qshot.entities.version.scan_folders4 as scan
			self._log.info('Doing version dragndrop hack')
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0]['id'],
						                          dropped):
				self.reloadGridFromPage('Version receivedDrop')
			return
		"""

		##if dropped[0].startswith('qshot_drag'):
		##	self._log.debug('Received Qshot dragndrop hack - %s' % dropped[0])
		##	dropped[0] = eval(dropped[0].split('|')[-1]) # ok
		##	dropped[0] = dropped[0][0]['path']

		# Appearently we had some code here for adding movies, but that was
		# deprecated milennias ago
		##if any([Path(f).filetype!='image' for f in dropped['droppedFiles']]):
		##	# c:\qvisten_pipeline\qshot-dev\qshot\thumbnail\_deprecated\deprecated_2014-16.py
		##	# def SAVE_MOVIE(entity_type, entity, movie, commit=True, set_frame_length=False):
		##	self._log.warn('Dropped a movie')
		##	self.show_error('Images only, thank you')
		##	return

		if self.page_type in ('Asset', 'User', 'TaskWorkPivot', 'TaskGroupDefault'):
			w,h, fit = 320, 320, 'square' # Get this from config
		else:
			w,h, fit = 320, 180, '16:9'

		self._log.debug('Create thumbnail from dropped image')
		import qshot.thumbnail as thm

		entity_type = self.page_type
		entity_id = receivingRow['id']
		if entity_type == 'TaskWorkPivot':
			entity_type = 'TaskGroupDefault'
			entity_id =  receivingRow['taskgroupdefault_id']

		args = dict(projectname = self.projectname,
		            entity_type = entity_type,
		            entity_id = entity_id,
		            source = dropped['droppedFiles'][0] if isinstance(dropped, dict) else dropped,
		            fit = fit,
		            error_callback = lambda *x: self._mainWindow.showError(*x),
		            target_width = w,
		            target_height = h)
		thumbnail_data = thm.create_from_drop(**args)
		self.pageGrid.gridUpdater.updateThumbnail(receivingRow['id'],  thumbnail_data)

	'''
	def __EntityPage_mainWidget_on_received_drop(self, view, cell, dropped): # anchor
		"""Handle dropped thumbnail"""
		isinstance(self, entity_page.EntityPage)
		if self.page_type == 'Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			import qshot.entities.version.scan_folders4 as scan
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0],
			                                      dropped):
				self.pageGrid.reload('Version receivedDrop')
			return
	'''
READNODE = """
Read {{
 inputs 0
 name {name}
 file {file}
 format "{format}"
 first {first}
 last {last}
 origfirst {first}
 origlast {last}
 origset true
 postage_stamp {postage}
 localizationPolicy on
 ypos {i}
}}
"""

DEEPREAD = """
DeepRead {{
 name {name}
 inputs 0
 file {file}
 format "{format}"
 first {first}
 last {last}
 origfirst {first}
 origlast {last}
 origset true
 localizationPolicy on
 ypos {i}
}}
"""


def _setupNukeDrag(entity_type, sourcedata):
	i = 0
	nuke_readNode_text = []
	if isinstance(sourcedata, list):
		sourcedata = sourcedata[0] # TODO 2015-08-28: should be able to drag more than one
	if sourcedata=="deferred_load":
		return ''

	if entity_type=='Shot':
		sourcedata = sourcedata['version_latest']
		if not sourcedata:
			return
		passes = ['beauty']
	else:
		passes = sourcedata.get('_render_passes') or ''
		passes = passes.split(',')
		if 'beauty' not in passes:
			passes.append('beauty')

	for rpass in passes:
		if sourcedata=='deferred_load':
			continue
		if 'path_fullres' not in sourcedata:
			return
		footage = sourcedata['path_fullres'].replace('-beauty', '-%s'%rpass)\
			                                .replace('\\','/')\
			                                .replace('.%s', '.exr')

		##if sourcedata['projectname']:
		##	if sourcedata['step'] == 'shoot':
		##		footage = sourcedata['path_proxy'].replace('.jpg','.cr2')
		##	if sourcedata['step'] == 'comp':
		##		format = "1998 1080 0 0 1998 1080 1 "
		##	else:
		##		format = "2103 1401 0 0 2103 1401 1 "
		##else:
		##	format = "1440 811 0 0 1440 811 1 "
		format = "1920 1080 0 0 1920 1080 1 "
		entry = '''Read [[
	                     inputs 0
	                     file {file}
	                     first {first}
	                     last {last}
	                     format "{format}"
	                     origfirst {first}
	                     origlast {last}
	                     name Read_{code}
	                     origset true
	                     selected true
	                     xpos {i}
	                     ypos 50
	            ]]'''.format(
		                 file = footage,
		                 first = sourcedata['source_in'],
		                 last = sourcedata['source_out'],
		                 format = format,
		                 code = sourcedata['code'],
		                 i = i)
		entry = entry.replace('[[', '{')
		entry = entry.replace(']]', '}')
		entry = entry.replace('\n','').replace('\t','')
		while '  ' in entry:
			entry = entry.replace('  ', ' ')
		i += 150 # offset next node
		nuke_readNode_text.append(entry)

	return '\n'.join(nuke_readNode_text)


def __setupNukeDrag2(entity_type, entities, mimeData):
	"""
	This is currently not in use in QShot 3, but looks like it has more functionality.
	Will need to test this...
	"""
	i = 0
	nuke_readNode_text = []
	passes = []
	if not isinstance(entities, (list, tuple)):
		entities = [entities]

	for entity in entities:
		projectname = entity['projectname']
		if entity_type=='Shot':
			sourcedata = entity['version_latest']
			if not sourcedata:
				return
			#else:
			#	if sourcedata['_render_passes']:
			#		passes = (sourcedata['_render_passes'] or '').split(',')
			#	else:
			#		passes = []
		else:
			sourcedata = entity
			#if stopmotion:
			#	passes = ['X1']
			#else:
			#	passes = sourcedata['_render_passes'] or ''
			#	passes = passes.split(',')
		if '_render_passes' not in sourcedata:
			return
		if sourcedata['_render_passes']:
			passes = (sourcedata['_render_passes'] or '').split(',')
		else:
			passes = []

		if projectname=='knerten4' and not passes:
			passes.append('')
		elif projectname not in ('knerten4','solan3'):
			if passes and 'beauty' not in passes:
				passes.insert(0,'beauty')

		if not passes:
			passes.append(sourcedata['step'])

		for rpass in passes:
			if sourcedata['step']=='animatic' and 'solan' in projectname:
				return
			footage = sourcedata['path_fullres'].replace('-beauty', '-%s'%rpass).replace('\\','/')

			# @project_config
			readnode = READNODE
			format = '1920 1080 0 0 1920 1080 1 HD_1080'

			if projectname:
				if sourcedata['step'] == 'shoot' and projectname=='solan3':
					footage = sourcedata['path_proxy'].replace('.jpg','.cr2')
				if projectname=='solan3' and rpass.lower() in ('x2','x3','x4','x5','x6','x7','x8'):
					footage = footage.replace('X1',rpass)
				if projectname=='elias':
					format = "1440 778 0 0 1440 778 1 "
					if rpass=='beauty':
						readnode = DEEPREAD
					else:
						readnode = READNODE
				elif projectname=='knerten4':
					format = '1998 1080 0 0 1998 1080 1 KNERTEN4'

			if rpass:
				rpass += '_'

			postage = 'true' if 'crypto' not in rpass else 'false'
			layer = sourcedata['layer'] or ''

			if projectname=='knerten4':
				#name = Path(footage).stem.split('_%')[0]+'_read'
				name = entity.get('shotname',entity.get('code'))
			else:
				name = '{layer}{rpass}'.format(**locals())
				if not name:
					name = Path(footage).stem.split('_%')[0]
				#if entity_type=='Shot':
				#	name = entity['code'] +


			entry = readnode.format(file = footage,
			                        name = name,
			                        first = sourcedata['source_in'],
			                        last = sourcedata['source_out'],
			                        format = format,
			                        postage = postage,
			                        i = i)
			#entry = entry.replace('[[', '{')
			#entry = entry.replace(']]', '}')
			entry = entry.replace('\n','').replace('\t','')
			while '  ' in entry:
				entry = entry.replace('  ', ' ')
			if postage=='true':
				i += 70
			else:
				i += 40
			print(entry)
			nuke_readNode_text.append(entry)
			print(entry)

	mimeData.setText('\n'.join(nuke_readNode_text))


from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons
from qshot.filesys import version_path

def _setupVersionDragFiles(entity_type, what, entities):
	import datetime
	from qshot import Path
	from qshot.filesys.version_path import extract_path
	i = 0

	if isinstance(entities, dict):
		entities = [entities]
	files, passes, deferred = [], [], []
	for entity in entities:
		if entity_type in ('Shot', 'Version', 'Take'):
			if entity_type in ('Shot', 'Take'):
				version = entity.get('version_latest')
			else:
				version = entity

		if not version:# or version=='deferred_load':
			return
		if version=='deferred_load':
			deferred.append(entity)

		elif what == 'movie':
			#if 'path_movie' not in version:
			#	qshot.RAISE_HELL("'path_movie' not in version")
			if version.get('path_movie'):
				files.append(extract_path(version, movie=True))

		elif what in ('imageSequence_firstFrame',
					  'imageSequence_firstFrame_fullres',
					  'imageSequence_parentFolder'):
			path = version_path.extract_path(version, fullres=what=='imageSequence_firstFrame_fullres')
			if what=='imageSequence_parentFolder':
				files.append(path.parent)
			else:
				files.append(version['path_proxy'] % version['source_in'])

		elif what == 'imageSequence_parentFolder':
			if version['path_proxy']:
				parent = Path(version['path_proxy']).parent
				if parent.exists():
					files.append(parent.str).a

		elif what.startswith('thumbnail'):
			if 'thumbnail' not in version or version['thumbnail']=='not_extracted':
				try:
					version['thumbnail'] = qshot.thumbnail.extract_thumbnail(version)
				except:
					return
			if not version['thumbnail']:
				return
			thm = version['thumbnail']
			size = int(what.split('_')[1])
			files.append(thm['thumbnail_path'] % size)
		else:
			raise Exception('Unknown what: %s' % what)
	if not files and deferred:
		raise Exception('Trying to drag entities with deferred versions')
	return files

class DragDropOptionsDialog(QtGui.QDialog):
	dragTypes = ('movie', 'nukeReadNode',
				 'thumbnail_240', 'thumbnail_320', 'thumbnail_720',
				 #'imageSequence_firstFrame_fullres',
				 #'imageSequence_firstFrame',
				 #'imageSequence_parentFolder'
				 )
	def __init__(self, parent):
		super(DragDropOptionsDialog, self).__init__(parent)
		self.setWindowTitle("Drag'n Drop")
		self.setWindowIcon(qicons.icons.hand.QIcon)
		import qshot.gui.ui.dragDropOptions_ui as ui
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)
		self.gui.nukeReadNode.setDisabled(True)

	def showEvent(self, event):
		for ent in ('Shot','Version'):
			for x in self.dragTypes:
				if _DRAGDROP_GLOBAL_PREFS_HACK[ent] == x:
					widget = getattr(self.gui, x)
					if widget:
						widget.setChecked(True)
		super(DragDropOptionsDialog, self).showEvent(event)

	def accept(self):
		for ent in ('Shot','Version'):
			for x in self.dragTypes:
				widget = getattr(self.gui, x)
				if widget.isChecked():
					_DRAGDROP_GLOBAL_PREFS_HACK[ent] = x
		super(DragDropOptionsDialog, self).accept()
