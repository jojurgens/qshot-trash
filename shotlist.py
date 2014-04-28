import qshot.config as CONFIG

if CONFIG.NEW_STYLE:
	from qshot.entities.shotlist_new import *
else:
	from qshot.entities.shotlist_old import *