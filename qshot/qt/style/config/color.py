# All the color config and stylesheet classes are an absolute mess, but
# cleaning this up is a lot of work as long as we need to support Qshot 2, so
# leave it for now.
from __future__ import print_function

import time
from copy import deepcopy

import qshot
import qshot.core
from qshot import odict as _odict
from qshot.qt import QtGui,QtCore,Qt
from qshot.qt.color import Color2
from qshot.qsix import long
from qshot.qsix import basestring

# py3 conversion fail
if qshot._GUI_STYLE=='light':
	import qshot.qt.style.config._scheme_light.colors_light as _colorconfig
	import qshot.qt.style.config._scheme_light.stylesheet_light as stylesheet
	import qshot.qt.style.stylesheet.dark_stylesheet as stylesheetOld
	from qshot.qt.style.config._scheme_light.colors_light import (_BASE, _WINDOW, COLORS3, miscColors)
	from qshot.qt.style.config._scheme_light.colors_light import COLORS3 as _COLORS
	from qshot.qt.style.config._scheme_light.colors_light import COLORS3 as COLORS3
else:
	import qshot.qt.style.config._scheme_dark.colors_dark as _colorconfig
	import qshot.qt.style.config._scheme_dark.stylesheet_dark as stylesheet
	import qshot.qt.style.stylesheet.dark_stylesheet as stylesheetOld
	from qshot.qt.style.config._scheme_dark.colors_dark import (_BASE, _WINDOW, COLORS3, miscColors)
	from qshot.qt.style.config._scheme_dark.colors_dark import COLORS3 as _COLORS
	from qshot.qt.style.config._scheme_dark.colors_dark import COLORS3 as COLORS
# /py3 conversion fail

_SAVE_TO_DB = True
PRINT_SCHEME = False

def css_color(color):
	if isinstance(color, (int, long)):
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
        }
        QPushButton::disabled {
            background:  rgb(85,85,85);
            color:  rgb(125,125,125);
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
         }
        QPushButton::disabled {
            background: rgb(85,85,85);
            color:  rgb(125,125,125);
         }""",

    'greyButton2': """
        QPushButton {
	        padding-left:    7px;
	        padding-right:  10px;
	        padding-top:     4px;
	        padding-bottom:  4px;
	        font-weight: bold;
	        /*background: #4479BA;*/
	        background: rgb(100,100,100);
	        color:  white;
	        border: 1px solid rgb(20,20,20);
	        border-radius: 4px;
	    }
	    QPushButton::hover {
	        background: rgb(130,130,130);
	    }
	    QPushButton::disabled {
	        background:  rgb(85,85,85);
	        color:  rgb(125,125,125);
	    }
	    QPushButton::menu-indicator {
	        subcontrol-origin: padding;
	        subcontrol-position: right center;
	        left:0px;
	        right:4px;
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
if qshot._GUI_STYLE == 'light':
	BUTTON_CSS['grey'] = (BUTTON_CSS['grey']
	                            .replace('rgb(100,100,100)', 'rgb(200,200,200)')
	                            .replace('rgb(20,20,20)', 'rgb(70,70,70)'))
	BUTTON_CSS['greyButton2'] = (BUTTON_CSS['greyButton2']
	                             .replace('rgb(100,100,100)', 'rgb(200,200,200)')
	                             .replace('rgb(20,20,20)', 'rgb(70,70,70)'))

BUTTON_CSS['blueButton'] = BUTTON_CSS['blue']
BUTTON_CSS['greyButton'] = BUTTON_CSS['grey']


def buttonStyle(what='', radius=2, padding=4, paddingSide=6, color=80):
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


def greyButtonStyle(size='', radius=4,
                    padding=None,
                    background_color=100, background_color_hover=None, background_color_press=None):
	"""Quick hack to construct the stylesheet for a button. Don't expect this to work too well"""
	hover_color = css_color(background_color_hover or background_color + 10)
	press_color = css_color(background_color_press or background_color + 20)
	background_color = css_color(background_color)

	if size=='medium':
		padding = [10,10,7,7]
	elif not padding:
		padding = [7,7,4,4]

	#padding_left = padding_left or (padding_sides or padding)
	#padding_right = padding_right or (padding_sides or padding)
	#padding_top = padding_top or  padding
	#padding_bottom = padding_bottom or  padding

	BUTTSTYLE = ("""
        QPushButton {{
        	padding-left: {padding[0]}px;
        	padding-right: {padding[1]}px;
        	padding-top: {padding[2]}px;
        	padding-bottom: {padding[3]}px;
        	font-size:11px;
        	background: {background_color};
        	color: #FFF;
	        border: 1px solid rgb(20,20,20);
        	border-radius: {radius}px;
         }}
        QPushButton::hover {{
        	background: {hover_color};
         }}
        QPushButton::pressed {{
        	background: {press_color};
         }}
        QPushButton::menu-indicator {{
        	subcontrol-origin: padding;
        	subcontrol-position: right center;
        	left:21px;
        	right:21px;
        }}""".format(**locals()))
	return BUTTSTYLE

if __name__=='__main__':
	print('DEFAULT')
	print(greyButtonStyle())
	print('\nMEDIUM')
	print(greyButtonStyle(size='medium'))




class StepColorConfig(object):
	##for k, v in self.COLORS3._stepColorsConfig.items():
	##	print "_stepColorsConfig['%s']       = {'rgb': %s}" % (k,v['rgb'])
	_stepColors = _odict()
	#_stepColorsConfig = _colorconfig._stepColorsConfig
	SCHEMES = {}
	currentScheme = ''
	schemeOrder = []
	_stepColors = {}
	__saved_state = {}

	def __init__(self):
		if not self.__saved_state:
			self._init()
			self.__saved_state = self.__dict__

	##@classmethod
	def _init(self, refresh=False):
		if _SAVE_TO_DB:
			self.dbconfig = DbColorConfig()
			return
##			self._orig_config = self.dbconfig.default
##			self._config = deepcopy(self.dbconfig.default['step'])
##			self.currentScheme = self._config['_default']
##		else:
##			import qshot.qt.style.config.settings.color_settings as color_settings
##			self._orig_config = color_settings.COLORS
##			self._config = deepcopy(color_settings.COLORS['step'])
##			self.currentScheme = self._config['_default']
##
##		for k, cnf in self._config['schemes'].items():
##			if 'default' not in cnf:
##				cnf['default'] =  {'rgb': (88, 88, 88)}
##			for step, entry in cnf.items():
##				if 'textColorScheme' not in entry:
##					entry['textColorScheme']  = 'darkbg'
##				entry.update({'step': step,
##			                  'entity_type':'Shot',
##			                  'scheme': k})
##
##		for k, v in self._config['schemes'].items():
##			self.SCHEMES[k] = ColorSheme(k, v)
##
##		for k in sorted(self._config['schemes']):
##			if k not in self.schemeOrder:
##				self.schemeOrder.append(k)

##	def readSCheme(self):
##		from qshot.qt.style.config.settings.color_settings import COLORS

##	callCounter = 0
##	callTime = 0
##	#@classmethod
##	def __stepColors(self, schemeName='', refresh=False):
##		# Called by c:\qvisten_pipeline\qshot-dev\qshot\entities\task\page\task_summary.py getColors2019
##		tm = time.time()
##		if not self.SCHEMES:
##			self._init()
##
##		if isinstance(schemeName, bool):
##			raise TypeError('schemeName')
##
##		if schemeName:
##			self.currentScheme = schemeName
##		else:
##			schemeName = self.currentScheme
##
####		if schemeName not in self.SCHEMES:
####			from qshot.qt.style.config.settings.color_settings import COLORS
####			self.SCHEMES[schemeName] = ColorSheme(schemeName, COLORS['step']['schemes'][schemeName])
##
##		self.callCounter += 1
##		self.callTime += time.time()-tm
##		if self.callCounter % 1000 == 0:
##			print 'stepColors calls: %i, time: %s' % (self.callCounter, round(self.callTime, 3))
##		return self.SCHEMES[schemeName]

	def loadPROJECTSPECIFIC(self, project='', user='', schemeName=None):
		self.SCHEMES.clear()
		from qshot.config.tasks.step import get_steps
		projectname = 'default' if project in ('default','',None) else project['code']

		default = self.dbconfig.default
		if _SAVE_TO_DB:
			if projectname=='default':
				stepconfig = default
			else:
				stepconfig = self.dbconfig.get_config(project, user)
				if stepconfig:
					stepconfig = stepconfig.data
				else:
					stepconfig = default
		else:
			stepconfig =  self._orig_config

		self._currentSchemeListWhatev = deepcopy(stepconfig)
		stepconfig = stepconfig['step']

		for name, scheme in stepconfig['schemes'].items():
			if PRINT_SCHEME:
				print(name);
				for k,v in scheme.items():
					print('   ',k, v['rgb'])

			steps = _odict()
			if 'default' in scheme:
				steps['default'] = scheme['default']
			else:
				steps['default'] = {'rgb': (88, 88, 88)}
			steps['default'].update({'step': '', 'entity_type': '',
				                     'textColorScheme': steps['default'].get('textColorScheme','darkbg')})

			all_steps = {'Asset': get_steps('Asset', projectname),
				         'Shot': get_steps('Shot', projectname)}

			for typ, enttyp_steps in all_steps.items():
				for step in enttyp_steps:
					step_entry = {'entity_type': typ, 'step': step}

					step = str(step)
					step_entry = scheme.get(step) or steps['default'].copy()

					if 'textColorScheme' not in step_entry:
						step_entry['textColorScheme']  = 'darkbg'
					step_entry.update({'step': step, 'entity_type': typ})
					steps[step] = step_entry
					if PRINT_SCHEME:
						print('    >', step_entry['step'], step_entry['rgb'])

			self.SCHEMES[name] = ColorSheme(name, steps) #  for k,v in steps.items():print k, v['rgb']

		setScheme = schemeName or stepconfig['_default']
		self._currentSchemeFucker = self.SCHEMES[setScheme]
		self._scheme_order = sorted(self.SCHEMES.keys())
		self._protected_schemes = stepconfig['_protected_schemes']
		self._default_scheme = stepconfig['_default']

		return self._currentSchemeFucker


	#@classmethod
	def setStepColor(self, step, rgb):
		self._currentSchemeFucker.setColor(step, rgb)

	#@classmethod
	def setTextColor(self, step, textColorScheme):
		self._currentSchemeFucker.setTextColor(step, textColorScheme)

	def save(self, project, user, schemename, rename=''):
		schemeListWhatev = self._currentSchemeListWhatev
		schemeListWhatev.pop('id', None) # jadda jadda
		scheme = self.SCHEMES[schemename]

		data = {}
		for k, v in scheme.items():
			data[k] = {'rgb': v.rgb,
		               'textColorScheme': v.textColorScheme}

		orig = self._currentSchemeListWhatev
		if rename:
			orig['step']['schemes'][rename] = data
		else:
			COLORS['step']['schemes'][schemename] = data

		if _SAVE_TO_DB:
			self.dbconfig.save(project, user, orig)
		else:
			import pprint
			from qshot import Path
			settingspath = r'c:\qvisten_pipeline\qshot-dev\qshot\config2\settings\color_settings.py'

			text = 'COLORS = %s' % pprint.pformat(orig)
			Path(settingspath).write(text)
		self._init(refresh=True)


class DbColorConfig(object):
	__saved_state = {}
	def __init__(self):
		if not self.__saved_state:
			self.__saved_state = {
			    '_default': None,
			    'project_configs': {},
			    'user_configs': {}}
		self.__dict__ = self.__saved_state

	def get_config(self, project, user_id):
##		if projectname and username:
##			conf = self.user_configs.get('username', {}).get('projectname')
		from  qshot.sql.model import Config as C
		query = C.query().filter(C.code=='step_colors')
		if project:
			if isinstance(project, (int, long)):
				query = query.filter(C.project_id==project)
			elif isinstance(project, basestring):
				query = query.filter(C.projectname==project)
			else:
				query = query.filter(C.project_id==project['id'])

		if user_id:
			query = query.filter(C.user_id==user_id)
		return query.first()


	@property
	def default(self):
		from qshot.sql.model import Config as C
		if not self._default:
			default = C.find(C.code=='step_colors', C.projectname=='default')
			if default:
				default = default[0]
			else:
				default = create_default_dconfig()
			self._default = default.data
			self._default['id'] = default.id
		return self._default

	def save(self, project, user, scheme):
		from qshot.sql.model import Config as C; scheme = scheme.copy(); scheme.pop('id',None)
		dbscheme = self.get_config(project, user)
		if dbscheme:
			dbscheme.retired = True

		dbscheme = C(code='step_colors', data=scheme)
		if isinstance(project, (basestring, int, long)):
			import qshot.api.cache as cache
			project = cache.ProjectCache.get(project)
		if project in (None, 'default'):
			dbscheme.projectname='default'
		elif project:
			dbscheme.project_id = project['id']
			dbscheme.projectname = project['code']
		if user:
			raise NotImplementedError('user')

		dbscheme.add_to_session()
		dbscheme.commit()

		if project in (None, 'default'):
			self._default = dbscheme.data
			self._default['id'] = dbscheme.id
		return dbscheme

##	def get_config(self, projectname='default', username=''):
##		if projectname and username:
##			conf = self.user_configs.get('username', {}).get('projectname')
##		from  qshot.sql.model import Config as C
##		query = C.query().filter(C.code=='step_colors')
##		if projectname:
##			query = query.filter(C.projectname=='default')
##		if username:
##			query = query.filter(C.username=='default')







def create_default_dconfig(replace=False, commit=True):
	import qshot.qt.style.config.settings.color_settings as color_settings
	from  qshot.sql.model import Config as C
	from qshot.sql.model import Project

##	pp = Project.find_one(Project.id==1000)
##	c = C(code='asdasdasd', project=pp)
##	c.commit()

	default_config = C.find(C.code=='step_colors', C.projectname=='default')
	if replace and default_config:
		default_config[0].retired = True
	if replace or not default_config:
		default_config = C(code='step_colors', projectname='default')
		if commit:
			default_config.add_to_session()
	default_config.data = color_settings.COLORS
	if commit:
		default_config.commit()
	return default_config


class ColorConfig2(object):
	_qubeHostColors = {}
	_qubeHostColorsConfig = _colorconfig._qubeColorsConfig
	_accordion = {}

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



class ColorSheme(_odict):
	def __init__(self, code, scheme):
		self.init(code, scheme)
		self.__dict__['_changed'] = False

	def init(self, code, scheme):
		from qshot.config.tasks.step_status_config_2017 import STEP2017
		STEP2017 = deepcopy(STEP2017)
		#super(ColorSheme, self)
		sorted_colors = []#[(0, STEP_COLORS['default'])]

		#self.default = scheme['default']
		super(ColorSheme, self).__init__()
		self.default = ColorEntry(code, scheme['default'])

		for step, color in scheme.items():
			if step != 'default':
				if step in STEP2017:
					sorted_colors.append((STEP2017[step].weight, step, color))
				else:
					sorted_colors.append((99999, step, color))
		for (weight, stepcode, configDict) in sorted(sorted_colors):
			entry =  ColorEntry(stepcode, configDict)
			self[stepcode] = entry

		#weighted_config.__dict__['_config'] = COLORS['step']
		self.__dict__['_code'] = code
		self.__dict__['_config'] = scheme
		self.__dict__['_original'] = {}

	def restore(self):
		self.__dict__.clear()
		self.init(self.code, self.scheme)

	def setColor(self, step, rgb):
		if step=='':
			step = 'default' # hmmm
		colorDict = self._config[step].copy()
		colorDict['rgb'] = rgb
		self[step] = ColorEntry(step, colorDict)
		self.__dict__['_changed'] = True

	def setTextColor(self, step, textColorScheme):
		step = step or 'default' # hmm, maybe just set default as step name on ColorEntry
		self[step].setTextColor(textColorScheme)
		self.__dict__['_changed'] = True


class ColorEntry(object):
	def __init__(self, code, colorDict):
		#print  '        ColorEntry',code,colorDict
		self.__originalConfig = colorDict
		self.code = code
		self.__dict__.update(colorDict)
		self.setColor(colorDict['rgb'])

	def setColor(self, rgb):
		c = Color2(rgb)
		self.__dict__.update({'qshotColor': c,
	                          'rgb': rgb,
	                          'hsv':   c.hsv,
	                          'colorDarker':        c.hsvChange(0, 0, -5),
	                          #'colorBrighter':      c.hsvChange(0, 0, 5),
	                          'colorHover':         c.hsvChange(0, 10, 10),
	                          'colorSelected':      c.hsvChange(0, 20, 20),
	                          'colorSelectedDark':  c.hsvChange(0, 20, 15),
	                          #'colorSelectedHoverDark': c.hsvChange(0, 30, 15),
	                          #'colorSelectedHover': c.hsvChange(0, 30, 25),
	                          'qbrush':   c.qbrush,
	                          'qcolor':   c.qcolor,
		                      'lightness': c.qcolor.toHsl().lightness()})
##		if self.lightness > 150:
##			self.textColor = QtGui.QColor(40,40,40)
##		else:
##			self.textColor = QtGui.QColor(220,220,220)

		self.setTextColor(self.textColorScheme)
		self.colorSelectedHover     =  self.colorSelected.hsvChange(0, 10, 10)
		self.colorSelectedHoverDark =  self.colorSelectedDark.hsvChange(0, 10, 10)
		for k in ('colorDarker',  'colorHover',
	              'colorSelected', 'colorSelectedHover',
	              'colorSelectedDark', 'colorSelectedHoverDark'):
			setattr(self, k.replace('color','qbrush'), self[k].qbrush)

	def setTextColor(self, textColorScheme):
		if textColorScheme=='lightbg':
			self.textColor = QtGui.QColor(40,40,40)
		else:
			self.textColor = QtGui.QColor(220,220,220)
		self.textColorScheme = textColorScheme


	def __getitem__(self, k):
		return self.__dict__[k]

# global instance
COLORCONFIG_STEP = StepColorConfig()