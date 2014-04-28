import os, sys
try:
	from qpath import Path
except:
	sys.path.append(os.path.dirname(os.path.dirname(__file__)) + '/packages/qpath')
	from qpath import Path

# subfolders we may expect to find in an asset's folder
ASSET_SUBDIRS = ('assetdev', 'design', 'texture')
#SEQUENCE_FORMAT = ('az', '03d', '.', 'd)
SEQUENCE_PREFIX = 'q'
SHOT_PREFIX = 's'

CONFIG = {
##    'common':{
##        'padding':{
##            'default': 3
##        },
##        'float':{
##            'default': True,
##            'always': True,
##            'func': None,
##            'projects':{}
##        },
##        'title': { # Use title string as part of name
##            'default': False,
##            'separator':'_', # ie q01_bunny_wake_up, q01_s01_establishing_shot
##            'projects':[ # projects that have this(optional)
##                'pombar',
##                'felleskjopet'
##            ]
##        }
##    },

    'Sequence':{
        'prefix':{
            'default': 'q',
            'type': {'commercial':'c'},
            'projects':{
                'kurt':'Q',
                'whatev':'Seq'
            }
        }
    },

    'Shot':{
        'seq':{ # prefix each shot with seq
            'default': True
        },
        'prefix':{
            'default': 's',
            #'type': {'commercial':'c'}, # project type specific overrides
            #'technique': {'2d_cel':'sh'}, # technique specific overrides
            'projecs':{
                'kurt':'C',
                'whatev':'Shot'
            }
        }
    }
}

def get(entity_type, what, projectname='', projecttype='', technique=''):
	return CONFIG[entity_type][what]['default']

sep = '_'

class ArgumentError(Exception):
	pass

class ResolveError(Exception):
	pass



#-------------------------------------------------------------------------------

def _is_seq_shot_name(entity_type, name):
	prefix = get(entity_type, 'prefix')
	return len(name) == 6 \
       and name[0]==prefix\
       and all([x.isdigit() for x in name[1:4]])\
       and name[4]=='.' \
       and name[5].isdigit()


##	return all([len(name) == 6,
##	            name[0]==prefix,
##	            all([x.isdigit() for x in name[1:4]]),
##	            name[4]=='.',
##	            name[5].isdigit()])

def is_seqname(name):
	return _is_seq_shot_name('Sequence', name)

assert is_seqname('q001.0')
assert not is_seqname('q001')
assert not is_seqname('seq_001')

def is_shot_shortname(name):
	# skilled programmers would have used regular expressions
	# i'm not skilled
	return _is_seq_shot_name('Shot', name)
assert is_shot_shortname('s001.0')
assert not is_shot_shortname('s001')
assert not is_shot_shortname('q001.0_s001.0')

def is_shotname(name):
	if '_' not in name or not len(name.partition('_')) == 3:
		return False
	splat = name.split('_')
	return is_seqname(splat[0]) and is_shot_shortname(splat[1])



def pad(num, errors='strict'):
	'''pad a seq or shot'''
	if isinstance(num, basestring):
		num = ''.join([x for x in num if x.isdigit() or x=='.'])
		if '.' in num:
			num = float(num)
		else:
			num = int(num)
	if isinstance(num, int): # 1 > 001.0
		numstring = '%03d.0' % num
	elif isinstance(num, float): # 1.5 > 001.5
		# This assumes that the float has only one decimal
		# Not totally sure if that always works, ho hum
		if num<10:
			numstring = '00%s' % num
		elif num<100:
			numstring = '0%s' % num
		else:
			numstring = '%s' % num

	else:
		raise ValueError(num)
	return numstring

def shotname(seq, shot):
	if isinstance(seq, (int, float)) and isinstance(shot, (int, float)):
		return 'q%s_s%s' % (pad(seq), pad(shot))
	elif isinstance(seq, (basestring)):
		if isinstance(shot, (int, float)):
			return '%s_s%s' % (seq, pad(shot))
		elif isinstance(shot, basestring):
			return '%s_%s' % (seq, shot)
	raise ArgumentError('Could not resolve seq/shot name')

##print shotname(1,1)
##print shotname(1,1.5)
##print shotname(1.5,1.5)
##print shotname('q001.0', 1.5)
##print shotname('q001.0', 's001.0')


#-------------------------------------------------------------------------------

def get_versionname_from_path(path):
	# only used by Version.get_name_from_path
	from qpath import Path
	path = Path(path)
	version_name = path.parent.name
	if '#' in path:
		imseq_name = path.name.str.split('.#')[0].split('#')[0]
	elif '%' in path:
		imseq_name = path.name.str.split('.%')[0].split('%')[0]
	else:
		imseq_name = path.name.splitnum()[0][:-1]

	if '_'+version_name in imseq_name:
		imseq_name = imseq_name.replace('_'+version_name,'')
	if '-'+version_name in imseq_name:
		imseq_name = imseq_name.replace('-'+version_name,'')


	return '%s-%s' % (imseq_name, version_name)

class JobName(unicode):
	'''Represents the name of a render manager job'''
	def __new__(cls, name):
		return unicode.__new__(cls, name)

	def get_rendertype(self):
		'''Needs user override'''
		from fnmatch import fnmatch
		if 'playblast (mov)' in self:
			if fnmatch(self, '*q*.*_s*.0*'):
				return 'playblast_shot_mov'
			else:
				return 'playblast_seq_mov'
		elif 'playblast' in self:
			return 'playblast'
		elif '(ass,' in self:
			return 'prerender'
		elif '(arnold,' in self:
			return 'render'
		elif '(nuke,' in self:
			return 'comp'


	def get_projectname(self):
		'''Needs user override'''
		project = ''
		if ':' in self:
			project = self.split(':')[0].strip()
			if project=='p2':
				project = 'pelle2'
		return project


	def get_shotname(self):
		'''Needs user override'''
		import qconfig.naming as naming#import Name
		splat = self.split(':')[1].strip()
		if naming.is_shotname(splat[:13]): # todo: resolve shotname from string
			return splat[:13]


	def get_versionname(self): # hack
		'''Needs user override'''
		import re
		name = self
		project = self.get_projectname()
		rendertype = self.get_rendertype()

		if 'blast' in self:
			return 'block'
		words = re.findall(r'\w+', name.replace('v',' v').replace('_',' '))
		for word in words:
			if word.startswith('v') and all([x.isdigit() for x in word[1:]]):
				return word
		# stupid pelle hack
		if '2012-' in name:
			return '2012' + name.split('2012')[1].split(' ')[0]

		return ''

if __name__=='__main__':
	n = Name('q054.0_s005.01')
	n.is_shot()
	1