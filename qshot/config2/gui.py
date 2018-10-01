import qshot
import qshot.qt
import qshot.core
SCHEME = qshot.core.SCHEME

splitTabWidget = not qshot.qt._PYQT5
"""Use funky splittable tabWidget in sub panels. Not tested with PyQt5/PySide2"""

if SCHEME=='light':
	import qshot.config2._scheme_light.colors_light as colors
	import qshot.config2._scheme_light.stylesheet_light as stylesheet
	from qshot.config2._scheme_light.colors_light import (_BASE, _WINDOW, COLORS3, miscColors)
	from qshot.config2._scheme_light.colors_light import COLORS3 as _COLORS
	from qshot.config2._scheme_light.colors_light import COLORS3 as COLORS
else:
	import qshot.config2._scheme_dark.colors_dark as colors
	import qshot.config2._scheme_dark.stylesheet_dark as stylesheet
	from qshot.config2._scheme_dark.colors_dark import (_BASE, _WINDOW, COLORS3, miscColors)
	from qshot.config2._scheme_dark.colors_dark import COLORS3 as _COLORS
	from qshot.config2._scheme_dark.colors_dark import COLORS3 as COLORS