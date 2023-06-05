from __future__ import absolute_import
from qshot.qsix import basestring, unicode, map2

from qshot.qt import QtGui, Qt, QtCore
from qshot.qt.QtGui import QColor, QBrush


##QtGui.QColor, QtGui.QBrush = QColor, QBrush
##
##import time
##tm = time.time()
##for i in range(10000000):
##	c = QColor()
##prinxt 'a', round(time.time()-tm, 3)
##
##tm = time.time()
##for i in range(10000000):
##	c = QtGui.QColor()
##prinxt 'b', round(time.time()-tm, 3)

def _getRgbArgument(*args):
	if len(args)==1:
		if isinstance(args[0], QColor):
			qcolor = args[0]
		elif isinstance(args[0], QBrush):
			qcolor = args[0].color()
	elif len(args)==3:
		qcolor = QColor(*args)
	else:
		raise ValueError('arhuments must be QColor, Qbrush or r g b')
	return qcolor


def rgb2hsv(*args):
	#qcolor = _getRgbArgument(*args)

	if len(args)==1:
		if isinstance(args[0], QColor):
			qcolor = args[0]
		elif isinstance(args[0], QBrush):
			qcolor = args[0].color()
		elif isinstance(args[0], (list, tuple)) and len(args[0])==3:
			qcolor = QColor(*args[0])
	elif len(args)==3:
		qcolor = QColor(*args)
	else:
		raise ValueError('arhuments must be QColor, Qbrush or r g b')

	return list(qcolor.getHsv()[:3])

def hsv2rgb(h, s, v):
	qcolor = QColor()
	qcolor.setHsv(h,s,v)
	return [qcolor.red(), qcolor.green(), qcolor.blue()]

def named2rgb(color):
	qcolor = QColor(color)
	return [qcolor.red(), qcolor.green(), qcolor.blue()]
##		return self.__class__(


##rgb = [42,42,42]
##qcolor = QColor(*rgb)
##qbrush = QBrush(qcolor)
##assert hsv2rgb(*rgb2hsv(42,42,42)) == rgb
##assert hsv2rgb(*rgb2hsv(qcolor)) == rgb
##assert hsv2rgb(*rgb2hsv(qbrush)) == rgb


class Color(object):
	def __init__(self, color, dark=True, rgb=True, hsv=False):
		self.config = color
		if dark is None:
			dark = False
		self.rgb = color[dark]
		self.name = isinstance(color, basestring) and color or ''

		if isinstance(color[dark], (list, tuple)):
			self.qcolor = QColor(*self.rgb)
		else:
			self.qcolor = QColor(color[dark])
		self.qbrush = QBrush(self.qcolor)


CACHE_COLORS = True
class Color2(object):
	"""
    Represents a color object that can be used to create QColor and QBrush objects.
	It provides methods to convert colors between RGB and HSV color
    spaces and to change the hue, saturation, and value of a color.

    Parameters
    ----------
    color : int or str or tuple
        The initial color of the Color2 object. If an int, it is treated as an index to a named color.
        If a str, it is treated as the name of a color. If a tuple, it should be a 3-element tuple
        representing the RGB or HSV components of a color.
    dark : bool, optional
        Use with different variations of color schemes. I Don't remember exactly, and it's probably broken in any case.
    rgb : bool, optional
        Whether the given color argument should be treated as an RGB color. If None, it defaults to True.
    hsv : bool, optional
        Whether given color argument should be treated as an HSV color. If None, it defaults to False.

    Attributes
    ----------
    QColor : QColor
        A cached QColor object representing the current color.
    QBrush : QBrush
        A cached QBrush object representing the current color.
    hsv : tuple of int
        The current HSV components of the color.
    rgb : tuple of int
        The current RGB components of the color.
    hsv_light : tuple of int
        The HSV components of the "light" version of the color.
    hsv_dark : tuple of int
        The HSV components of the "dark" version of the color.
    rgb_light : tuple of int
        The RGB components of the "light" version of the color.
    rgb_dark : tuple of int
        The RGB components of the "dark" version of the color.
    mouseOver : Color2 or None
        A Color2 object representing the color when the mouse is over a grid cell.
        This is used in grid-specific contexts.
    alternateRow : Color2 or None
        A Color2 object representing the color of alternate rows in a grid.
        This is used in grid-specific contexts.

    Methods
    -------
    _getRgb(color, hsv=False)
        Converts a color to an RGB tuple.
    hsvChange(h_add, s_add, v_add, **_internal)
        Changes the HSV components of the color by adding the specified values.
        Returns a new Color2 object with the modified color.
	"""

	def __init__(self, color, dark=True, rgb=None, hsv=None, **_internal):
		#if isinstance(color,int) and isinstance(dark,int) and isinstance(rgb
		self._cache = {'QColor': None, 'QBrush': None}
		self._initialColorArg = color
		if dark is None:
			dark = False
		self.dark = dark

		if isinstance(color, self.__class__):
			color = color.rgb
			rgb, hsv = True, False
		elif isinstance(color, (int, basestring)):
			color = named2rgb(color)
			rgb, hsv = True, False
		else:
			color = color[:]

		if (rgb, hsv)==(None,None):
			rgb = True
		if rgb == hsv:
			raise ValueError("'rgb' and 'hsv' arguments can't have same value")

		if len(color)==2:
			color = self._getRgb(color[0], hsv=hsv), self._getRgb(color[1], hsv=hsv)
			self.rgb_light = rgb and color[0] or hsv2rgb(*color[0])
			self.hsv_light = hsv and color[0] or rgb2hsv(*color[0])
			self.rgb_dark  = rgb and color[1] or hsv2rgb(*color[1])
			self.hsv_dark  = hsv and color[1] or rgb2hsv(*color[1])

		elif dark: # huh? 2016
			color = self._getRgb(color, hsv=hsv)
			if rgb:
				self.rgb_dark = color
				self.hsv_dark = rgb2hsv(*color)
			else:
				self.rgb_dark = hsv2rgb(*color)
				self.hsv_dark = color
			self.rgb_light = self.rgb_dark
			self.hsv_light = self.hsv_dark

		else:
			color = self._getRgb(color, hsv=hsv)
			self.rgb_light  = rgb and color or hsv2rgb(*color)
			self.hsv_light  = hsv and color or rgb2hsv(*color)
			self.rgb_dark = self.rgb_light
			self.hsv_dark = self.hsv_light

		#if dark:
		self.rgb = (self.rgb_light, self.rgb_dark)[dark]
		self.hsv = (self.hsv_light, self.hsv_dark)[dark]

		if sum(self.rgb) <= 3:
			self.rgb = map2(int, (self.rgb[0]*255, self.rgb[1]*255, self.rgb[2]*255))

		if CACHE_COLORS:
			self.qcolor = QColor(*self.rgb)
			self.qbrush = QBrush(self.qcolor)


		# grid specific
		if not _internal.get('isMouseOver') and not _internal.get('isAlternateRow'):
			self.mouseOver = self.hsvChange(0, 20, 15, isMouseOver=True)
			self.alternateRow = self.hsvChange(0, 0, 5, isAlternateRow=True)
		else:
			self.mouseOver = None
			self.alternateRow = None

	def __repr__(self):
		return ('<{cls} {name} - rgb: {rgb}, hsv: {hsv} at {address}>'
				.format(
					cls = self.__class__.__name__,
					name = self.QColor.name(),
					rgb = tuple(self.rgb),
					hsv = tuple(self.hsv),
					address = hex(id(self))))

	if not CACHE_COLORS:
		@property
		def qcolor(self):
			return QColor(*self.rgb)

		@property
		def qbrush(self):
			qcolor = QColor(*self.rgb)
			return QBrush(qcolor)

	@property
	def QColor(self):
		if not self._cache['QColor']:
			self._cache['QColor'] = QColor(*self.rgb)
		return self._cache['QColor']

	@property
	def QBrush(self):
		if not self._cache['QBrush']:
			qcolor = QColor(*self.rgb)
			self._cache['QBrush'] = QBrush(*self.rgb)
		return self._cache['QBrush']

	def _getRgb(self, color, hsv=False):
		"""
		Converts a color to RGB format.

		:param mixed color: The color to convert (int, basestring, or list/tuple)
		:param bool hsv: Whether the color is in HSV format. Defaults to False.
		"""
		if isinstance(color, (basestring, int)):
			if hsv:
				raise ValueError('Cannot specify hsv when color argument is named color')
			return named2rgb(color)
		elif isinstance(color, (list, tuple)):
			if len(color)==3:
				return color
			else:
				raise ValueError('color: '+str(color))
		else:
			raise TypeError(
				'color argument is %s; expected string, list/tuple or int' \
				% str(type(str)).split("'")[1].split("'")[0]
			)


	def hsvChange(self, h_add, s_add, v_add, **_internal):
		"""
		Creates a new Color2 object with an adjusted HSV color.
		"""
		h,s,v = self.hsv
		if (h,s,v) == (-1, 0, 0):
			v = 20
		elif (h,s,v) == (-1, 0, 255):
			v = 235
		else:
			s = [255, (s+s_add)][(s+s_add) < 256]
			v = [255, (v+v_add)][(v+v_add) < 256]
			if s < 0:
				s = 0
			if v < 0:
				v = 0

		return self.__class__((h,s,v), dark=self.dark, hsv=True, **_internal)


# Named colors from VisTrail
#from qshot.lib.dicts import
#  Whites
from qshot.lib.dicts import odict
namedColors = odict()

namedColors.antique_white = (0.9804, 0.9216, 0.8431)
namedColors.azure = (0.9412, 1.0000, 1.0000)
namedColors.bisque = (1.0000, 0.8941, 0.7686)
namedColors.blanched_almond = (1.0000, 0.9216, 0.8039)
namedColors.cornsilk = (1.0000, 0.9725, 0.8627)
namedColors.eggshell = (0.9900, 0.9000, 0.7900)
namedColors.floral_white = (1.0000, 0.9804, 0.9412)
namedColors.gainsboro = (0.8627, 0.8627, 0.8627)
namedColors.ghost_white = (0.9725, 0.9725, 1.0000)
namedColors.honeydew = (0.9412, 1.0000, 0.9412)
namedColors.ivory = (1.0000, 1.0000, 0.9412)
namedColors.lavender = (0.9020, 0.9020, 0.9804)
namedColors.lavender_blush = (1.0000, 0.9412, 0.9608)
namedColors.lemon_chiffon = (1.0000, 0.9804, 0.8039)
namedColors.linen = (0.9804, 0.9412, 0.9020)
namedColors.mint_cream = (0.9608, 1.0000, 0.9804)
namedColors.misty_rose = (1.0000, 0.8941, 0.8824)
namedColors.moccasin = (1.0000, 0.8941, 0.7098)
namedColors.navajo_white = (1.0000, 0.8706, 0.6784)
namedColors.old_lace = (0.9922, 0.9608, 0.9020)
namedColors.papaya_whip = (1.0000, 0.9373, 0.8353)
namedColors.peach_puff = (1.0000, 0.8549, 0.7255)
namedColors.seashell = (1.0000, 0.9608, 0.9333)
namedColors.snow = (1.0000, 0.9804, 0.9804)
namedColors.thistle = (0.8471, 0.7490, 0.8471)
namedColors.titanium_white = (0.9900, 1.0000, 0.9400)
namedColors.wheat = (0.9608, 0.8706, 0.7020)
namedColors.white = (1.0000, 1.0000, 1.0000)
namedColors.white_smoke = (0.9608, 0.9608, 0.9608)
namedColors.zinc_white = (0.9900, 0.9700, 1.0000)

#  Greys
namedColors.cold_grey = (0.5000, 0.5400, 0.5300)
namedColors.dim_grey = (0.4118, 0.4118, 0.4118)
namedColors.grey = (0.7529, 0.7529, 0.7529)
namedColors.light_grey = (0.8275, 0.8275, 0.8275)
namedColors.slate_grey = (0.4392, 0.5020, 0.5647)
namedColors.slate_grey_dark = (0.1843, 0.3098, 0.3098)
namedColors.slate_grey_light = (0.4667, 0.5333, 0.6000)
namedColors.warm_grey = (0.5000, 0.5000, 0.4100)

#  Blacks
namedColors.black = (0.0000, 0.0000, 0.0000)
namedColors.ivory_black = (0.1600, 0.1400, 0.1300)
namedColors.lamp_black = (0.1800, 0.2800, 0.2300)

#  Reds
namedColors.alizarin_crimson = (0.8900, 0.1500, 0.2100)
namedColors.brick = (0.6100, 0.4000, 0.1200)
namedColors.cadmium_red_deep = (0.8900, 0.0900, 0.0500)
namedColors.coral = (1.0000, 0.4980, 0.3137)
namedColors.coral_light = (0.9412, 0.5020, 0.5020)
namedColors.deep_pink = (1.0000, 0.0784, 0.5765)
namedColors.english_red = (0.8300, 0.2400, 0.1000)
namedColors.firebrick = (0.6980, 0.1333, 0.1333)
namedColors.geranium_lake = (0.8900, 0.0700, 0.1900)
namedColors.hot_pink = (1.0000, 0.4118, 0.7059)
namedColors.indian_red = (0.6900, 0.0900, 0.1200)
namedColors.light_salmon = (1.0000, 0.6275, 0.4784)
namedColors.madder_lake_deep = (0.8900, 0.1800, 0.1900)
namedColors.maroon = (0.6902, 0.1882, 0.3765)
namedColors.pink = (1.0000, 0.7529, 0.7961)
namedColors.pink_light = (1.0000, 0.7137, 0.7569)
namedColors.raspberry = (0.5300, 0.1500, 0.3400)
namedColors.red = (1.0000, 0.0000, 0.0000)
namedColors.rose_madder = (0.8900, 0.2100, 0.2200)
namedColors.salmon = (0.9804, 0.5020, 0.4471)
namedColors.tomato = (1.0000, 0.3882, 0.2784)
namedColors.venetian_red = (0.8300, 0.1000, 0.1200)

#  Browns
namedColors.beige = (0.6400, 0.5800, 0.5000)
namedColors.brown = (0.5000, 0.1647, 0.1647)
namedColors.brown_madder = (0.8600, 0.1600, 0.1600)
namedColors.brown_ochre = (0.5300, 0.2600, 0.1200)
namedColors.burlywood = (0.8706, 0.7216, 0.5294)
namedColors.burnt_sienna = (0.5400, 0.2100, 0.0600)
namedColors.burnt_umber = (0.5400, 0.2000, 0.1400)
namedColors.chocolate = (0.8235, 0.4118, 0.1176)
namedColors.deep_ochre = (0.4500, 0.2400, 0.1000)
namedColors.flesh = (1.0000, 0.4900, 0.2500)
namedColors.flesh_ochre = (1.0000, 0.3400, 0.1300)
namedColors.gold_ochre = (0.7800, 0.4700, 0.1500)
namedColors.greenish_umber = (1.0000, 0.2400, 0.0500)
namedColors.khaki = (0.9412, 0.9020, 0.5490)
namedColors.khaki_dark = (0.7412, 0.7176, 0.4196)
namedColors.light_beige = (0.9608, 0.9608, 0.8627)
namedColors.peru = (0.8039, 0.5216, 0.2471)
namedColors.rosy_brown = (0.7373, 0.5608, 0.5608)
namedColors.raw_sienna = (0.7800, 0.3800, 0.0800)
namedColors.raw_umber = (0.4500, 0.2900, 0.0700)
namedColors.sepia = (0.3700, 0.1500, 0.0700)
namedColors.sienna = (0.6275, 0.3216, 0.1765)
namedColors.saddle_brown = (0.5451, 0.2706, 0.0745)
namedColors.sandy_brown = (0.9569, 0.6431, 0.3765)
namedColors.tan = (0.8235, 0.7059, 0.5490)
namedColors.van_dyke_brown = (0.3700, 0.1500, 0.0200)

#  Oranges
namedColors.cadmium_orange = (1.0000, 0.3800, 0.0100)
namedColors.cadmium_red_light = (1.0000, 0.0100, 0.0500)
namedColors.carrot = (0.9300, 0.5700, 0.1300)
namedColors.dark_orange = (1.0000, 0.5490, 0.0000)
namedColors.mars_orange = (0.5900, 0.2700, 0.0800)
namedColors.mars_yellow = (0.8900, 0.4400, 0.1000)
namedColors.orange = (1.0000, 0.5000, 0.0000)
namedColors.orange_red = (1.0000, 0.2706, 0.0000)
namedColors.yellow_ochre = (0.8900, 0.5100, 0.0900)

#  Yellows
namedColors.aureoline_yellow = (1.0000, 0.6600, 0.1400)
namedColors.banana = (0.8900, 0.8100, 0.3400)
namedColors.cadmium_lemon = (1.0000, 0.8900, 0.0100)
namedColors.cadmium_yellow = (1.0000, 0.6000, 0.0700)
namedColors.cadmium_yellow_light = (1.0000, 0.6900, 0.0600)
namedColors.gold = (1.0000, 0.8431, 0.0000)
namedColors.goldenrod = (0.8549, 0.6471, 0.1255)
namedColors.goldenrod_dark = (0.7216, 0.5255, 0.0431)
namedColors.goldenrod_light = (0.9804, 0.9804, 0.8235)
namedColors.goldenrod_pale = (0.9333, 0.9098, 0.6667)
namedColors.light_goldenrod = (0.9333, 0.8667, 0.5098)
namedColors.melon = (0.8900, 0.6600, 0.4100)
namedColors.naples_yellow_deep = (1.0000, 0.6600, 0.0700)
namedColors.yellow = (1.0000, 1.0000, 0.0000)
namedColors.yellow_light = (1.0000, 1.0000, 0.8784)

#  Greens
namedColors.chartreuse = (0.4980, 1.0000, 0.0000)
namedColors.chrome_oxide_green = (0.4000, 0.5000, 0.0800)
namedColors.cinnabar_green = (0.3800, 0.7000, 0.1600)
namedColors.cobalt_green = (0.2400, 0.5700, 0.2500)
namedColors.emerald_green = (0.0000, 0.7900, 0.3400)
namedColors.forest_green = (0.1333, 0.5451, 0.1333)
namedColors.green = (0.0000, 1.0000, 0.0000)
namedColors.green_dark = (0.0000, 0.3922, 0.0000)
namedColors.green_pale = (0.5961, 0.9843, 0.5961)
namedColors.green_yellow = (0.6784, 1.0000, 0.1843)
namedColors.lawn_green = (0.4863, 0.9882, 0.0000)
namedColors.lime_green = (0.1961, 0.8039, 0.1961)
namedColors.mint = (0.7400, 0.9900, 0.7900)
namedColors.olive = (0.2300, 0.3700, 0.1700)
namedColors.olive_drab = (0.4196, 0.5569, 0.1373)
namedColors.olive_green_dark = (0.3333, 0.4196, 0.1843)
namedColors.permanent_green = (0.0400, 0.7900, 0.1700)
namedColors.sap_green = (0.1900, 0.5000, 0.0800)
namedColors.sea_green = (0.1804, 0.5451, 0.3412)
namedColors.sea_green_dark = (0.5608, 0.7373, 0.5608)
namedColors.sea_green_medium = (0.2353, 0.7020, 0.4431)
namedColors.sea_green_light = (0.1255, 0.6980, 0.6667)
namedColors.spring_green = (0.0000, 1.0000, 0.4980)
namedColors.spring_green_medium = (0.0000, 0.9804, 0.6039)
namedColors.terre_verte = (0.2200, 0.3700, 0.0600)
namedColors.viridian_light = (0.4300, 1.0000, 0.4400)
namedColors.yellow_green = (0.6039, 0.8039, 0.1961)

#  Cyans
namedColors.aquamarine = (0.4980, 1.0000, 0.8314)
namedColors.aquamarine_medium = (0.4000, 0.8039, 0.6667)
namedColors.cyan = (0.0000, 1.0000, 1.0000)
namedColors.cyan_white = (0.8784, 1.0000, 1.0000)
namedColors.turquoise = (0.2510, 0.8784, 0.8157)
namedColors.turquoise_dark = (0.0000, 0.8078, 0.8196)
namedColors.turquoise_medium = (0.2824, 0.8196, 0.8000)
namedColors.turquoise_pale = (0.6863, 0.9333, 0.9333)

#  Blues
namedColors.alice_blue = (0.9412, 0.9725, 1.0000)
namedColors.blue = (0.0000, 0.0000, 1.0000)
namedColors.blue_light = (0.6784, 0.8471, 0.9020)
namedColors.blue_medium = (0.0000, 0.0000, 0.8039)
namedColors.cadet = (0.3725, 0.6196, 0.6275)
namedColors.cobalt = (0.2400, 0.3500, 0.6700)
namedColors.cornflower = (0.3922, 0.5843, 0.9294)
namedColors.cerulean = (0.0200, 0.7200, 0.8000)
namedColors.dodger_blue = (0.1176, 0.5647, 1.0000)
namedColors.indigo = (0.0300, 0.1800, 0.3300)
namedColors.manganese_blue = (0.0100, 0.6600, 0.6200)
namedColors.midnight_blue = (0.0980, 0.0980, 0.4392)
namedColors.navy = (0.0000, 0.0000, 0.5020)
namedColors.peacock = (0.2000, 0.6300, 0.7900)
namedColors.powder_blue = (0.6902, 0.8784, 0.9020)
namedColors.royal_blue = (0.2549, 0.4118, 0.8824)
namedColors.slate_blue = (0.4157, 0.3529, 0.8039)
namedColors.slate_blue_dark = (0.2824, 0.2392, 0.5451)
namedColors.slate_blue_light = (0.5176, 0.4392, 1.0000)
namedColors.slate_blue_medium = (0.4824, 0.4078, 0.9333)
namedColors.sky_blue = (0.5294, 0.8078, 0.9216)
namedColors.sky_blue_deep = (0.0000, 0.7490, 1.0000)
namedColors.sky_blue_light = (0.5294, 0.8078, 0.9804)
namedColors.steel_blue = (0.2745, 0.5098, 0.7059)
namedColors.steel_blue_light = (0.6902, 0.7686, 0.8706)
namedColors.turquoise_blue = (0.0000, 0.7800, 0.5500)
namedColors.ultramarine = (0.0700, 0.0400, 0.5600)

#  Magentas
namedColors.blue_violet = (0.5412, 0.1686, 0.8863)
namedColors.cobalt_violet_deep = (0.5700, 0.1300, 0.6200)
namedColors.magenta = (1.0000, 0.0000, 1.0000)
namedColors.orchid = (0.8549, 0.4392, 0.8392)
namedColors.orchid_dark = (0.6000, 0.1961, 0.8000)
namedColors.orchid_medium = (0.7294, 0.3333, 0.8275)
namedColors.permanent_red_violet = (0.8600, 0.1500, 0.2700)
namedColors.plum = (0.8667, 0.6275, 0.8667)
namedColors.purple = (0.6275, 0.1255, 0.9412)
namedColors.purple_medium = (0.5765, 0.4392, 0.8588)
namedColors.ultramarine_violet = (0.3600, 0.1400, 0.4300)
namedColors.violet = (0.5600, 0.3700, 0.6000)
namedColors.violet_dark = (0.5804, 0.0000, 0.8275)
namedColors.violet_red = (0.8157, 0.1255, 0.5647)
namedColors.violet_red_medium = (0.7804, 0.0824, 0.5216)
namedColors.violet_red_pale = (0.8588, 0.4392, 0.5765)


"""


def highlightColor(self, index, option, color):

	def hsvPlus(clr, h_add, s_add, v_add):
		h,s,v,a = list(clr.getHsv())
		if (h,s,v) == (-1, 0, 0):
			v = 20
		elif (h,s,v) == (-1, 0, 255):
			v = 235
		else:
			s = [255, (s+s_add)][(s+s_add)<256]
			v = [255, (v+v_add)][(v+v_add)<256]

		clr.setHsv(h,s,v,a)
		return clr

	if index.row()%2==0:
		color = hsvPlus(color, 0, 0, 5)

	if (option.state & QtGui.QStyle.State_MouseOver):
		color = hsvPlus(color, 0, 20, 15)

	return color


"""
class ColorList(object):

	@classmethod
	def init(cls):
		for k in dir(cls):
			v = getattr(cls, k)
			if isinstance(v, ColorName):
				v.init()


class ColorName(unicode):
	"""
	A string class representing a color name, with helper methods for getting
	QBrush or QCoor objects with that color"""
	def __new__(cls, text):
		return unicode.__new__(cls, text)

	def __init__(self, text):
		self._qcolor = None
		self._qbrush = None

	def init(self):
		self.QColor
		self.QBrush

	@property
	def QColor(self):
		if not self._qcolor:
			from qshot.qt.QtGui import QColor
			self._qcolor = QtGui.QColor(str(self))
		return self._qcolor

	@property
	def QBrush(self):
		if not self._qbrush:
			from qshot.qt.QtGui import QBrush
			self._qbrush = QBrush(self.QColor)
		return self._qbrush

class NamedColorList(QtGui.QTreeWidget):
	def __init__(self, parent=None):
		super(NamedColorList, self).__init__(parent)
		columns = ['color',
		           'background',
		           'textColor',
		           'on white',
		           'rgb',
		           'lightness']
		colNums = dict((k,i) for i,k in enumerate(columns))

		widget = self
		widget.setColumnCount(5)
		widget.setColumnWidth(0, 120)
		widget.setColumnWidth(1, 120)
		widget.setHeaderLabels(columns)
		for k, c in namedColors.items():
			color = Color2(c)
			lightness = color.qcolor.toHsl().lightness()
##			if lightness < 180:
##				continue

			item = QtGui.QTreeWidgetItem(widget)

			item.setBackgroundColor(colNums['color'], Color2(c).qcolor)

			item.setBackgroundColor(colNums['background'], Color2(c).qcolor)
			if lightness < 180:
				item.setForeground(colNums['background'], QtGui.QColor('white'))
			else:
				item.setForeground(colNums['background'], QtGui.QColor('black'))

			item.setForeground(colNums['textColor'], Color2(c).qcolor)

			item.setForeground(colNums['on white'], Color2(c).qcolor)
			item.setBackgroundColor(colNums['on white'], QtGui.QColor('white'))

			#item.setForeground(colNums['textColor'], Color2(c).qcolor)
			#item.setForeground(3, Color2(c).qcolor)
			#item.setBackgroundColor(colNums['on white'], QtGui.QColor('white'))

##			if lightness > 180:
			#item.setData(0, Qt.DisplayRole, k)
			item.setData(colNums['background'], Qt.DisplayRole, k)
			item.setData(colNums['textColor'], Qt.DisplayRole, k)
			item.setData(colNums['on white'], Qt.DisplayRole, k)
			item.setData(colNums['rgb'], Qt.DisplayRole, '{0}, {1}, {2}'.format(*color.rgb))
			item.setData(colNums['lightness'], Qt.DisplayRole, str(lightness))
			item.setFlags( Qt.ItemIsEditable|Qt.ItemIsSelectable|Qt.ItemIsEnabled)


if __name__=='__main__':
	from qshot.qt.darkscheme import applyScheme
	app = QtGui.QApplication([])
	widget = NamedColorList()
	widget.resize(600,888)
	applyScheme(widget)
	widget.show()
	app.exec_()


##if __name__=='__main__':
##	Color2(azure)
##	qrgb = QColor(42,42,42)
##	hsv = qrgb.getHsv()
##	qhsv = QColor()
##	qhsv.setHsv(*qrgb.getHsv())
##	qhsv.red(), qhsv.green(), qhsv.blue()

##if __name__=='__main__':
##	from qshot.qt import QtGui,Qt,QtCore
##	from qshot.qt.darkscheme import applyScheme
##	app = QtGui.QApplication([])
##	widget = QtGui.QTreeWidget()
##	widget.resize(400,888)
##	widget.setColumnCount(4)
##	widget.setColumnWidth(0, 120)
##	widget.setColumnWidth(1, 120)
##	for k, c in namedColors.items():
##		item = QtGui.QTreeWidgetItem(widget)
##		color = Color2(c)
##		lightness = color.qcolor.toHsl().lightness()
##
##		item.setBackgroundColor(0, Color2(c).qcolor)
##		item.setForeground(1, Color2(c).qcolor)
##		if lightness > 180:
##			item.setForeground(0, QtGui.QColor('black'))
##		item.setData(0, Qt.DisplayRole, k)
##		item.setData(1, Qt.DisplayRole, k)
##		item.setData(2, Qt.DisplayRole, '{0}, {1}, {2}'.format(*color.rgb))
##		item.setData(3, Qt.DisplayRole, str(lightness))
##		item.setFlags( Qt.ItemIsEditable|Qt.ItemIsSelectable|Qt.ItemIsEnabled)
##
##	applyScheme(widget)
##	widget.show()
##	app.exec_()


##standardColors = {
##    'black': QtCore.Qt.black,
##    'darkBlue': QtCore.Qt.darkBlue,
##    'darkCyan': QtCore.Qt.darkCyan,
##    'darkGray': QtCore.Qt.darkGray,
##    'darkGreen': QtCore.Qt.darkGreen,
##    'darkMagenta': QtCore.Qt.darkMagenta,
##    'darkRed': QtCore.Qt.darkRed,
##    'darkYellow': QtCore.Qt.darkYellow,
##    'gray': QtCore.Qt.gray,
##    'blue': QtCore.Qt.blue,
##    'cyan': QtCore.Qt.cyan,
##    'green': QtCore.Qt.green,
##    'lightGray': QtCore.Qt.lightGray,
##    'magenta': QtCore.Qt.magenta,
##    'red': QtCore.Qt.red,
##    'transparent': QtCore.Qt.transparent,
##    'white': QtCore.Qt.white,
##    'yellow': QtCore.Qt.yellow,
##}