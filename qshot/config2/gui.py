import qshot
import qshot.core
SCHEME = qshot.core.SCHEME

splitTabWidget = not qshot._QT5
"""Use funky splittable tabWidget in sub panels. Not tested with PyQt5/PySide2"""

if SCHEME=='light':
	import _scheme_light.colors_light as colors
	import _scheme_light.stylesheet_light as stylesheet
	from _scheme_light.colors_light import (_BASE, _WINDOW, COLORS3, miscColors)
	from _scheme_light.colors_light import COLORS3 as _COLORS
	from _scheme_light.colors_light import COLORS3 as COLORS
else:
	import _scheme_dark.colors_dark as colors
	import _scheme_dark.stylesheet_dark as stylesheet
	from _scheme_dark.colors_dark import (_BASE, _WINDOW, COLORS3, miscColors)
	from _scheme_dark.colors_dark import COLORS3 as _COLORS
	from _scheme_dark.colors_dark import COLORS3 as COLORS