__all__ = ['DragDropDialog', '_dragFile', '_dragToNuke']

from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons
from qshot.gui.main_config import DRAGDROP_HACK_USJA_BUSJA as dragOptions


##class DragHandler(object):
##    """
##    Setup mimedata with various things, depending on which entity type is beig dragged.
##    This is QShot specific, and so doesn't really belong inside QGrid, but we'll clean that up later.
##    """
##	# code still resides in view.py
##	def __init__(self, view, slected, indexAt):
##		pass
##
##	def handleShot(self):
##		pass
##
##	def handleVersion(self):
##		pass
##
##	def handleMovie(self):
##		pass


def _dragToNuke(entity_type, sourcedata, mimeData):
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


def _dragFile(entity_type, what, entities, mimeData):
	import datetime
	from qshot import Path
	i = 0
	thumbnails = []
	if isinstance(entities, dict):
		entities = [entities]
	passes = []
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
				thumbnails.append(version['path_proxy'] % version['source_in'])
		elif what == 'imageSequence_parentFolder':
			if version['path_proxy']:
				parent = Path(version['path_proxy']).parent
				if parent.exists():
					thumbnails.append(parent.str)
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
			thumbnails.append(thm['thumbnail_path'] % size)
		else:
			raise Exception('sdksdjksjjskdjskdjs')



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



	mimeData.setUrls(map(QtCore.QUrl.fromLocalFile, thumbnails))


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