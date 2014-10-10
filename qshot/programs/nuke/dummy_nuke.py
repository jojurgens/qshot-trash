'''Placeholder classes, replacing real nuke classes.
Used when debugging Nuke Python scripts standalone.'''

DUMMY_PROJECT = 'pelle2'
DUMMY_SEQ = 'q060.0'
DUMMY_SHOT = 'q060.0_s002.0'

class Foo(object):
	def __init__(self, **kwargs):
		print kwargs

Bar = type('Foo', ((object,)), {'x':1,'y': '2'})

x  = Bar()

x

"""
class DummyNuke(object):
	def __init__(self):
		def _get_dummy_nodes(nodetype):
			nodeclass = Write
			if nodetype.lower() == 'read':
				nodeclass = Read

			return [nodeclass(nodetype.capitalize()+'1', [('file', '/render/shot1/shot1.%04d.exr')]),
					nodeclass(nodetype.capitalize()+'2', [('file', '/render/shot1/shot1.%04d.jpeg')])]

		self._VALUES = {
		    'proxy': '',
		    'nodes': {'Write': _get_dummy_nodes('Write'),
		              'Read': _get_dummy_nodes('Read'),
		              'qRead': _get_dummy_nodes('qRead')},
		    'messages': [],
		    'plugins': {'sapphire': False,
		                'neatvideo': False}
		}

	def animationStart(self):
		return 1
	def animationEnd(self):
		return 100
	def animationIncrement(self):
		return 1

	def root(self):
		class kjhjh(object):
			def __init__(self, values):
				self._VALUES = values
			def value(self):
				return self._VALUES
		return {'proxy': kjhjh(self._VALUES['proxy'])}

	def message(self, text):
		self._VALUES['messages'].append(text)

	def allNodes(self, what=''):
		if not what:
			if self._VALUES['plugins']['neatvideo']:
				return [dummy_nuke.NukeNode('neatvideo', class_='OFXcom.absoft.neatvideo_v2')]
			if self._VALUES['plugins']['sapphire']:
				return [dummy_nuke.NukeNode('neatvideo', class_='.sapphire.')]
			return []

		return self._VALUES['nodes'][what]
"""

class DummyNuke(object):
	def _enablePlugins(self, what, state):
		self._VALUES['plugins'][what] = state

	def animationStart(self):
		return 1
	def animationEnd(self):
		return 100
	def animationIncrement(self):
		return 1

	def root(self):
		class kjhjh(object):
			def __init__(self, values):
				self._VALUES = values
			def value(self):
				return self._VALUES
		return {'proxy': kjhjh(self._VALUES['proxy'])}

	def message(self, text):
		self._VALUES['messages'].append(text)

##	def allNodes(self, what=''):
##		if what=='BackdropNode':
##			return [BackdropNode('Render_Info')]
##		if what=='Write':
##			return [Write('qWrite_master'), Write('qWrite_lowres')]
##		elif what in self._VALUES:
##			return self._VALUES['nodes'][what]
##		else:
##			return self._VALUES['nodes']['Read'] + self._VALUES['nodes']['Write']
	def allNodes(self, what=''):
		if what:
			return self._VALUES['nodes'][what]
##		if not what:
##			if self._VALUES['plugins']['neatvideo']:
##				return [dummy_nuke.NukeNode('neatvideo', class_='OFXcom.absoft.neatvideo_v2')]
##			if self._VALUES['plugins']['sapphire']:
##				return [dummy_nuke.NukeNode('neatvideo', class_='.sapphire.')]
		return self._VALUES['nodes']['Read'] + self._VALUES['nodes']['Write'] + self._VALUES['nodes']['qRead']

	def ask(self, text):
		print text

	def message(self, text):
		self._VALUES['messages'].append(text)

	def scriptOpen(self, pth):
		return pth

	def scriptClear(self):
		pass

	def scriptSaveAs(self, pth):
		print 'save as', pth

	def __getattr__(self, key):
		classes = {
		    'Knob': Knob,
		    'BackdropNode': BackdropNode,
		    'Write': Write,
		    'Read': Read}
		return classes[key]

class NukeNode(object):
	_className = ''
	def __init__(self, name, knobs=None):
		self._name = name
		self._knobs = {
		    'name': Knob('name', name),
		    'disable': Knob('disable', False)
		}
		#self.class_ = class_
		if knobs:
			for key, value in knobs:
				self._knobs[key] = Knob(key, value)

	def __getitem__(self, k):
		if k not in self._knobs:
			self._knobs[k] = Knob(k)
		return self._knobs[k]

	def knob(self, name):
		if name not in self._knobs:
			self._knobs[name] = Knob(name)
		return self._knobs[name]

	def name(self):
		return self._name

	def allKnobs(self):
		return self._knobs

	def Class(self):
		return self.__class__.__name__

class Knob(object):
	def __init__(self, name, value=None):
		self._name = name
		self._value = value

	def name(self):
		return self._name

	def value(self):
		return self._value

	def setValue(self, value):
		self._value = value


class BackdropNode(NukeNode): pass
class Write(NukeNode): pass
class Read(NukeNode): pass

class Gizmo(NukeNode):
	def __init__(self, name, __renderpass):
		super(Gizmo, self).__init__(name)
		self['q_renderpass'].setValue(__renderpass)

class root(NukeNode):
	def __init__(self):
		super(root, self).__init__(
		    'n:/%s/footage/%s/shots/%s/comp/%s_v001_jjtest.nk'\
		    % (DUMMY_PROJECT, DUMMY_SEQ, DUMMY_SHOT, DUMMY_SHOT)
		)

# dodoodelido Projet setting for standard render passes
READNODES = [
	    Gizmo('qRead_master', 'beauty'),
	    Gizmo('qRead_background', 'background'),
	    Gizmo('qRead_environment', 'environment'),
	    Gizmo('qRead_cross_hatching', 'cross_hatching'), # rulletrappen
	    Gizmo('qRead_p', 'p'),
	    Gizmo('qRead_zdepth', 'zdepth')]

def _get_dummy_nodes(nodetype):
	nodeclass = Write
	if nodetype.lower() == 'read':
		nodeclass = Read

	return [nodeclass(nodetype.capitalize()+'1', [('file', '/render/shot1/shot1.%04d.exr')]),
            nodeclass(nodetype.capitalize()+'2', [('file', '/render/shot1/shot1.%04d.jpeg')])]

DummyNuke._VALUES = {
        'proxy': '',
        'nodes': {'Write': _get_dummy_nodes('Write'),
                  'Read': _get_dummy_nodes('Read'),
                  'qRead': _get_dummy_nodes('qRead')},
        'messages': [],
        'plugins': {'sapphire': False,
                    'neatvideo': False}
    }

##def allNodes(match_str=''):
##	if match_str=='BackdropNode':
##		return [BackdropNode('Render_Info')]
##	if match_str=='Write':
##		return [Write('qWrite_master'), Write('qWrite_lowres')]
##	return READNODES


##class Read(object):
##	def __init__(self, name):zdepth
##		self._name = name
##	def name(self):
##		return self._name
##
##	def allKnobs(self):
##		return [Knob(x) for x in ['name', 'help', 'onCreate', 'onDestroy',
##		                          'knobChanged', 'updateUI', 'autolabel', 'panel', 'tile_color', 'gl_color',
##		                          'label', 'note_font', 'note_font_size', 'note_font_color', '', 'selected',
##		                          'xpos', 'ypos', 'icon', 'indicators', 'hide_input', 'cached', 'disable',
##		                          'dope_sheet', 'postage_stamp', 'postage_stamp_frame', '', '',
##		                          'lock_connections', 'mapsize', 'window', 'gizmo_file', 'User', 'file',
##		                          'cacheLocal', 'format', 'proxy', 'proxy_format', 'first', 'before', 'last',
##		                          'after', 'frame_mode', 'frame', 'origfirst', 'origlast', 'on_error',
##		                          'reload', 'colorspace', 'premultiplied', 'raw', 'auto_alpha',
##		                          'q_template_strings', 'q_footage_loaded', 'q_layer', 'q_version',
##		                          'q_location', 'q_custom', 'q_refresh', 'clear_file_paths']]
