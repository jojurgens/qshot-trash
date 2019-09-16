import qshot
qshot.RAISE_HELL('qshot.puke deprecated!')
from qshot.lib.dicts import sdict
from qshot.lib.qpath import Path

class ReadNode(sdict):
	def __init__(self, file = '', proxy = '', **kwargs):
		kwargs.update(locals().copy())
		del(kwargs['self'], kwargs['kwargs'])
		super(ReadNode, self).__init__(kwargs)

class WriteNode(sdict):
	def __init__(self, file = '', proxy = '', **kwargs):
		kwargs.update(locals().copy())
		del(kwargs['self'], kwargs['kwargs'])
		super(WriteNode, self).__init__(kwargs)

class Root(sdict):
	def __init__(self, name='', first_frame = None, last_frame = None, **kwargs):
		kwargs.update(locals().copy())
		del(kwargs['self'], kwargs['kwargs'])
		super(Root, self).__init__(kwargs)


class NukeFile(Path):
	'''
	Represents the path to a Nuke script file (.nk), with methods for extracting
	data for the Read, Write and Root nodes.

	``NukeFile`` inherits from ``qpath.Path``, so a lot of path related methods are
	available on it. See the documentation for ``Path`` for more about these.

	Nuke data is extracted by reading the actual Nuke file as text and parsing
	each line.
	'''
	def __init__(self, filepath, lazy=True):
		super(NukeFile, self).__init__(filepath)
		self._lines = self.lines()
		self.nuke_version = ' '.join(self._lines[1].split(' ')[1:])
		self.nuke_version_number = float(self._lines[1].split(' ')[1])
		if not lazy:
			self.root = self.get_root()
			self.readnodes = self.get_readnodes()
			self.writenodes = self.get_writenodes()
			self.plugins = self.get_plugins()
		self.data = dict((k,v) for k,v in self.__dict__.items()
		                 if k not in ('_lines','data'))
		self

	def get_root(self):
		knobs = []
		node = {'userKnobs':[]}
		gotit = False
		for line in self._lines:
			line = line.strip()
			if line.startswith('Root {'):
				gotit = True
				continue
			if gotit:
				if line.startswith('}'):
					return Root(**node)
				else:
					if line.startswith('addUserKnob'):
						node['userKnobs'].append(line.partition(' ')[2])
					else:
						key, value = self._parse_line(line)
						node[key] = value


	def get_writenodes(self):
		nodes = []
		gotit = False
		current_node = {}
		for i, line in enumerate(self._lines):
			if line.startswith('Write {'):
				gotit = True
				continue
			if gotit:
				if line.startswith('}'):
					nodes.append(WriteNode(**current_node))
					current_node = {}
					gotit = False
				else:
					key, value = self._parse_line(line)
					current_node[key] = value
		return nodes


	def get_readnodes(self):
		nodes = []
		gotit = False
		current_node = {}
		for i, line in enumerate(self._lines):
			if line.startswith('Read {') or line.startswith('qRead {') or line.startswith('DeepRead {'):
				gotit = True
				current_node['qRead'] = line.startswith('qRead {')
				continue
			if gotit:
				if line.startswith('}'):
					nodes.append(ReadNode(**current_node))
					current_node = {}
					gotit = False
				elif line:
					key, value = self._parse_line(line)
					current_node[key] = value
		return nodes


	def get_plugins(self):
		plugins = {
		    'Sapphire': False,
		    'NeatVideo': False,
		    'Vray': False
		}
		for line in self._lines:
			if 'OFXcom.absoft.neatvideo_v2' in line:
				plugins['NeatVideo'] = True
			if 'VRay' in line:
				plugins['Vray'] = True
			if '.sapphire.' in line:
				plugins['Sapphire'] = True
			if all(plugins.values()):
				break
		return plugins


	def _parse_line(self, line):
		splat = line.strip().partition(' ')
		if len(splat)==3:
			key, value = splat[0], splat[2]
			#if all([x.isdigit() for x in value]):
			#	value = int(value)
			#elif all([(x.isdigit() or x=='.']
			if (value[0], value[-1]) == ('"','"'):
				value = value[1:-1]
			elif value == 'true':
				value = True
			elif value == 'false':
				value = False
			elif all([(x.isdigit() or x=='.') for x in value]):
				value = float(value)
			elif all([x.isdigit() for x in value]):
				value = int(value)
		return key, value



if __name__ == '__main__':
	nf = NukeFile((r"N:\kutoppen\footage\q027.0\shots\q027.0_s002.5\comp"
	               r"\q027.0_s002.5_comp_mattis_v002.nk"), lazy=False)

	nf2 = NukeFile((r"G:\solan3\footage\q022.0\shots\q022.0_s001.0\comp"
	                r"\q022.0_s001.0_comp_v004_alv.nk"), lazy=False)
	nf2
