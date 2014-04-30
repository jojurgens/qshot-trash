
import cPickle
from qshot.qt import QtGui, QtCore, Qt
from qshot import Path


"""
import nukescripts.drop
nukescripts.drop._gDropDataCallbacks
nukescripts.drop.addDropDataCallback(doDrop)


def doDrop(*x):
    pri nt 'did drop', x
    return True
"""


def _startDragging(self, event):
	indexAt = self._drag['indexAt']

	selectedIndexes = self.getSelectedIndexes()
	if indexAt.row() not in [x.row() for x in self.getSelectedIndexes()]:
		print 'SELECT DRAG ROW', indexAt.row()
		itemAt = indexAt.internalPointer()
		if not itemAt:
			self.stopDrag()
			return
		indexes = [indexAt]
		slected = [itemAt.sourceData()]
	else:
		indexes = self.getSelected()
		slected = [x.sourcedata for x in indexes]
	print 'dragging %i files' % len(slected)

	isWithinDragArea = True
	if 1:#(event.button() == Qt.LeftButton and isWithinDragArea):
		pixmap = _getDragImage(self, slected, indexAt)
		mimeData = QtCore.QMimeData()

		# set pickled row data. This is used when
		sourcedata = indexAt.internalPointer().sourceData()
		sourcedata = sourcedata.copy()

		for k, v in sourcedata.items():
			if v is None or isinstance(v, dict):
				continue
			if isinstance(v, Path):
				sourcedata[k] = unicode(v)
			elif not isinstance(v, (basestring, int, float)):
				sourcedata[k] = unicode(v)

		try:
			mimeData.setData('application/qgrid_dragdrop', cPickle.dumps(sourcedata))
		except:
			mimeData.setData('dragSource', str(id(self)))

		# maya
		data = sourcedata
		if data['entity_type'] == 'Version':
			i = 0
			reads = []
			passes = []
			if data['_render_passes']:
				passes = data['_render_passes'].split(',')
			passes.append('beauty')
			for rpass in passes:
				layer = ''
				if data['layer']:
					layer = data['layer']+'_'
				entry = '''Read [[
				             inputs 0
				             file {file}
				             format "1440 811 0 0 1440 811 1 "
				             first {first}
				             last {last}
				             origfirst {first}
				             origlast {last}
				             origset true
				             name {code}
				             selected true
				             xpos {i}
				             ypos 50
				    ]]'''.format(
				             file = data['path_fullres'].replace('-beauty', '-%s'%rpass).replace('\\','/'),
				             first = data['source_in'],
				             last = data['source_out'],
				             code = 'Read_%s%s-%s' % (data['name'], layer, rpass),
				             i = i)
				entry = entry.replace('[[', '{')
				entry = entry.replace(']]', '}')
				entry = entry.replace('\n','').replace('\t','')
				while '  ' in entry:
					entry = entry.replace('  ', ' ')
				i += 150
				reads.append(entry)
				print entry
			mimeData.setText('\n'.join(reads))


		else:
			operation = 'reference'
			paths = []
			entity_type = slected[0]['entity_type']
			if entity_type=='Shot':
				slected = [slected[0]]
				operation = 'open'

			paths = _getDragFiles(self, entity_type, slected)

			if not paths:
				return

			if any([e['error'] for e in paths]):
				self.showPopupMessage(
			        '<br>'.join([e['error'] for e in paths if e['error']]),
			        showWhileMouseDown = True,
			        timeout = 1000,
			        pos = event.pos()
			    )

			# for assets, use custom drag metadata format, in order to drag drop assets into Maya
			# TODO: Different drag options for shots/seqs: Maya Nuke Premiere etc
			if entity_type in ('Asset', 'Shot'):
				paths = 'qshot_drag|%s|%s||%s' % (entity_type, operation, paths)
				mimeData.setUrls([QtCore.QUrl.fromLocalFile(paths)])
			else:
				# two different path keys around here - path and filepath
				paths = [p.get('path', p.get('filepath')) for p in paths]
				urls = map(QtCore.QUrl.fromLocalFile, paths)
				mimeData.setUrls(urls)
			#    r"P:\fjordland\fjordland_alver\footage\q001.0_alvefilm2013\q001.0_s002.0\output_comp\v003\q001.0_s002.0_comp_v003.0325.png")])

		# create the drag
		drag = QtGui.QDrag(self)
		drag.setMimeData(mimeData)
		drag.setPixmap(pixmap)

		dropAction = drag.exec_(QtCore.Qt.CopyAction, QtCore.Qt.CopyAction)

	else:
		event.ignore()


def _getDragPath(self, x):
	filepath = ''
	entity_type = x['entity_type']
	code = x['code']
	if entity_type=='Asset':
		filepath = x['path_ref']
		if not filepath:
			return
		if filepath and '/' not in filepath:
			# new/old style
			filepath = '{path_root}/{path_ref}'.format(**x)

	elif entity_type=='Assetfile':
		filepath = x['path']

	elif entity_type == 'Shot':
		scene_id = x['scene_id']
		if scene_id:
			from qshot.sql.model import Scene
			scene = Scene.find_one(Scene.id == scene_id)
			filepath = 'N:/footage/%s/anim/%s_anim.ma' \
		        % (scene.seqname, scene.code)

	return filepath

def _getDragFiles(self, entity_type, slected):
	paths = []
	for x in slected:
		filepath = Path(_getDragPath(self, x))
		entry = {'entity_type': entity_type,
	             'error': '',
	             'filepath': unicode(filepath),
	             'path': unicode(filepath)}

		if not filepath or filepath=='.':
			entry['error'] = ("<b>%s:</b> No master file." % x['code'])
			#self.showPopupMessage(entry['error'])
			#return

		elif not Path(filepath).exists():
			#pos = self.mapToGlobal(self.cursor().pos())
			#self.showPopupMessage(
			entry['error'] = ("<b>%s:</b> File not found." % x['code'])
			#return

		elif Path(filepath).size_bytes()==0:
			entry['error'] = ("<b>%s:</b> File is 0 kb." % x['code'])
			#return

		#else:
		#	entry['path'] = unicode(filepath)

		if entity_type=='Asset':
			entry['namespace'] = x['code']
		#if not filepath:
		paths.append(entry)
	return paths


def _getDragImage(self, slected, indexAt):
	visualRect = self.visualRect(indexAt)
	if isinstance(self, QtGui.QTreeView) and self.header().isVisible():
		visualRect = QtCore.QRect(visualRect.x(),
	                              visualRect.y() + self.header().height(),
	                              visualRect.width(),
	                              visualRect.height())# + self.header().height())

	pixmap = QtGui.QPixmap.grabWidget(self, visualRect)

	#// paints a midget of icon2 onto icon1
	#icon2 = icon2.scaled(QSize(12,12),Qt::KeepAspectRatio, Qt::SmoothTransformation);
	if len(slected)>1:
		painter = QtGui.QPainter(pixmap)
		#painter.setCompositionMode(painter.CompositionMode_DestinationIn)
		#painter.fillRect(pixmap.rect(), QtGui.QColor(10, 110, 220, 200))
		r = pixmap.rect()
		painter.fillRect(pixmap.rect(), QtGui.QColor(110, 110, 110, 210))
		paintRect = QtCore.QRect(r.x(), r.y(), r.width()+30, r.height()+30)
		#painter.setcol
		painter.drawText(r,
	                     Qt.AlignLeft | Qt.AlignBottom, '%i files' % len(slected))
		#painter.fillRect(paintRect, QtGui.QColor(220, 220, 220, 223))
		painter.end()
	return pixmap