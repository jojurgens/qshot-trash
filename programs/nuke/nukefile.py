from qshot.lib.qpath import Path

class WriteNode(object):
	def __init__(self, file = '', proxy = '', **kwargs):
		kwargs.update(locals().copy())
		del(kwargs['self'], kwargs['kwargs'])
		self.__dict__ = kwargs

class Root(object):
	def __init__(self, name='', first_frame = None, last_frame = None, **kwargs):
		kwargs.update(locals().copy())
		del(kwargs['self'], kwargs['kwargs'])
		self.__dict__ = kwargs


class NukeFile(Path):
	'''
	Represents the path to a Nuke script file (.nk), with methods for extracting
	data for the Read, Write and Root nodes.

	``NukeFile`` inherits from ``qpath.Path``, so a lot of path related methods are
	available on it. See the documentation for ``Path`` for more about these.

	Nuke data is extracted by reading the actual Nuke file as text and parsing
	each line.
	'''

	def get_root(self):
		knobs = []
		node = {'userKnobs':[]}
		gotit = False
		for line in open(self):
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
		for i, line in enumerate(open(self)):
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
	nf = NukeFile("P:\stratos\stratos_madcon/footage\q002.0\q002.0_s001.0\comp\q002.0_s001.0_comp_v004_sel.nk")
	writenodes = nf.get_writenodes()
	root = nf.get_root()
	1