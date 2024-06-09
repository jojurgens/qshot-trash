try:
	from .vlc import *
	VLC_ENABLED = True
except:
	VLC_ENABLED = False

VLC_FORMATS = (
	'3gp asf wmv asf wmv au avi flv mov mp4 ogm ogg mkv mka ts mpg'
	' es ps pva mp3 mpg mp3 mp2 nsc nsv nut ra ram rm rmbv a52 dts'
	' aac flac dv vid tta tac ty wav dts'
).split(' ')

##	class VlcPlaceholder(object):
##		pass
##
##	from qshot.qt import QtGui as qtg
##
##	class MediaPlayerPlaceholder(qtg.QLabel):
##		pass