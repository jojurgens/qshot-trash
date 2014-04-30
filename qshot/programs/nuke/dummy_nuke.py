'''Placeholder classes, replacing real nuke classes.
Used when debugging Nuke Python scripts standalone.'''

DUMMY_PROJECT = 'pelle2'
DUMMY_SEQ = 'q060.0'
DUMMY_SHOT = 'q060.0_s002.0'

##def get_projectname():
##	return DUMMY_PROJECT
##
##def get_seqname():
##	return DUMMY_SEQ
##
##def get_shotname():
##	return DUMMY_SHOT

def ask(text):
	print text

def message(text):
	print text

def scriptOpen(pth):
	return pth

def scriptClear():
	pass

def scriptSaveAs(pth):
	print 'save as', pth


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


class NukeNode(object):
	def __init__(self, name, knobs=None, class_=None):
		self._name = name
		self._knobs = {
		    'name': Knob('name', name)
		}
		self.class_ = class_
		if knobs:
			for key, value in knobs:
				self._knobs[key] = Knob(key, value)


	def __getitem__(self, k):
		if k not in self._knobs:
			self._knobs[k] = Knob(k)
		return self._knobs[k]

##	def __setitem__(self, k, v):
##		setattr(self, k, v)
##	setValue = __setitem__

##	def __getitem___(self, k):
##		return Knob(k, v)

	def knob(self, name):
		if name not in self._knobs:
			self._knobs[name] = Knob(name)
		return self._knobs[name]

	def name(self):
		return self._name

	def allKnobs(self):
		return self._knobs

	def Class(self):
		return self.class_


class Gizmo(NukeNode):
	def __init__(self, name, __renderpass):
		super(Gizmo, self).__init__(name)
		self['q_renderpass'].setValue(__renderpass)


class BackdropNode(NukeNode):
	pass

class WriteNode(NukeNode):
	pass

class ReadNode(NukeNode):
	pass

class root(NukeNode):
	def __init__(self):
		super(root, self).__init__(
		    'N:/%s/footage/%s/shots/%s/comp/%s_v001_jjtest.nk'\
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

def allNodes(match_str=''):
	if match_str=='BackdropNode':
		return [BackdropNode('Render_Info')]
	if match_str=='Write':
		return [WriteNode('qWrite_master'), WriteNode('qWrite_lowres')]
	return READNODES


##class ReadNode(object):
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
