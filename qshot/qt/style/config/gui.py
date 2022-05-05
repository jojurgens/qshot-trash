from __future__ import absolute_import
import qshot

if qshot._GUI_STYLE=='light':
	from ._scheme_light import colors_light as colors
	from ._scheme_light import stylesheet_light as stylesheet
	from ._scheme_light.colors_light import (_BASE, _WINDOW, COLORS3, miscColors)
	from ._scheme_light.colors_light import COLORS3 as _COLORS
	from ._scheme_light.colors_light import COLORS3 as COLORS
else:
	from ._scheme_dark import colors_dark as colors
	from ._scheme_dark import stylesheet_dark as stylesheet
	from ._scheme_dark.colors_dark import (_BASE, _WINDOW, COLORS3, miscColors)
	from ._scheme_dark.colors_dark import COLORS3 as _COLORS
	from ._scheme_dark.colors_dark import COLORS3 as COLORS