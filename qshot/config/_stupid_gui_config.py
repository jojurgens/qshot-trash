import time, os
import qshot
from qshot.lib.dicts import sdict

note_space = True

default_page_config = {
    'viewLayout_box': True,
    'viewLayout_card': True,
    'has_toolbar': True,
    'has_subtabs': False,
    'textsearch_delay': {'default': 0.6,
                         'Shot': 1},
    'textsearch_minimumLength': {'default': 2,
                                 'Asset': 1,
                                 'User': 1}
}


if not qshot._NO_GUI_PY3_HACK:
	# All the color config and stylesheet classes are an absolute mess, but
	# cleaning this up is a lot of work as long as we need to support Qshot 2, so
	# leave it for now.
	try:
		if qshot._GUI_STYLE == 'dark':
			#from qshot.qt.style.stylesheet.dark import *
			from qshot.qt.style.stylesheet.dark import _NOISY, _no_chrome_combo, look, css_color
			import qshot.qt.style.stylesheet.dark as scheme
		elif qshot._GUI_STYLE == 'light':
			from qshot.qt.style.stylesheet.light import *
			import qshot.qt.style.stylesheet.light as scheme
		else:
			raise Exception('Unknown colors cheme')

		look = scheme.look
		COLORS = scheme.look.colors
	except ImportError:
		# Just assume we're running without Qt here - this script is being deprecated anyway
		class look:
			pass


	layoutPrefs = {
	    'accordionItemMargins': (10,6,10,15) # ltrb - 6 6 6 6
	}
