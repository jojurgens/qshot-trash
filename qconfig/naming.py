import os, sys
from qshot import Path

##NAMES = """[qvisten] kutoppen: cache q038.0_anim.ma
##solan3: denoise q018.0_s008.0b_anim1_t1_x3 (nuke, Unit) clip
##solan3: denoise q018.0_s008.0_anim1_t1_x3 (nuke, Unit) clip
##langemann_model_faceCam (qshot, martin)
##kutoppen q023.0_s032.0 - preview_test preview v001 [preview] (qshot, ola.haldor)
##kutoppen q055.0_s014.0 - main preview_still v001 [preview_still] (qshot, ola.haldor)
##q005.7_s050_anim_v003 (qshot, steven)
##amnesty_2018: q001.0_s003.0_amnesty_comp_v002_htd (nuke, henrik.dyrkorn)""".split('\n')
##
##import re
##
###REGEX1 = r'q\d{3}\.\d\_s\d{3,4}\.\d([a-z]{0,1}|[0-9]{0,1})$'
###REGEX2 = r'q\d{3}\.\d\_s\d{3,4}\.\d([a-z]{0,1})'
##REGEX1 = r'q\d{3}\.\d\_s\d{3}\.\d([a-z]|)'
##
##print re.search(REGEX1, 'kutoppen q023.0_s032.0 - preview_test')
###print re.match(REGEX2, 'kutoppen q023.0_s032.0 - preview_test')
##print
##
##for name in NAMES:
##	search = re.search(REGEX1, name)
##	if search:
##		print '%s - (%s)' % (search.group(), name)


# subfolders we may expect to find in an asset's folder
ASSET_SUBDIRS = ('assetdev', 'design', 'texture')


CONFIG = {
    'common':{
        'padding':{
            'default': 3
        },
        'float':{
            'default': True,
            'always': True,
            'func': None,
            'projects':{}
        },
        'title': { # Use title string as part of name
            'default': False,
            'separator':'_', # ie q01_bunny_wake_up, q01_s01_establishing_shot
            'projects':[ # projects that have this(optional)
                'pombar',
                'felleskjopet'
            ]
        }
    },

    'Sequence':{
        'prefix':{
            'default': 'q',
            'type': {'commercial':'c'},
            #'technique': {'2d_cel':'sq'},
            'projecs':{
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
            'type': {'commercial':'c'}, # project type specific overrides
            'technique': {'2d_cel':'sh'}, # technique specific overrides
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

class ResolvePathError(Exception):
	pass


#-------------------------------------------------------------------------------

##def _is_seq_shot_name(prefix, name):
##	import string
##	if len(name) == 6 \
##       and name[0]==prefix\
##       and all([x.isdigit() for x in name[1:4]])\
##       and name[4]=='.' \
##       and name[5].isdigit():
##		return True
##	elif len(name) == 7 \
##       and name[0]==prefix\
##       and all([x.isdigit() for x in name[1:4]])\
##       and name[4]=='.' \
##       and name[5].isdigit()\
##	   and name[6] in list(string.ascii_lowercase):
##		return True


def _is_seq_shot_name(prefix, name):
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
	prefix = get('Sequence', 'prefix')
	return _is_seq_shot_name(prefix, name)

def is_shot_shortname(name):
	# Good programmers would have used regular expressions.
	# I'm not a good programmer.
	prefix = get('Shot', 'prefix')
	return _is_seq_shot_name(prefix, name)

def _is_shotname_old(name):
	# todo: fail if name contains MORE than shotname?
	if '_' not in name or not len(name.partition('_')) == 3:
		return False
	splat = name.split('_')
	return is_seqname(splat[0]) and is_shot_shortname(splat[1])

if __name__=='__main__':
	assert _is_shotname_old('q001.0_s001.0')
	assert _is_shotname_old('q001.0_s001.0_')
	assert _is_shotname_old('q001.0_s001.0_ssdsdsd')
	assert _is_shotname_old('q001.0_s001.0-') is False


REGEX_SHOTNAME = r'^q\d{3}\.\d\_s\d{3,4}\.\d\w{0,1}$'

def is_shotname(name):
	if len(name.split('_')) != 2:
		return False
	import re
	return re.match(REGEX_SHOTNAME, name) is not None


##REGEX_SHOTNAME = r'^q\d{3}\.\d\_s\d{3,4}\.\d\w{0,1}$'
##import re
##re.match(REGEX_SHOTNAME, 'q001.0_s001.0')
##re.match(REGEX_SHOTNAME, 'q001.0_s001.0-') # None
##re.match(REGEX_SHOTNAME, 'q001.0_s001.0_') # Shou
##re.match(REGEX_SHOTNAME, 'q001.0_s001.0a')
##re.match(REGEX_SHOTNAME, 'q001.0_s001.0abcdefg')

if __name__=='__main__':
	assert is_shotname('q001.0_s001.0')
	assert not is_shotname('q001.0_s001.0_')
	assert not is_shotname('q001.0_s001.0-')
	assert     is_shotname('q001.0_s001.0a')
	assert not is_shotname('q001.0_s001.a')
	assert not is_shotname('q001.0_s001.0ab')
	assert     is_shotname('q001.0_s0001.0a')
	assert not is_shotname('q0001.0_s0001.0a')
	assert     is_shotname('q001.0_s0001.0')
	assert not is_shotname('q01.0_s001.0')
	assert not is_shotname('q001_s001.0')

	import re
	assert re.match(REGEX_SHOTNAME, 'q001.0_s001.0-') is None
	assert re.match(REGEX_SHOTNAME, 'q001.0_s001.0?') is None
	assert re.match(REGEX_SHOTNAME, 'q001.0_s001.0_') is not None


def pad(num, errors='strict'):
	'''Pad a sequence or shot number.'''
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

#-------------------------------------------------------------------------------

# NOT TESTED!
def get_versionname_from_path(path):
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


def get_assetname(pth):
	#raise Exception('obsolete')
	name = ''
	pth = str(pth)
	if any([x in pth.lower() for x in ASSET_SUBDIRS]):
		# Every Qvisten asset folder has a subfolder named assetdev, and most
		# have subfolders named tecture and design.
		# Their parent should be the main asset folder, which has the same name
		# as the asset
		subdir = [x for x in ASSET_SUBDIRS if x in pth.lower()][0]

		name = pth.replace('\\','/').lower().split('/'+subdir)[0]
		name = os.path.basename(pth[0:len(name)])
	else:
		# Path doesnt contain one of the standard folders, so try to search on disk.
		# Walk up until we hit the main asset folder (the one containing any of
		# the standard folders)
		if not os.path.exists(pth):
			# Cannot guess asset when folder doesn't even exist
			return ''
		folder = os.path.isdir(pth) and pth or os.path.dirname(pth)
		for i in range(10):
			child_folders = [f.lower() for f in os.listdir(folder)]
			standard_dirs = [x for x in ASSET_SUBDIRS if x in child_folders]
			if standard_dirs:
				return get_assetname(folder + '/' + standard_dirs[0])

			if os.path.dirname(folder) == folder:
				# reached top of path, abort
				break

			# chop off last dir in folder path, so that next iteration uses parent
			folder = os.path.dirname(folder)

	if name=='Bitten':
		name = 'bitten' # temp hack - todo: list of overrides
	return name



def _seqshot_num(what, name, always_float):
	if 'qshot.sql.model.Shot' in str(type(name)):
		name = name.code
	elif isinstance(name, dict):
		name = name.get('code', name.get('name'))
	import re
	num = re.findall("\d+.\d+", name)
	if not num:
		num = re.findall("\d+", name)
	if what == 'Sequence':
		num = float(num[0])
	else:
		num = float(num[-1])
	if not always_float and int(num) == num:
		return int(num)
	return	num

##def seqnum(name, always_float=False):
##	"""Returns a sequence name as int or float. This assumes a more or less sensible
##	naming convention, such as... ::
##
##	  >>> seqnum('q002.0_s001.0')
##	  1
##	  >>> seqnum('q001.0_s001.1')
##	  1.1
##	  >>> seqnum('shot12')
##	  12
##	  >>> seqnum('s011_test')
##	  11
##	"""
##	return _seqshot_num('Sequence', name, always_float)
##
##seqnum('08_a-team_001')

def shotnum(name, always_float=False):
	"""Returns a shot name as int or float. This assumes a more or less sensible
	naming convention, such as... ::

	  >>> shotnum('q002.0_s001.0')
	  1
	  >>> shotnum('q002.0_s001.5')
	  1.5
	  >>> shotnum('shot12')
	  12
	  >>> shotnum('s011_test')
	  11
	  >>> shotnum('08_a-team_001') # big buck bunny
	  1
	  >>> shotnum('09_tree_trunk_011') # big buck bunny
	  11
	"""
	return _seqshot_num('Shot', name, always_float)

assert shotnum('q001_s001.0') == 1
assert shotnum('q001_s001.1') == 1.1
assert shotnum('s011_test2') == 11
assert shotnum('08_a-team_001')
assert shotnum('09_tree_trunk_011')

def shotnum_groups(shotnames, range_str=True):
	""" ::

	   >>> shotnum_groups(['q001_s001', 'q001_s004', 'q001_s005', 'q001_s006',
	   ...                 'q002_s001', 'q002_s002'])
	   {'q002': '1-2', 'q001': '1, 4-6'}
	"""
	seq_shots = {}
	for q, s in [s.split('_') for s in shotnames]:
		seq_shots.setdefault(q, [])
		seq_shots[q].append(shotnum(s))

	if range_str:
		import qshot.lib.helpers as h
		for q,s in seq_shots.items():
			seq_shots[q] = h.range_str(s)

	return seq_shots



if __name__=='__main__':
	n = Name('q054.0_s005.01')
	n.is_shot()
	1