import os
from qshot.qt import QtGui, QtCore
Qt = QtCore.Qt
import qshot.qgrid._dependencies.window2 as qtwindow
import qshot.qt.icons as qicons
from qshot.config import fieldnames as f


class FootagePanel(qtwindow.Dialog):
	def __init__(self, parent, title='Info', app_id=None, **discard):
		super(FootagePanel, self).__init__(parent, buttons=False)
		#self.setTitle(Title)
		self._app_id = app_id
		self.thumbnails = []

	def update(self, rows):
		data = []
		resources = []
		for row in rows:
			thumbnail = row.treeItemx.get('thumbnail')['value']
			try:
				summary = row.treeItemx.get(f.version_path)['value']['summary']
			except:
				try:
					summary = row.sourcedata.get(f.current_version, {}).get('summary')
				except:
					summary = 'error 03030'

			#pixmap = QPixmap(thumbnail % 128)
			if thumbnail=='Loading...':
				url = ''
			else:
				url = 'file:///%s' % thumbnail % 240

			text = ('<table><tr><td><img src="%s"> </td><td width=10></td><td>%s</td></tr></table>'\
				    % (url, summary))
			data.append(text)
		text = '<br><hr>'.join(data)

		self.textBox.setText(text)



class TakePanel(qtwindow.Dialog):
	play_take = QtCore.pyqtSignal(unicode)
	play_take_versions = QtCore.pyqtSignal(unicode)

	def __init__(self, parent, title='Takes', app_id=None, width=500, height=680, **whatever):
		super(TakePanel, self).__init__(parent, buttons=False)
		#self.setTitle(Title)
		self._app_id = app_id
		self.thumbnails = []
		self.resize(width, height)

	def _tip(self, k, v):
		return '<tr><td><b>%s </b></td> <td> %s</td></tr>' % (k, v)

	def setTooltip(self, take):
		imseq_status = take['imseq']['status']
		info = take['imseq']
		text = [self._tip('Name', '<b>%s</b>' %take['name'])]

		if take['status']!='fin':
			imseq_status = '<font color="grey">%s</font>' % imseq_status
		else:
			if info['status'] == 'missing':#FFB164
				if take['status'] != 'fin':
					imseq_status = '<font color="grey">%s</font>' % imseq_status
				else:
					imseq_status = '<font color="#FF5E5E">%s</font>' % imseq_status
			elif info['status'] == 'incomplete':
				imseq_status = '<font color="yellow">%s</font>' % imseq_status
			elif info['status'] == 'no denoise':
				imseq_status = '<font color="#FFB164">%s</font>' % imseq_status

		text.extend([
			self._tip('Animator', take['animator']),
			self._tip('Camera',   take['lighting_camera']),
			self._tip('Tech',     take['tech']),
			self._tip('Footage',  imseq_status),
			self._tip('Notes',    take['notes'])
		])

		thumbnail = take['thumbnail']%128
		if thumbnail not in self.thumbnails:
			if not os.path.exists(thumbnail):
				thumbnail = 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/icons/qvisten/solan.jpg'
			self.thumbnails.append(thumbnail)

		play = ''
		if not info['status'] == 'missing':
			icon_play = qicons.film.play_smallArrow_darktheme_12
			play = ('<br><br>'
				    '<a href="self.play_take.emit(\'%s\')" style="color:lightgrey;text-decoration:none">'
				    '<img src="%s">'
				    ' Play</a></td>') % (take['name'], icon_play)

		if info['status'] == 'cleanup':
			icon_play = qicons.film.play_versions_darktheme_16
			play += ('<br>'
				    '<a href="self.play_take_versions.emit(\'%s\')" style="color:lightgrey;text-decoration:none">'
				    '<img src="%s">'
				    ' Play Versions</a></td>') % (take['name'], icon_play)

		return '''
		<table>
		   <tr>
			 <td><img src="%s">
			 %s
			 <td>%s</td>
		   </tr>
		</table>''' % (thumbnail, play, '<table>%s</table>' % ''.join(text))

	def update(self, rows):
		data = []
		for row in rows:
			takecell = [c for c in row['rowdata'] if c['name']=='takes']
			takes = takecell[0]['value']

			if not takes:
				data.append('<b>%s</b> - No takes found, or takes not loaded' \
					        % row['sourcedata']['name'])
			else:
				takedata = []
				takename = row['sourcedata']['name']
				for t in takes:
					takedata.append(self.setTooltip(t))

				text = ('<font size=5><b>%s</font></b><br>%s') % (takename, '<br><hr>'.join(takedata))

##			if len(takes)>1:
##				text += ('<table><tr><td>'
##				         '<a href="self.play_shot_takes.emit(\'%s\')" style="color:lightblue">'
##				         '<img width=16 height=12 '
##				         'src="S:/pipeline/qscripts/qScripts_beta/qscripts/packages/gui/resources/icons/film/play_darktheme_12.png">'
##				         'Play all Shot Takes</a></td></tr></table>') \
##					% row['sourcedata']['name']

				data.append(text)

		text = '<br><hr>'.join(data)
		self.textBox.setText(text)

	def linkClicked(self, url):
		#url = str(url.toString()) # PYSIDE
		print url
		self.setCursor(Qt.WaitCursor)
		eval(url)
		self.setCursor(Qt.ArrowCursor)