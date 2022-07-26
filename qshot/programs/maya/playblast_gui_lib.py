from __future__ import print_function
# Old crap gui script, moved from QScripts
from future.utils import raise_
import random
from qshot.qsix import unicode
from qshot.qsix import basestring
from qshot.qsix import range2

try:
	import pymel.all as p
	import maya.cmds as m
except:
	import qscripts.apps.maya.debug._fake_pymel as p

from qshot import odict

def refresh():
	pass

def getControlName(type):
	controls = sorted(m.lsUI(controls=True))
	for i in range2(1, 10000):
		name = '%s%s' % (type, i)
		if not p.control(name, q=True, ex=True):
			return name

class Field(unicode):
	'''Builds a Maya gui control with get/setValue methods.

	Guesses the type (textField, checkBox, etc) based on the data type of passed
	``value``. For example...::

	   import maya.cmds as m
	   def demo():
	      def yeah(args):
	          for f in fields:
	              print f.type, '\t', f.getValue()

	      wn = p.window(w=44, h=88)
	      p.columnLayout()
	      fields = [
	          Field('tf', 'happy text'), # str -> textField
	          Field('if', 1),            # int -> intField
	          Field('ff', 1.2),          # float -> floatField
	          Field('cb', True),         # bool -> checkBox
	          Field('om', ['a','b','c'])]# list/tuple -> optionMenu
	      p.button(l='YEAH!', c=yeah)
	      p.showWindow()
	      p.window(wn, e=1)
	'''

	def __new__(self, value=None, name='', parent='', type='', **kwargs):
		#textWidth and textWidth or parent.textWidth
		kwargs.pop('allowblank',0)
		num = str(random.randint(1111, 9999))

		if 'v' in kwargs:
			value=kwargs['v']

		if not value:
			if type in ('textField', 'str', str, unicode):
				value = ''
			if type in ('checkBox', 'boolean', 'bool', bool):
				value = False
			if type == 'intField':
				value = 0
			if type == 'floatField':
				value = 0.0

		# textField
		if isinstance(value, basestring):
			name = name or 'textField'+num
			value = value or ''
			self.control = p.textField(name, text=unicode(value), **kwargs)
			self.dataType = 'str'

		# checkBox
		elif isinstance(value, bool):
			name = name or 'checkBox'+num
			if kwargs.get('label',kwargs.get('l')):
				label = kwargs.pop('label',kwargs.pop('l'))
			else:
				label = ''
			self.control = p.checkBox(name, v=value, l=label, **kwargs)
			self.dataType = 'bool'

		# intField
		elif isinstance(value, int):
			name = name or 'intField'+num
			value = value or False
			self.control = p.intField(name, v=value, **kwargs)
			self.dataType = 'int'

		# floatField
		elif isinstance(value, float):
			name = name or 'floatField'+num
			self.control = p.floatField(name, v=value, **kwargs)
			self.dataType = 'float'

		# optionMenu
		elif isinstance(value, (list, tuple)):
			name = name or 'optionMenu'+num
			self.control = p.optionMenu(name, **kwargs)
			for val in value:
				val = unicode(val)
				p.menuItem('menuItem_' + val.replace(' ', '_'), label = val)
			self.dataType = 'list'

		else:
			print('Shit fucjk', name, value)
			self.control = ''

		return unicode.__new__(self, self.control)

	def __init__(self, value=None, name='', parent='', type='', **kwargs):

		self.parent = parent
		self.name = name
		self.defaultValue = value
		self.kwargs = kwargs

		if 'v' in kwargs:
			value=kwargs.pop('v')

		if type:
			self.type = type
		else:
			if isinstance(value, basestring):
				self.type = 'textField'
			elif isinstance(value, bool):
				self.type = 'checkBox'
			elif isinstance(value, int):
				self.type = 'intField'
			elif isinstance(value, float):
				self.type = 'floatField'
			elif isinstance(value, list):
				self.type = 'optionMenu'
			else:
				self.type = None

	def getValue(self):
		if self.type == 'optionMenu':
			# TODO: investigate MAYA 2011 DIFFERENCE?????!!!!!
			return p.optionMenu(self, q=1, v=1)
##			selected = p.optionMenu(self, q=1, v=1)
##			item = p.optionMenu(self, q=1, itemListShort=1)[selected-1]
##			return p.menuItem(item, q=1, label=1)
		elif self.type == 'textField':
			return p.textField(self, q=1, text=1)
		elif self.type == 'checkBox':
			return p.checkBox(self, q=1, v=1)
		elif self.type == 'intField':
			return p.intField(self, q=1, v=1)
		elif self.type == 'floatField':
			return p.floatField(self, q=1, v=1)

	def setValue(self, value):
		#if not self.verify(value)
		if self.type == 'textField':
			m.textField(self, e=1, text=value)
		elif self.type == 'checkBox':
			m.checkBox(self, e=1, v=value)
		elif self.type == 'intField':
			m.intField(self, e=1, v=value)
		elif self.type == 'floatField':
			m.floatField(self, e=1, v=value)
		elif self.type in ('menu', 'optionMenu'):
			foundIt = False
			menuItems = p.optionMenu(self, q=1, itemListLong=1)
			labels = [m.menuItem(mm, q=1, l=1) for mm in menuItems]
			if value in labels:
				m.optionMenu(self, e=1, select=(labels.index(value)+1))
			else:
##			labels.index
##			for i, mm in enumerate(menuItems):
##				if p.menuItem(mm, q=1, l=1)==value:
##					m.optionMenu(self, e=1, select=(i+1))
##					foundIt = True
##					break
##			if not foundIt:
				raise_(Exception, 'Value %s does not exist in optionMenu %s' % (value, self.name))

	def verify(self):
		global BUILT
		if BUILT is False:
			return True
		if self.getValue()=='' and self.kwargs.get('allowblank') is False:
			m.confirmDialog(t='Error', m="The '%s' field can't be empty" % self.name)
			#print "The '%s' field can't be empty" % self.name
			return False
		return True

class Field2(Field):
	__count__ = -1
	widgetTypes = {
		    'text':     ('text', 'textField', 'lineEdit', 'str', str, unicode),
		    'int':      ('int', 'intField', 'qt', 'int', int),
		    'float':    ('float', 'floatField', 'qt', float),
		    'checkBox': ('checkBox', 'bool', bool),
		    'radioButtons': ('radioButtons',),
		    'optionMenu': ('optionMenu','menu')
		}

	def getWidgetType(self, type):
		for k, names in self.widgetTypes():
			if type in names:
				return k

	def __new__(class_, widgetType, value=None, name='', parent='',
	            default=None, **kwargs):
		#textWidth and textWidth or parent.textWidth
		class_.__count__ += 1
		num = str(class_.__count__)

		if 'v' in kwargs:
			value=kwargs.pop('v')

		kwargs.pop('allowblank',0)

		typ = ''
		for k, names in class_.widgetTypes.items():
			if widgetType in names:
				typ = k
				break
		widgetType = typ

		if not value:
			if widgetType == 'text':
				value = ''
			if widgetType == 'checkBox':
				value = False
			if widgetType == 'int':
				value = 0
			if widgetType == 'float':
				value = 0.0

		if ('enterCommand' in kwargs or 'ec' in kwargs)\
		   and 'alwaysInvokeEnterCommandOnReturn' not in kwargs:
			# Make return key work like enter key
			kwargs['alwaysInvokeEnterCommandOnReturn'] = True

		# textField
		if widgetType == 'text':
			name = name or 'textField'+num
			value = value or ''
			class_.control = p.textField(name, text=unicode(value), **kwargs)
			class_.dataType = 'str'

		# checkBox
		elif widgetType == 'checkBox':
			name = name or 'checkBox'+num
			if kwargs.get('label',kwargs.get('l')):
				label = kwargs.pop('label',kwargs.pop('l'))
			else:
				label = ''
			class_.control = p.checkBox(name, v=value, l=label, **kwargs)
			class_.dataType = 'bool'

		# intField
		elif widgetType == 'int':
			name = name or 'intField'+num
			value = value or False
			class_.control = p.intField(name, v=value, **kwargs)
			class_.dataType = 'int'

		# floatField
		elif widgetType == 'float':
			name = name or 'floatField'+num
			class_.control = p.floatField(name, v=value, **kwargs)
			class_.dataType = 'float'

		# optionMenu
		elif widgetType == 'optionMenu':
			name = name or 'optionMenu'+num
			class_.control = p.optionMenu(name, **kwargs)
			for val in value:
				val = unicode(val)
				p.menuItem('menuItem_' + val.replace(' ', '_'), label = val)
			class_.dataType = 'list'

		else:
			raise TypeError('No idea what kind of widget to build')

		return unicode.__new__(class_, class_.control)

	def __init__(self, widgetType, value='', name='', parent='',
	             default=None, **kwargs):

		self.parent = parent
		self.name = name
		if default:
			self.defaultValue = default
		elif widgetType!='optionMenu':
			self.defaultValue = value
		else:
			self.defaultValue = ''

		self.kwargs = kwargs

		if widgetType == 'text':
			self.widgetType = 'textField'
			self.dataType = 'str'

		elif widgetType in ('textField', 'scrollField'):
			self.widgetType = widgetType
			self.dataType = 'str'

		elif widgetType in ('bool', 'checkBox'):
			self.widgetType = 'checkBox'
			self.dataType = 'bool'

		elif widgetType in ('int', 'intField'):
			self.widgetType = 'intField'
			self.dataType = 'int'

		elif widgetType in ('float', 'floatField'):
			self.widgetType = 'floatField'
			self.dataType = 'float'

		elif widgetType in ('list', 'optionMenu'):
			self.widgetType = 'optionMenu'
			self.dataType = 'list'

		else:
			raise TypeError('Unknown widget type: ' + widgetType)

		if widgetType == 'optionMenu' and self.defaultValue:
			self.setValue(self.defaultValue)


	def getValue(self):
		if self.widgetType == 'optionMenu':
			return p.optionMenu(self, q=1, v=1)
##			# TODO: investigate MAYA 2011 DIFFERENCE?????!!!!!
##			selected = p.optionMenu(self, q=1, v=1)
##			item = p.optionMenu(self, q=1, itemListShort=1)[selected-1]
##			return p.menuItem(item, q=1, label=1)

		elif self.widgetType in ('textField', 'scrollField'):
			return p.textField(self, q=1, text=1)

		elif self.widgetType == 'checkBox':
			return p.checkBox(self, q=1, v=1)

		elif self.widgetType == 'intField':
			return p.intField(self, q=1, v=1)

		elif self.widgetType == 'floatField':
			return p.floatField(self, q=1, v=1)

	def setValue(self, value):
		#if not self.verify(value)
		if self.widgetType == 'textField':
			m.textField(self, e=1, text=value)

		elif self.widgetType == 'checkBox':
			m.checkBox(self, e=1, v=value)

		elif self.widgetType == 'intField':
			m.intField(self, e=1, v=value)

		elif self.widgetType == 'floatField':
			m.floatField(self, e=1, v=value)

		elif self.widgetType in ('menu', 'optionMenu'):
			foundIt = False
			menuItems = p.optionMenu(self, q=1, itemListLong=1)
			labels = [m.menuItem(mm, q=1, l=1) for mm in menuItems]
			if value in labels:
				m.optionMenu(self, e=1, select=(labels.index(value)+1))
			else:
##			labels.index
##			for i, mm in enumerate(menuItems):
##				if p.menuItem(mm, q=1, l=1)==value:
##					m.optionMenu(self, e=1, select=(i+1))
##					foundIt = True
##					break
##			if not foundIt:
				raise_(Exception, 'Value %s does not exist in optionMenu %s' % (value, self.name))

class OptionMenu(unicode):
	__count__ = -1
	def __new__(class_, name='', items=None, value=None, **kwargs):
		class_.__count__ += 1
		num = str(class_.__count__)
		name = name or 'optionMenu'+num #

		class_.control = p.optionMenu(name, **kwargs)

		return unicode.__new__(class_, str(class_.control))

	def __init__(self, name='', items=None, value=None, **kwargs):

		self.parent = kwargs.get('parent', p.setParent(q=1)) # does p.setParent(q=1) work?
		self.name = name
		self.menuItems = odict()
		self.deaultValue = value

		for item in items:
			internalName, displayName = '', ''
			if isinstance(item, (list, tuple)):
				# menuItem's been passed as (internalName, displayName)
				assert len(item)==2
				internalName = item[0]
				displayName = unicode(item[1])
			else:
				internalName = item
				displayName = unicode(item)

			menuItem = p.menuItem('menuItem_' + displayName.replace(' ', '_'),
			                  label = displayName)
			menuItem.__dict__['_internalName'] = internalName

			self.menuItems[displayName] = {
			    'displayName': displayName,
			    'internalName': internalName,
			    'menuItem': menuItem}

		if self.deaultValue:
			self.setValue(self.deaultValue)


	def getValue(self, displayNameOnly=True):
		if displayNameOnly:
			return p.optionMenu(self, q=1, v=1)
		else:
			selected = p.optionMenu(self, q=1, v=1)
			return self.menuItems[selected]


	def getMenuItem(self, displayName=''):
		displayName = displayName or self.getValue()
		return self.menuItems[displayName]


	def setValue(self, value):
		# todo: get/set using internalName, index or displayName
		foundIt = False
		menuItems = p.optionMenu(self, q=1, itemListLong=1)
		labels = [m.menuItem(mm, q=1, l=1) for mm in menuItems]
		if value in labels:
			m.optionMenu(self, e=1, select=(labels.index(value)+1))
		else:
##			labels.index
##			for i, mm in enumerate(menuItems):
##				if p.menuItem(mm, q=1, l=1)==value:
##					m.optionMenu(self, e=1, select=(i+1))
##					foundIt = True
##					break
##			if not foundIt:
			raise_(Exception, 'Value %s does not exist in optionMenu %s' % (value, self.name))

	# just some dummy functions to provide the same interface as Field:
	def getWidgetType(self):
		return 'optionMenu'



##class TextField(p.textField):
##	type = 'textField'
##	def __init__(self, name, value='', type='', **kwargs):
##
##		self.name = name
##		self.defaultValue = value
##		self.flags = kwargs
##		self.type = kwargs
##
##		super(TextField, self).__init__(**kwargs)
##
##		self.parent = p.setParent(q=1)
##		self.setValue(value)
##
##def _textFieldTest():
##	with p.window() as win:
##		with p.columnLayout():
##			tex = TextField('hello', 'banana')
##	win.show()
##	return tex
##_textFieldTest()


def demo_field():
	def yeah(args):
		for f in fields:
			print(f.type, '\t', f.getValue())

	doc = ('qscripts.apps.maya.gui.widgets.Field:\n\n' + Field.__doc__ + '''

--------------------------------------------------------------------------------

For the record, here's the unit test that goes with this window:

def test_field():
	import qscripts.apps.maya.gui.widgets as wdg
	window = wdg.demo_field()

	expect = [u'str', u'int', u'float', u'bool', u'list', u'demo_field_button']
	fieldNames = [child.split('|')[-1] for child in window.mainLayout.getChildren()[0].getChildren()]

	if not fieldNames == expect:
		raise AssertionError('test_field: Expected children: %s; got %s'\
		                     % ', '.join(expect), ', '.join(fieldNames))

	p.deleteUI(window)''')

	if p.window('demo_field', q=1, ex=1):
		p.deleteUI('demo_field')

	with p.window('demo_field') as win:#'dbbd%s'%random.randint(1,666)
		win.setWidthHeight((700, 500))
		with p.verticalLayout() as layout:
			win.mainLayout = layout
			with p.columnLayout() as col:
				fields = [
					Field('happy text', name='str'),    # str -> textField
					Field(1, name='int'),               # int -> intField
					Field(1.2, name='float'),           # float -> floatField
					Field(True, name='bool'),           # bool -> checkBox
					Field(['a','b','c'], name='list')]  # list/tuple -> optionMenu
				p.button('demo_field_button', l='YEAH!', c=yeah)
			text = p.scrollField(font='smallFixedWidthFont', parent=layout, text=doc)
		layout.redistribute(1,5)
	win.show()
	return win

def demo_field2():
	# import qscripts.apps.maya.gui.widgets as wdg
	def yeah(args):
		for f in fields:
			print(f.type, '\t', f.getValue())

	doc = ('qscripts.apps.maya.gui.widgets.Field:\n\n' + Field.__doc__ + '''

--------------------------------------------------------------------------------

For the record, here's the unit test that goes with this window:

def test_field():
	import qscripts.apps.maya.gui.widgets as wdg
	window = wdg.demo_field()

	expect = [u'str', u'int', u'float', u'bool', u'list', u'demo_field_button']
	fieldNames = [child.split('|')[-1] for child in window.mainLayout.getChildren()[0].getChildren()]

	if not fieldNames == expect:
		raise AssertionError('test_field: Expected children: %s; got %s'\
		                     % ', '.join(expect), ', '.join(fieldNames))

	p.deleteUI(window)''')

	if p.window('demo_field', q=1, ex=1):
		p.deleteUI('demo_field')

	with p.window('demo_field') as win:#'dbbd%s'%random.randint(1,666)
		win.setWidthHeight((700, 500))
		with p.verticalLayout() as layout:
			win.mainLayout = layout
			with p.columnLayout() as col:
				fields = [
				    Field2('text',     'happy text'),    # str -> textField
					Field2('int',      1, name='int'),               # int -> intField
					Field2('float',    1.2, name='float'),           # float -> floatField
					Field2('checkBox', True, name='bool'),           # bool -> checkBox
					Field2('optionMenu', ['a','b','c'], name='list')]  # list/tuple -> optionMenu
				p.button('demo_field_button', l='YEAH!', c=yeah)
			text = p.scrollField(font='smallFixedWidthFont', parent=layout, text=doc)
		layout.redistribute(1,5)
	win.show()
	return win

def test():
	# Just create a window containing a few Field widgets; assert children, then close
	import qscripts.apps.maya.gui.widgets as wdg
	window = wdg.demo_field()

	expect = [u'str', u'int', u'float', u'bool', u'list', u'demo_field_button']
	fieldNames = [child.split('|')[-1] for child in window.mainLayout.getChildren()[0].getChildren()]

	if not fieldNames == expect:
		raise AssertionError('test_field: Expected children: %s; got %s'\
		                     % ', '.join(expect), ', '.join(fieldNames))

	##window.close() we need this
	p.deleteUI(window)
	''' pymel bug?
	window.clear() raises AttributeError: 'Window' object has no attribute 'getChildArray'
	Layout > clear > children = self.getChildArray() '''
