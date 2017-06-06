from qshot import Path

if 1:
	def entityPage_receiveDrop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		if not dropped:
			print 'EntityPage received drop, but it was empty'
			return
		print 'EntityPage received drop:',dropped
		if self.page_type == 'Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			import qshot.entities.version.scan_folders4 as scan
			# 3.0:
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

		#self.__log.debug('')
		if hasattr(cell, '_rowSourceData'):
			sourcedata = cell._rowSourceData
		else:
			sourcedata = cell.sourcedata
		id = sourcedata['id']

		if dropped[0].startswith('qshot_drag'):
			dropped[0] = eval(dropped[0].split('|')[-1])
			dropped[0] = dropped[0][0]['path']

		if self.page_type=='Asset':
			import qshot.gui.actions as actions
			if actions.DragDropToAsset(self, id, dropped).execute():
				return
			# 2.6.6:
			"""
			if any([dropped[0].endswith(x) for x in ('.ma','.mb','.blend','.obj','.ztl')]):
				from qshot.sql.model import Asset
				ass = Asset.find_one(Asset.id==id)
				ass.path_ref = Path(dropped[0]).name
				if not ass.path_root:
					ass.path_root = Path(dropped[0]).parent
				Asset.commit()
				self.reloadGridFromPage(caller='_on_received_drop')
				return
			elif Path(dropped[0]).isdir():
				from qshot.sql.model import Asset
				ass = Asset.find_one(Asset.id==id)
				ass.path_root = Path(dropped[0])
				Asset.commit()
				self.reloadGridFromPage(caller='_on_received_drop')
				return
			"""

		if any([Path(f).filetype!='image' for f in dropped]):
			if self.page_type in ('Sequence', 'Shot', 'Asset'):
				try:
					qshot.thumbnail_butthurt.SAVE_MOVIE(self.page_type, id, dropped[0])
				except Exception as err:
					self.show_error(err.message)
					return
				# show message
				warnings.warn('self.widget.signal_show_info_popup')
##				self.widget.signal_show_info_popup.emit("Added %s to %s '%s'"\
##				                                        % (Path(dropped[0]).name, sourcedata['entity_type'].lower(),
##				                                           sourcedata['code']), 3000)
				self.reloadGridFromPage('_on_received_drop')
				return
			else:
				self.show_error('Images only, thank you')
				return

		# all types support thumbnail, yes?
		if self.page_type in ('Asset','User','AssetFile'):
			w,h, fit = 320, 320, 'square'
		else:
			w,h, fit = 320, 180, '16:9'


		import qshot.thumbnail_party as thumbnail_party
		thumbnail_party.create_from_drop(projectname = self.projectname,
				                         entity_type = self.page_type,
				                         entity_id = id,
				                         source = dropped[0],
				                         fit = fit,
				                         error_callback = lambda *x: self.show_error(*x),
				                         target_width = w,
				                         target_height = h)
		self.reloadGridFromPage(caller='_on_received_drop')


	def galleryPage_receiveDrop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		# Moved from C:\qvisten_pipeline\qshot-dev\qshot\entities\assetfile\page\assetfile_page.py
		#self.__log.debug('')
		import qshot.config as CONFIG
		import qshot.api.gallery as api_gallery

		if not dropped:
			raise qshot.ArgumentError('dropped is %s' % dropped)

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
			self.show_error(message, 'Nope, can\'t do, sorry')
			return

##		try:
##			#self.__log.info(u'Received drop: %s' % unicode(dropped))
##		except:# FIXME UnicodeError
##			self._log.info('Received drop')
		# todo: receive cell or index?

		if link_type=='Project':
			entity = self.config_page['project'].__dict__.copy()
			entity.update({'entity_type': 'Project',
			               'projectname': entity['name']})
		else:
			entity = self._taskpage_bugfix()[0]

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
			import qshot.entities.assetfile.page.assetfile_types as assetfile_types
			assetfile_types.AssetFileTypes.add_item(
			    entity['projectname'], self.step.capitalize())

		#self.load(self.current_entities, force=True, clear=False)
		self.loadManager.megaLoad(force=True, clear=False, load_secret='ked9e3jd')
		self.GRID.select_rows_by_id([x.id for x in added], emit_selection_changed=True)


	def EntityPage_mainWidget_on_received_drop(self, view, cell, dropped): # anchor
		"""Handle dropped thumbnail"""
		if self.page_type == 'Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			import qshot.entities.version.scan_folders4 as scan
			reload(scan)
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0],
			                                      dropped):
				self.GRID.reload('Version _on_received_drop')
			return


def qgrid_drag_to_nuke(entity_type, sourcedata, mimeData):
	i = 0
	nuke_readNode_text = []
	passes = []
	if isinstance(sourcedata, list):
		sourcedata = sourcedata[0] # TODO 2015-08-28: should be able to drag more than one
	if entity_type=='Shot':
		sourcedata = sourcedata['version_latest']
		if not sourcedata:
			return
		if sourcedata['projectname'] == 'solan2':
			passes = ['X1']
		else:
			passes = ['beauty']
	else:
		if sourcedata['projectname'] == 'solan2':
			passes = ['X1']
		else:
			passes = sourcedata['_render_passes'] or ''
			passes = passes.split(',')
			if 'beauty' not in passes:
				passes.append('beauty')

	for rpass in passes:
		if sourcedata['step']=='animatic' and 'solan' in sourcedata['projectname']:
			return
		footage = sourcedata['path_fullres'].replace('-beauty', '-%s'%rpass).replace('\\','/')
		layer = ''
		if sourcedata['layer']:
			layer = sourcedata['layer']+'_'

		# @project_config
		if sourcedata['projectname']:
			if sourcedata['step'] == 'shoot':
				footage = sourcedata['path_proxy'].replace('.jpg','.cr2')
			if sourcedata['step'] == 'comp':
				format = "1998 1080 0 0 1998 1080 1 "
			else:
				format = "2103 1401 0 0 2103 1401 1 "
		else:
			format = "1440 811 0 0 1440 811 1 "


		#   format "1440 811 0 0 1440 811 1 "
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
	                 #code = 'Read_%s%s-%s' % (sourcedata['name'], layer, rpass),
	                 code = sourcedata['code'],
	                 i = i)
		entry = entry.replace('[[', '{')
		entry = entry.replace(']]', '}')
		entry = entry.replace('\n','').replace('\t','')
		while '  ' in entry:
			entry = entry.replace('  ', ' ')
		i += 150
		nuke_readNode_text.append(entry)
		print entry

	mimeData.setText('\n'.join(nuke_readNode_text))


# Not sure if this is needed (from 2.6.6)
from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons
def qgrid_dragFile(entity_type, what, entities, mimeData):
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
		elif what == 'imageSequence_parentFolder':
			if version['path_proxy']:
				parent = Path(version['path_proxy']).parent
				if parent.exists():
					files.append(parent.str)
		elif what.startswith('thumbnail'):
			#version = entity['version_latest']
			if 'thumbnail' not in version:
				try:
					version['thumbnail'] = eval(version['_thumbnail'])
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
##				version['thumbnail'] = eval(version['_thumbnail'])
##			except:
##				return
##		thm = version['thumbnail']
##		thumbnails.append(thm['thumbnail_path'] % 240)
##	else:
##		raise Exception('sdksdjksjjskdjskdjs')





from qshot.gui.main_config import DRAGDROP_HACK_USJA_BUSJA as dragOptions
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
			          'imageSequence_firstFrame', 'imageSequence_parentFolder'):
				if dragOptions['Shot'] == x:
					widget = getattr(self.gui, '%s_%s' % (ent, x))
					widget.setChecked(True)
		super(DragDropDialog, self).showEvent(event)

	def accept(self):
		for ent in ('Shot',):
			for x in ('nukeReadNode', 'thumbnail_240', 'thumbnail_320', 'thumbnail_720',
			          'imageSequence_firstFrame', 'imageSequence_parentFolder'):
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
