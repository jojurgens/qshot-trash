from qshot import Path
from qshot.core import extract_thumbnail
import qshot.gui.pages.entity_page as pag

if 1:
	def entityPage_receiveDrop(self, view, receivingRow, dropped):
		"""Handle dropped thumbnail"""
		isinstance(self, pag.EntityPage)
		if not dropped:
			self._log.warn('%sPage received drop, but it was empty' % self.page_type)
			return
		##if not isinstance(dropped, (list, tuple)):
		##	dropped = [dropped]

		if receivingRow['entity_type']=='Shot' and dropped['entity_type']=='Asset':
			import qshot.entities.shot.page.shot_actions as shot_actions
			shot_actions.addAssets(self, receivingRow, dropped['droppedEntities'])
			return

		if self.page_type=='Asset':
			# Handle dropping asset folders, Maya files etc on asset
			import qshot.gui.actions as actions
			result = actions.DragDropToAsset(self, receivingRow['id'],
			                                 dropped['droppedFiles']
			                                 ).execute()
			if result:
				return

		if self.page_type == '____Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			import qshot.entities.version.scan_folders4 as scan
			self._log.info('Doing version dragndrop hack')
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0]['id'],
						                          dropped):
				self.reloadGridFromPage('Version _on_received_drop')

			# 2.6.6:
			"""entity = self.SUBTAB_PARENT_ENTITIES_HACK[0]
			folders = []
			dropped = map(Path, dropped)
			for x in dropped:
				if x.isfile():
					folders.append(x.parent)
				else:
					folders.append(x)
			for x in folders:
				scan._VERSION_DROP_HACK_(entity, x)
				self.reloadGridFromPage('Version _on_received_drop')
			"""
			return

		##if dropped[0].startswith('qshot_drag'):
		##	self._log.debug('Received Qshot dragndrop hack - %s' % dropped[0])
		##	dropped[0] = eval(dropped[0].split('|')[-1])
		##	dropped[0] = dropped[0][0]['path']

		if self.page_type=='Asset':
			# 2.6.6 - Old code for setting root paths on asset:
			"""
			if any([dropped[0].endswith(x) for x in ('.ma','.mb','.blend','.obj','.ztl')]):
				from qshot.sql.model import Asset
				ass = Asset.find_one(Asset.rowDict['id']==rowDict['id'])
				ass.path_ref = dropped[0]
				if not ass.path_root:
					ass.path_root = Path(dropped[0]).parent
				Asset.commit()
				self.reloadGridFromPage(caller='_on_received_drop')
				return
			elif Path(dropped[0]).isdir():
				from qshot.sql.model import Asset
				ass = Asset.find_one(Asset.rowDict['id']==rowDict['id'])
				ass.path_root = Path(dropped[0])
				Asset.commit()
				self.reloadGridFromPage(caller='_on_received_drop')
				return
			"""
			pass

		if any([Path(f).filetype!='image' for f in dropped['droppedFiles']]):
			# Appearently we had some code here for adding movies, but that was
			# deprecated milennias ago
			# c:\qvisten_pipeline\qshot-dev\qshot\thumbnail\_deprecated\deprecated_2014-16.py
			# def SAVE_MOVIE(entity_type, entity, movie, commit=True, set_frame_length=False):
			self._log.warn('Dropped a movie')
			self.show_error('Images only, thank you')
			return

		if self.page_type in ('Asset', 'User', 'AssetFile'):
			w,h, fit = 320, 320, 'square' # Get this from config
		else:
			w,h, fit = 320, 180, '16:9'

		self._log.debug('Create thumbnail from dropped image')
		import qshot.thumbnail_party as thm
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
		isinstance(self, pag.EntityPage)
		try:
			self._log.info('Handle drop of %s' % dropped)
		except Exception as err:# FIXME UnicodeError
			self._log.RAISE(err)

		import qshot
		import qshot.config as CONFIG
		import qshot.api.gallery as api_gallery

		if not dropped:
			self._log.warn('%sPage received drop, but it was empty' % self.page_type)
			return

		if not api_gallery.check_unc(dropped[0]):
			self.show_error((r"Can't use UNC paths (\\qfile01, etc). "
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

		if (not self.current_entities or len(self.current_entities) != 1)\
		   and not link_type == 'Project':
			message =  ['No asset','Multiple assets'][len(self.current_entities)>1] + ' selected.\n'
			message += 'Select a single asset before adding files'
			self.app18.gui.show_error(message, 'Nope, can\'t do, sorry')
			return

		if link_type=='Project':
			entity = self.config_page['project'].__dict__.copy()
			entity.update({'entity_type': 'Project',
			               'projectname': entity['name']})
		else:
			entity = self._taskpage_bugfix()[0]
		self._log.debug('Entity: %s' % qshot.entity_hash(entity))

		added, exists, message = api_gallery.create(entity, dropped,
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
			# returned from `api_gallery.create`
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
		isinstance(self, pag.EntityPage)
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


def __qgrid_drag_to_nuke(entity_type, entities, mimeData):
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
			#if projectname == 'solan2':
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


# Not sure if this is needed (from 2.6.6)
from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons
def __qgrid_dragFile(entity_type, what, entities, mimeData):
	import datetime
	from qshot import Path
	i = 0
	files = []
	if isinstance(entities, dict):
		entities = [entities]
	passes = []
	for entity in entities:
		if entity_type=='movieDrop':
			files.append(entity['_files'][0])
			continue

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
			#version = entity['version_latest']
			if 'thumbnail' not in version:
				try:
					version['thumbnail'] = extract_thumbnail(version)
				except:
					return
			if not version['thumbnail']:
				return
			thm = version['thumbnail']
			size = int(what.split('_')[1])
			files.append(thm['thumbnail_path'] % size)
		else:
			raise Exception('sdksdjksjjskdjskdjs')
	mimeData.setUrls(map(QtCore.QUrl.fromLocalFile, files))



##	if entity_type=='Shot':
##		version = sourcedata['version_latest']
##		if not version:
##			return
##		if 'thumbnail' not in version:
##			try:
##				version['thumbnail'] = extract_thumbnail(version)
##			except:
##				return
##		thm = version['thumbnail']
##		thumbnails.append(thm['thumbnail_path'] % 240)
##	else:
##		raise Exception('sdksdjksjjskdjskdjs')





from qshot.gui.main_config import DRAGDROP_HACK_USJA_BUSJA as dragOptions
dragOptions.update({'Shot':    'nukeReadNode',
                    'Version': 'nukeReadNode'})

class DragDropDialog(QtGui.QDialog):
	def __init__(self, parent):
		super(DragDropDialog, self).__init__(parent)
		self.setWindowTitle("Drag'n Drop")
		self.setWindowIcon(qicons.icons.hand.QIcon)
		import qshot.ui.dragDropOptions_ui as ui
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)

	def showEvent(self, event):
		for ent in ('Shot',):
			for x in ('nukeReadNode', 'thumbnail_240', 'thumbnail_320', 'thumbnail_720',
			          'imageSequence_firstFrame', 'imageSequence_firstFrame_fullres',
			          'imageSequence_parentFolder'):
				if dragOptions['Shot'] == x:
					widget = getattr(self.gui, '%s_%s' % (ent, x))
					widget.setChecked(True)
		super(DragDropDialog, self).showEvent(event)

	def accept(self):
		for ent in ('Shot',):
			for x in ('nukeReadNode', 'thumbnail_240', 'thumbnail_320', 'thumbnail_720',
			          'imageSequence_firstFrame', 'imageSequence_firstFrame_fullres',
			          'imageSequence_parentFolder'):
				#widget = self.gui.__dict__['%s_%s' % (ent, x)]
				widget = getattr(self.gui, '%s_%s' % (ent, x))
				if widget.isChecked():
					dragOptions[ent] = x
		print dragOptions
		super(DragDropDialog, self).accept()


##						message = ('Using this option is the equivalent to moving a file or folder in Windows.\n'
##						           'Use this to drag images/image sequences into Nuke, Hiero or Rv
##						reply = QtGui.QMessageBox.question(self,
##		                        title, message,
##		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##		                        QtGui.QMessageBox.No)
