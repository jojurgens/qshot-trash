SCHEME = 'light'

if SCHEME=='light':
	import _scheme_light.colors_light as colors
	import _scheme_light.stylesheet_light as stylesheet
else:
	import _scheme_dark.colors_dark as colors
	import _scheme_dark.stylesheet_dark as stylesheet
