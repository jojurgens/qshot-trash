from __future__ import absolute_import
VLC_FORMATS = ('3gp asf wmv asf wmv au avi flv mov mp4 ogm ogg mkv mka ts mpg'
               ' es ps pva mp3 mpg mp3 mp2 nsc nsv nut ra ram rm rmbv a52 dts'
               ' aac flac dv vid tta tac ty wav dts').split(' ')

from .gui import PlayerWidget, PlayerWithFilmstrip


if __name__=='__main__':
	import os,sys, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)

	import qshot.qt._build_ui
	qshot.qt._build_ui.build(__file__)

