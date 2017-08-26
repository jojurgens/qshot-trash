from copy import deepcopy
import _qshot_core
from qshot import odict as _odict
from qshot.qt import QtGui,QtCore,Qt
from qshot.qt.color import Color2
SCHEME = _qshot_core.SCHEME

if SCHEME=='light':
	import _scheme_light.colors_light as _colorconfig
	import _scheme_light.stylesheet_light as stylesheet
	import qshot.configg.colors.dark_stylesheet as stylesheetOld
	from _scheme_light.colors_light import (_BASE, _WINDOW, COLORS3, miscColors)
	from _scheme_light.colors_light import COLORS3 as _COLORS
	from _scheme_light.colors_light import COLORS3 as COLORS3
else:
	import _scheme_dark.colors_dark as _colorconfig
	import _scheme_dark.stylesheet_dark as stylesheet
	import qshot.configg.colors.dark_stylesheet as stylesheetOld
	from _scheme_dark.colors_dark import (_BASE, _WINDOW, COLORS3, miscColors)
	from _scheme_dark.colors_dark import COLORS3 as _COLORS
	from _scheme_dark.colors_dark import COLORS3 as COLORS
def css_color(color):
	if isinstance(color, (int,long)):
		return 'rgb(%s,%s,%s)' % (color,color,color)
	elif isinstance(color, (tuple, list)):
		return 'rgb(%s,%s,%s)' % (color[0],color[1],color[2])
	else:
		return color


for k in dir(stylesheet):
	value = getattr(stylesheet, k)
	if isinstance(value, basestring):
		setattr(stylesheet, k, value.replace('BASE', css_color(COLORS3['base_rgb'])))

BUTTON_CSS = {
    'blue': """
        QPushButton {
        padding: 7px;
        font-weight: bold;
        background: #4479BA;
        color: #FFF;
        border: solid 1px #20538D;
        border-radius: 4px;
        }
        QPushButton::hover {
            background: orange;
            color: black;
        }
        QPushButton::checked {
            background: #4479BA;
            color: white;
        }""",
    'grey': """
        QPushButton {
            padding: 7px;
            font-weight: bold;
            background: rgb(100,100,100);
            color: #FFF;
            border: solid 1px #20538D;
            border-radius: 4px;
        }
        QPushButton::hover {
            background: orange;
            color: black;
        }
        QPushButton::checked {
            background: #4479BA;
            color: white;
         }""",

    'disabled': """
        QPushButton {
            padding: 7px;
            font-weight: bold;
            background: rgb(110,110,110);
            color: rgb(150,150,150);
            border: solid 1px #20538D;
            border-radius: 4px;
         }""",

    'menuIndicator': """
        QPushButton::menu-indicator {{
            subcontrol-origin: padding;
            subcontrol-position: right center;
            left:21px;
            right:21px;
        }}"""}


def buttonStyle(what, radius=2, padding=4, paddingSide=6, color=80):
	BUTTSTYLE = ("""
        QPushButton {{
        	padding-top: {padding}px;
        	padding-bottom: {padding}px;
        	padding-left: {paddingSide}px;
        	padding-right: {paddingSide}px;
        	font-size:11px;
        	background: rgb({color},{color},{color});
        	color: #FFF;
        	border: 1px solid #373737;
        	border-radius: {radius}px;
         }}
        QPushButton::hover {{
        	background: rgb(90,90,90);
        	border-top: 1px solid rgb(57,81,114);
        	border-bottom: 1px solid rgb(57,81,114);
         }}
        QPushButton::pressed {{
        	background: rgb(95,95,95);
        	border: 1px solid rgb(57,81,114);
         }}
        QPushButton::menu-indicator {{
        	subcontrol-origin: padding;
        	subcontrol-position: right center;
        	left:21px;
        	right:21px;
        }}""".format(**locals()))
	return BUTTSTYLE

class ColorConfig(object):
	##for k, v in self.COLORS3._stepColorsConfig.items():
	##	print "_stepColorsConfig['%s']       = {'rgb': %s}" % (k,v['rgb'])
	_qubeHostColors = {}
	_qubeHostColorsConfig = _colorconfig._qubeColorsConfig
	_stepColors = {}
	#_stepColorsConfig = _colorconfig._stepColorsConfig
	_accordion = {}


	@classmethod
	def makeConfig(cls, k, rgb):
		##c = Color2(rgb).hsvChange(0, 10, 10) # huh?
		c = Color2(rgb)
		data = {'code':  k,
		        'color': c,
		        'hsv':   c.hsv,
		        'colorDarker':        c.hsvChange(0, 0, -5),
		        #'colorBrighter':      c.hsvChange(0, 0, 5),
		        'colorHover':         c.hsvChange(0, 10, 10),
		        'colorSelected':      c.hsvChange(0, 20, 20),
		        'colorSelectedDark':  c.hsvChange(0, 20, 15),
		        #'colorSelectedHoverDark': c.hsvChange(0, 30, 15),
		        #'colorSelectedHover': c.hsvChange(0, 30, 25),
		        'qbrush':   c.qbrush,
		        'qcolor':   c.qcolor}
		data['colorSelectedHover']     =  data['colorSelected'].hsvChange(0, 10, 10)
		data['colorSelectedHoverDark'] =  data['colorSelectedDark'].hsvChange(0, 10, 10)
		for k in ('colorDarker',  'colorHover',
                  'colorSelected', 'colorSelectedHover',
                  'colorSelectedDark', 'colorSelectedHoverDark'):
			data[k.replace('color','qbrush')] = data[k].qbrush
		return data

	@classmethod
	def _getStepColors(cls, scheme=''):
		from qshot.config2.settings.color_settings import COLORS
		from qshot.configg.step_status_config_2017 import STEP2017
		scheme = scheme or COLORS['step']['_default']
		colors = COLORS['step'][scheme]
		#steps = stepconf._ASSET_STEPS  + stepconf._SHOT_STEPS
		sorted_colors = []#[(0, STEP_COLORS['default'])]
		weighted_config = _odict(default=colors['default'])
		for step, color in colors.items():
			if step != 'default':
				sorted_colors.append((STEP2017[step].weight, step, color))
		for x in sorted(sorted_colors):
			weighted_config[x[1]] = x[2]
		weighted_config.__dict__['_config'] = COLORS['step']
		weighted_config.__dict__['_name'] = scheme

		weighted_config.__dict__['_schemes'] = COLORS['step']['_schemes']

		for k in sorted(COLORS['step']):
			if not k.startswith('_') and k not in weighted_config._schemes:
				weighted_config._schemes.append(name)

		return weighted_config

	@classmethod
	def stepColors(cls, scheme='', refresh=False):
		if isinstance(scheme, bool):
			raise TypeError('scheme')
		if not cls._stepColors or refresh or scheme!=cls._stepColors._name:
			cls._stepColors = cls._getStepColors(scheme)

			for k, data in cls._stepColors.items():
				_colorconfig = cls.makeConfig(k, data['rgb'])
				_colorconfig['_originalConfig'] = data
				_colorconfig.update(data)
				cls._stepColors[k] = _colorconfig
		return cls._stepColors

	@classmethod
	def setStepColor(cls, step, color):
		cls._stepColors[step].update({'rgb': color, 'custom': True})

	@classmethod
	def qubeHostColors(cls, refresh=False):
		if not cls._qubeHostColors or refresh:
			cls._qubeHostColors = cls._qubeHostColorsConfig.copy()

			for k, data in cls._qubeHostColors.items():
				_colorconfig = cls._makeQubeColorConfig(k, data['rgb'])
				data.update(_colorconfig)
		return cls._qubeHostColors

	@classmethod
	def _makeQubeColorConfig(cls, k, rgb):
		# Qube page uses bright colors, so we need to do highlight colors differently
		c = Color2(rgb).hsvChange(0, 10, 10)
		brightnessChange = -10
		if k=='idle':
			brightnessChange = -20
		data = {'code':  k,
		        'color': c,
		        'hsv':   c.hsv,
		        'colorDarker':        c.hsvChange(0, 0, -5),
		        #'colorBrighter':      c.hsvChange(0, 0, 5),
		        'colorHover':         c.hsvChange(0, 10, brightnessChange+2),
		        'colorSelected':      c.hsvChange(0, 20, brightnessChange),
		        'colorSelectedDark':  c.hsvChange(0, 20, brightnessChange-8),
		        #'colorSelectedHoverDark': c.hsvChange(0, 30, 15),
		        #'colorSelectedHover': c.hsvChange(0, 30, 25),
		        'qbrush':   c.qbrush,
		        'qcolor':   c.qcolor}
		data['colorSelectedHover']     =  data['colorSelected'].hsvChange(0, 10, -10)
		data['colorSelectedHoverDark'] =  data['colorSelectedDark'].hsvChange(0, 10, -10)
		for k in ('colorDarker',  'colorHover',
                  'colorSelected', 'colorSelectedHover',
                  'colorSelectedDark', 'colorSelectedHoverDark'):
			data[k.replace('color','qbrush')] = data[k].qbrush
		return data

	@classmethod
	def accordion(self, refresh=False):
		if not self._accordion or refresh:
			self._accordion = _colorconfig.accordion
		return self._accordion