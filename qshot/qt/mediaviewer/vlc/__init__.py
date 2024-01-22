from __future__ import absolute_import
VLC_FORMATS = ('3gp asf wmv asf wmv au avi flv mov mp4 ogm ogg mkv mka ts mpg'
               ' es ps pva mp3 mpg mp3 mp2 nsc nsv nut ra ram rm rmbv a52 dts'
               ' aac flac dv vid tta tac ty wav dts').split(' ')

from .gui import PlayerWidget, PlayerWithFilmstrip


if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

	# Build ui files found in this file's folder
	import qshot.qt._build_ui
	qshot.qt._build_ui.build(__file__)

