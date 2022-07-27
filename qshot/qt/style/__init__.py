from __future__ import absolute_import
import _qshot_bootstrap

from .apply_style import *
if _qshot_bootstrap.GUI_STYLE=='light':
	from .colors import colors_light as colors
	from .stylesheet import light_stylesheet as STYLESHEET
else:
	from .colors import colors_dark as colors
	from .stylesheet import dark_stylesheet as STYLESHEET
COLORS3 = colors.COLORS3






