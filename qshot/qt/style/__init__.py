from apply_style import *
import _qshot_bootstrap
if _qshot_bootstrap.GUI_STYLE=='light':
	import colors.colors_light as colors
	import stylesheet.light_stylesheet as STYLESHEET
else:
	import colors.colors_dark as colors
	import stylesheet.dark_stylesheet as STYLESHEET
COLORS3 = colors.COLORS3






