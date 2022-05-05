from __future__ import print_function
import datetime
import datetime as dt
import time
from qshot.qt import QtGui,QtCore,Qt
import qshot.icons2 as qicons
from qshot import Path
import qshot.qt.color as color3
import qshot.entities.shot.form.config.old.shitform_cnf_solan3 as config_solan3

CACHE = Path(__file__).parent / 'shot_cache.pcl'

def seqColor(seq):
	colorName = config_solan3.SEQ_COLORS.get(seq)
	if colorName:
		return color3.Color2(color3.namedColors[colorName]).qcolor
	else:
		return QtGui.QColor('black')
	return color



LINE1_Y = 190
LINE1_H = 25
LINE2_Y = LINE1_Y + LINE1_H
LINE2_H = 23
RECT_HEIGHT = 60
TOTAL_HEIGHT = LINE1_Y + LINE1_H + LINE2_H


def todColor(tod):
	if tod:
		tod = str(tod).lower()
		if tod in config_solan3.ANGEL_COLORS:
			return QtGui.QColor(config_solan3.ANGEL_COLORS[tod])
	return QtGui.QColor('white')

def paintImage(self, paintEvent, shot, saveImage=1):
	if shot['thumbnail']:
		pth = shot['thumbnail']['thumbnail_path'] % 320
	else:
		pth = ''

	pixmap = QtGui.QPixmap(pth)
##		rect = paintEvent.rect()
##		imageRect = QtCore.QRectF(0,0,320,180)
##
##		painter = QtGui.QPainter()
##
##		#painter.begin( self )
##		painter.drawPixmap(0, 0, pixmap)
##
##		painter.drawText(
##		    QtCore.QRect(0,180,320,666), Qt.AlignLeft|Qt.AlignTop, 'kuk')
##		painter.end()

	img = QtGui.QImage(320, TOTAL_HEIGHT, QtGui.QImage.Format_ARGB32_Premultiplied)
	painter = QtGui.QPainter()
	painter.begin(img)
	painter.setClipRect(QtCore.QRect(0,0,320,TOTAL_HEIGHT))
	painter.setRenderHint( painter.Antialiasing )
	painter.drawPixmap(0, 0, pixmap)

	# white rect under image
	painter.setPen(QtGui.QPen(QtGui.QColor('white')))
	painter.fillRect(0,180,320,RECT_HEIGHT, QtGui.QColor('white'))

	font = QtGui.QFont('Arial')
	font.setPointSize(11)
	font.setBold(True)
	painter.setFont(font)

	# TOD COLOR STRIPE
	painter.fillRect(0,180,320,5, todColor(shot['tod']))

	# SHOTNAME
	painter.setPen(QtGui.QPen(seqColor(shot['seqname'])))
	painter.drawText(
	    QtCore.QRect(10,LINE1_Y,320,17), Qt.AlignLeft|Qt.AlignBottom, shot['code'])

	font.setBold(False)
	font.setPointSize(9)
	painter.setFont(font)
	painter.setPen(QtGui.QPen(QtGui.QColor('grey')))

	# MOCO/CUSTOM LIGHT
	##text = shot['moco'] or ''
	##if shot['moco'] and shot['custom_light']:
	##	text = '{moco}/{custom_light}'.format(**shot)
	##elif shot['custom_light']:
	##	text = shot['custom_light']
	painter.drawText(
	    QtCore.QRect(120,LINE1_Y,320,17), Qt.AlignLeft|Qt.AlignBottom, shot['moco'])

	# FRAMES/DAYS
	painter.setPen(QtGui.QPen(QtGui.QColor('black')))
	painter.drawText(
	    QtCore.QRect(0,LINE1_Y,310,17), Qt.AlignRight|Qt.AlignBottom, '%i fr - %sd' \
	    % (shot['frames'],shot['days_total']))

	# ASSETS
	painter.setPen(QtGui.QPen(QtGui.QColor('black')))
	font.setPointSize(9)
	painter.setFont(font)
	if shot['sets']:
		assets = shot['sets'][0] + ' - ' + ','.join(shot['chars'])
	else:
		assets = '     - ' + ','.join(shot['chars'])
	painter.drawText(
	    QtCore.QRect(10,LINE2_Y,260,LINE2_H), Qt.AlignLeft|Qt.AlignTop, assets)

	painter.setPen(QtGui.QPen(QtGui.QColor('grey')))
	# SHOTGROUPS
	##if shot['shotgroup_id']:
	##	text = '%s/%s' % (shot['shotgroup_id'], len(shot['shotgroup_members']))
	##	painter.drawText(
	##	    QtCore.QRect(0,LINE2_Y,310,LINE2_H), Qt.AlignRight|Qt.AlignTop, text)
	##	#if shot['custom_light']:
	##	#	painter.drawText(
	##	#		QtCore.QRect(50,LINE2_Y,220,LINE2_H),
	##	#	    Qt.AlignRight|Qt.AlignTop,
	##	#	    shot['custom_light'])
	if shot['custom_light']:
		painter.drawText(
	        QtCore.QRect(0,LINE2_Y,310,LINE2_H),
	        Qt.AlignRight|Qt.AlignTop,
	        shot['custom_light'])


	#painter.fillRect(0,TOTAL_HEIGHT-1,320,1, QtGui.QColor('red'))


	painter.end()
	if saveImage:
		pth = r'C:/qvisten_pipeline/qshot_thumbnail/' + shot['code']+'.png'
		print('EXPORT', pth)
		img.save(pth)
	painter.begin(self)
	pixmap = QtGui.QPixmap(img)
	painter.drawPixmap(0, 0, pixmap)
	painter.end()



