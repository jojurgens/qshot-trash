import _qshot_core
SCHEME = _qshot_core.SCHEME

if SCHEME=='light':
	import _scheme_light.colors_light as colors
	import _scheme_light.stylesheet_light as stylesheet
	from _scheme_light.colors_light import (_BASE, _WINDOW, _COLORS,
	                                        showColorConfigGui, Colors)
else:
	import _scheme_dark.colors_dark as colors
	import _scheme_dark.stylesheet_dark as stylesheet
	from _scheme_dark.colors_dark import (_BASE, _WINDOW, _COLORS,
	                                      showColorConfigGui, Colors)