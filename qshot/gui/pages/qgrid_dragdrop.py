from qshot import Path
from qshot import api
import qshot.thumbnail
import qshot.gui.pages.entity_page as entity_page


from qshot.gui.main_config import DRAGDROP_HACK_USJA_BUSJA as dragOptions
dragOptions.update({'Shot':    'nukeReadNode',
                    'Version': 'nukeReadNode'})

if 1:
	def pageHandleDrop(self, view, receivingRow, dropped):
		"""Handle dropped thumbnail"""
		isinstance(self, entity_page.EntityPage)
		if not dropped:
			self._log.warn('%sPage received drop, but it was empty' % self.page_type)
			return

		if receivingRow['entity_type']=='Shot' and dropped['entity_type']=='Asset':
			import qshot.entities.shot.page.shot_actions as shot_actions
			shot_actions.addAssets(self, receivingRow, dropped['droppedEntities'])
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

		if self.page_type == '____Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			# Drag'n drop a file from an image sequence - or a movie - to create
			# a Version. Broken and unsupported
			import qshot.entities.version.scan_folders4 as scan
			self._log.info('Doing version dragndrop hack')
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0]['id'],
						                          dropped):
				self.reloadGridFromPage('Version _on_received_drop')
			return

		##if dropped[0].startswith('qshot_drag'):
		##	self._log.debug('Received Qshot dragndrop hack - %s' % dropped[0])
		##	dropped[0] = eval(dropped[0].split('|')[-1])
		##	dropped[0] = dropped[0][0]['path']

		# Appearently we had some code here for adding movies, but that was
		# deprecated milennias ago
		##if any([Path(f).filetype!='image' for f in dropped['droppedFiles']]):
		##	# c:\qvisten_pipeline\qshot-dev\qshot\thumbnail\_deprecated\deprecated_2014-16.py
		##	# def SAVE_MOVIE(entity_type, entity, movie, commit=True, set_frame_length=False):
		##	self._log.warn('Dropped a movie')
		##	self.show_error('Images only, thank you')
		##	return

		if self.page_type in ('Asset', 'User', 'AssetFile'):
			w,h, fit = 320, 320, 'square' # Get this from config
		else:
			w,h, fit = 320, 180, '16:9'

		self._log.debug('Create thumbnail from dropped image')
		import qshot.thumbnail as thm
		args = dict(projectname = self.projectname,
		            entity_type = self.page_type,
		            entity_id = receivingRow['id'],
		            source = dropped['droppedFiles'][0],
		            fit = fit,
		            error_callback = lambda *x: self.app18.gui.show_error(*x),
		            target_width = w,
		            target_height = h)
		thumbnail_data = thm.create_from_drop(**args)
		self.pageGrid.gridUpdater.updateThumbnail(receivingRow['id'],  thumbnail_data)

	def galleryPage_receiveDrop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		# Moved from C:\qvisten_pipeline\qshot-dev\qshot\entities\assetfile\page\assetfile_page.py
		isinstance(self, entity_page.EntityPage)

		try:
			self._log.info('Handle drop of %s' % dropped)
		except Exception as err:# FIXME UnicodeError
			self._log.RAISE(err)

		# FIXME: Complete chaos with how the different dragdrop methods are called
		if isinstance(dropped, dict):
			self._log.warn('`dropped` argument is dict; expected list of strings')
			dropped = dropped['droppedFiles']
		else:
			self._log.warn('`dropped` argument is list of strings - usually get dict')

		import qshot
		import qshot.config as CONFIG
		import qshot.projectpaths.hacks as prp_hacks
##		import qshot.api.gallery as api_gallery

		if not dropped:
			self._log.warn('%sPage received drop, but it was empty' % self.page_type)
			return

		if prp_hacks.is_unc_path(dropped[0]):
			self.show_error((r"Can't use UNC paths (\\qfile02, etc). "
			                 "Only drive letter paths (C:, N:, etc) allowed"), 'Error')
			return
		link_type = self.get_filters('_on_received_drop').get('link_type')

		if not self.config_page['is_subtab']\
		   and not (link_type == 'Project'\
		            or self.widget.topLevelWidget().currentPage().page_type == 'Overview'):
			things = ['images','movies'][any([x in dropped[0].lower()
			                                  for x in ('.mov','.mp4','.m4v','.mpg','mpeg','.avi')])]
			message =  ('Cannot add %s to the main Gallery page, since Qshot needs \n'
			            'to know what entity to add it to.\n\n'
			            'Please go to the Asset or Task page and add %s to\n'
			            'the item they should belong to') % (things,things)
			self.show_error(message, 'Error')
			return

		if (not self._parentEntities or len(self._parentEntities) != 1)\
		   and not link_type == 'Project':
			ent = self.page_type.lower()
			message =  ('No %s' % ent) if len(self._parentEntities)==1 else ('Multiple %ss'%ent)
			message += (' selected.\n'
			            'Select a single %s before adding files') % ent
			self.app18.gui.show_error(message, 'Can\'t add item')
			return

		if link_type=='Project':
			if isinstance(self.config_page['project'], dict):
				entity = self.config_page['project'].copy()
			else:
				entity = self.config_page['project'].__dict__.copy()
			entity.update({'entity_type': 'Project',
			               'projectname': entity['name']})
		else:
			entity = self._taskpage_bugfix()[0]
		self._log.debug('Entity: %s' % qshot._entity_hash(entity))

		added, exists, message = \
		    api.gallery.create_galleryitem(entity, dropped,
		                                   type=self.step.capitalize(),
		                                   errors='strict',
		                                   caller='GalleryPage._on_received_drop > ')
		self._deprecated_showPopup([message])

		if self.step:
			# when loaded from TaskPage, we automatically set step (NO, type for now)
			# to parent task's step. We add the current step to AssetFileTypes so that
			# it'll show up in filter combo and contextmenu
			# TODO: Absurd to do this here
			self._log.debug('Auto set step')
			import qshot.entities.assetfile.page.assetfile_types as assetfile_types
			assetfile_types.AssetFileTypes.add_item(
			    entity['projectname'], self.step.capitalize())

		# Load from new and updated entities and inject into grid
		if added:
			# Inject the new item, using the standard reader methods for the Assetfile
			# page. We need to fetch a few linked columns as well - as defined by
			# the grid schema, so it's not sufficient to just inject the data
			# returned from `api.gallery.create`
			ids = [x['id'] for x in added]
			cond = {
			    'conditions': {
			        'conditions': [['id', 'is', [x['id'] for x in added]]],
			        'operator': 'and'}}
			self.pageGrid.LOADER.load17(cond, injectRows2018=True,
			                            caller='galleryPage_receiveDrop')
		else:
			self._log.info('Nothing added')


	def __EntityPage_mainWidget_on_received_drop(self, view, cell, dropped): # anchor
		"""Handle dropped thumbnail"""
		isinstance(self, entity_page.EntityPage)
		if self.page_type == 'Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			import qshot.entities.version.scan_folders4 as scan
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0],
			                                      dropped):
				self.pageGrid.reload('Version _on_received_drop')
			return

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

ELIAS_DEEP = """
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

SM_QREAD = """
qRead2 {
 inputs 0
 name qread_anim1_x1
 label "\[value q_layer] t\[value q_take] x\[value q_exposure] v\[value q_version]"
 note_font Verdana
 selected true
 xpos 2929
 ypos -326
 postage_stamp true
 file G:/solan3/footage/q012.7/shots/q012.7_s077.5/plate/anim1_t1/v002/q012.7_s077.5_anim1_t1_X1_v002.%04d.exr
 format "2103 1401 0 0 2103 1401 1 solan"
 proxy G:/solan3/footage/q012.7/shots/q012.7_s077.5/plate/anim1_t1/v002/q012.7_s077.5_anim1_t1_X1_v002.%04d.jpeg
 proxy_format 0
 last 132
 frame ""
 auto_alpha true
 q_custom ""
 q_footage_loaded true
}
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
		footage = sourcedata['path_fullres'].replace('-beauty', '-%s'%rpass).replace('\\','/')

		if sourcedata['projectname']:
			if sourcedata['step'] == 'shoot':
				footage = sourcedata['path_proxy'].replace('.jpg','.cr2')
			if sourcedata['step'] == 'comp':
				format = "1998 1080 0 0 1998 1080 1 "
			else:
				format = "2103 1401 0 0 2103 1401 1 "
		else:
			format = "1440 811 0 0 1440 811 1 "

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
						readnode = ELIAS_DEEP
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
			print entry
			nuke_readNode_text.append(entry)
			print entry

	mimeData.setText('\n'.join(nuke_readNode_text))


from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons

def _setupVersionDragFiles(entity_type, what, entities):
	import datetime
	from qshot import Path
	i = 0

	if isinstance(entities, dict):
		entities = [entities]
	files, passes = [], []
	for entity in entities:
		if entity_type in ('Shot', 'Version', 'Take'):
			if entity_type in ('Shot', 'Take'):
				version = entity.get('version_latest')
			else:
				version = entity

		if not version:
			return

		if what == 'imageSequence_firstFrame':
			if version['path_proxy']:
				files.append(version['path_proxy'] % version['source_in'])
			elif version['path_fullres']:
				files.append(version['path_fullres'] % version['source_in'])

		elif what == 'imageSequence_firstFrame_fullres':
			if version['path_fullres']:
				files.append(version['path_fullres'] % version['source_in'])
			elif version['path_proxy']:
				files.append(version['path_proxy'] % version['source_in'])

		elif what == 'imageSequence_parentFolder':
			if version['path_proxy']:
				parent = Path(version['path_proxy']).parent
				if parent.exists():
					files.append(parent.str)

		elif what.startswith('thumbnail'):
			if 'thumbnail' not in version:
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
	return files

class DragDropOptionsDialog(QtGui.QDialog):
	def __init__(self, parent):
		super(DragDropOptionsDialog, self).__init__(parent)
		self.setWindowTitle("Drag'n Drop")
		self.setWindowIcon(qicons.icons.hand.QIcon)
		import qshot.ui.dragDropOptions_ui as ui
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)

		('nukeReadNode', 'thumbnail_240', 'thumbnail_320', 'thumbnail_720',
				              'imageSequence_firstFrame',
		                      'imageSequence_firstFrame_fullres',
				              'imageSequence_parentFolder')


	def showEvent(self, event):
		for ent in ('Shot',):
			for x in ('nukeReadNode', 'thumbnail_240', 'thumbnail_320', 'thumbnail_720',
			          'imageSequence_firstFrame_fullres',
			          'imageSequence_firstFrame', 'imageSequence_parentFolder'):
				if dragOptions['Shot'] == x:
					widget = getattr(self.gui, '%s_%s' % (ent, x))
					if widget:
						widget.setChecked(True)
		super(DragDropOptionsDialog, self).showEvent(event)

	def accept(self):
		for ent in ('Shot',):
			for x in ('nukeReadNode', 'thumbnail_240', 'thumbnail_320', 'thumbnail_720',
			          'imageSequence_firstFrame', 'imageSequence_parentFolder'):
				widget = getattr(self.gui, '%s_%s' % (ent, x))
				if widget.isChecked():
					dragOptions[ent] = x
		print dragOptions
		super(DragDropOptionsDialog, self).accept()