#!/usr/bin/python
# -*- coding: utf-8-*-

'''
Custom dict class where everything is always returned alphabetized case insensitively by key.

This is about three times slower than calling standard dicts, so avoid for
*really* intensive stuff. When creating 100 000 instances, we get the following results:

* ``sdict()``    :  0.687 seconds
* ``UserDict()``:  1.235 seconds
* ``dict()``    :  0.187 seconds
* ``{}``        :  0.172 seconds


A few different ways of creating a ``sdict``: ::

  >>> sdict(b=1, c=2, a=3)
  {'a': 3, 'c': 2, 'b': 1}

  >>> sdict({'b': 3, 'c': 2, 'a': 1})
  {'a': 3, 'c': 1, 'b': 2}

  sdict(b=1, **{'c': 2, 'a': 3})

The usual dict methods all return dict content alphabetized by key: ::

  >>> dct = sdict(b=1, c=2, a=3)

  >>> dct.values()
  [3, 1, 2]
  >>> dct.items()
  [('a', 3), ('b', 1), ('c', 2)]
  >>> dct.keys()
  ['a', 'b', 'c']

``iteritems``, ``iterkeys``, ``itervalues``, etc all yield values ordered alphabetically by key: ::

  >>> for k, v in dct.iteritems():
  ...    print k, v
  ...
  a 3
  b 1
  c 2
'''
# TODO: `sorted` will fail if mixing string and numbers in Python 3
from __future__ import print_function
from qshot.qsix import basestring, unicode, long

import sys, time
import qshot
from qshot.qsix import map2
from qshot.qsix import range2
import six
_MARKER = object()

class BasicDict(object):
	"""A class that emulates most - but not all - of the functionality of a
	standard dict. Keys are sorted ("""
	# Only used by api.CachedEntity - get rid of this

	def __init__(self, *args, **kwargs):
		if args and not kwargs:
			self.__dict__.update(args[0])
		else:
			self.__dict__.update(kwargs)

	def __repr__(self):
		return repr(self.__dict__)

	def _repr_object(self):
		return

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def __delitem__(self, key):
		del self.__dict__[key]

	def __contains__(self, key):
		return key in self.__dict__

	def __nonzero__(self):
		return len(self.__dict__) > 0

	# len, keys, values, items may need fixing in Py3
	def __len__(self):
		return len(self.keys())


	def keys(self):
		return sorted([x for x in self.__dict__.keys()])
	#def viewkeys(self):
	#	return sorted([x for x in self.__dict__.keys()])

	def values(self):
		return [self.__dict__[k] for k in self.keys()]
	#def viewvalues(self):
	#	return [self.__dict__[k] for k in self.keys()]

	def items(self):
		return [(k, self.__dict__[k]) for k in self.keys()]
	#def viewitems(self):
	#	return [(k, self.__dict__[k]) for k in self.keys()]


	def clear(self):
		for key in self.keys():
			del self[key]

	def setdefault(self, key, default=None):
		if key in self:
			return self[key]
		self[key] = default
		return default

	def pop(self, key, default=_MARKER):
		if default is _MARKER:
			return self.__dict__.pop(key)
		return self.__dict__.pop(key, default)

	def get(self, key, default=_MARKER):
		try:
			return self[key]
		except KeyError:
			if default is not _MARKER:
				return default
		raise KeyError(key)

	def update(self, other):
		if isinstance(other, sdict):
			self.__dict__.update(other)
		elif isinstance(other, sdict):
			data = other.__dict__.copy()
			del(data['_keys'])
			self.__dict__.update(data)
		elif hasattr(other, '__dict__'):
			self.__dict__.update(other.__dict__)
		elif isinstance(other, dict):
			self.__dict__.update(other)
		else:
			raise TypeError(str(type(other)))

##	def __cmp__(self, other):
##		if other is None:
##			return 1
##		if isinstance(other, DictMixin):
##			other = dict(other.iteritems())
##		return cmp(dict(self.iteritems()), other)


class DictMixin_python_orig(object):
	# Mixin defining all dictionary methods for classes that already have
	# a minimum dictionary interface including getitem, setitem, delitem,
	# and keys. Without knowledge of the subclass constructor, the mixin
	# does not define __init__() or copy().  In addition to the four base
	# methods, progressively more efficiency comes with defining
	# __contains__(), __iter__(), and iteritems().

	# second level definitions support higher levels
	def __iter__(self):
		for k in self.keys():
			yield k


	# third level takes advantage of second level definitions
	def iteritems(self):
		for k in self:
			yield (k, self[k])

	def iterkeys(self):
		return self.__iter__()

	# fourth level uses definitions from lower levels
	def itervalues(self):
		for _, v in self.iteritems():
			yield v

	def values(self):
		return [v for _, v in self.iteritems()]

	def items(self):
		return list(self.iteritems())

	def clear(self):
		for key in self.keys():
			del self[key]

	def setdefault(self, key, default=None):
		try:
			return self[key]
		except KeyError:
			self[key] = default
		return default

	def pop(self, key, default=_MARKER):
		if default is _MARKER:
			return self.__dict__.pop(key)
		return self.__dict__.pop(key, default)

	def popitem(self): # huh?
		"""Destructively iterate over a dictionary, as often
		used in set algorithms. If the dictionary is empty, calling popitem()
		raises a KeyError."""
		try:
			k, v = six.iteritems(self)
		except StopIteration:
			raise KeyError('container is empty')
		del self[k]
		return (k, v)

	def update(self, other=None, **kwargs):
		# Make progressively weaker assumptions about "other"
		if other is None:
			pass
		elif hasattr(other, 'iteritems'):  # iteritems saves memory and lookups
			for k, v in six.iteritems(other):
				self[k] = v
		elif hasattr(other, 'keys'):
			for k in other.keys():
				self[k] = other[k]
		else:
			for k, v in other:
				self[k] = v
		if kwargs:
			self.update(kwargs)

##	def get(self, key, default=None):
##		try:
##			return self[key]
##		except KeyError:
##			return default

	def __repr__(self):
		return repr(dict(self.iteritems()))

# The whole default UserDict.DictMixin class is quite old fashinoed and does
# a lot of stuff in very un-pythonic ways. This method in particular is
# ridiculously slow:
##	def __cmp__(self, other):
##		if other is None:
##			return 1
##		if isinstance(other, DictMixin):
##			other = dict(other.iteritems())
##		return cmp(dict(self.iteritems()), other)

	def __len__(self):
		return len(self.keys())


class DictMixin(DictMixin_python_orig):
	_marker = object

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def __delitem__(self, key):
		del self.__dict__[key]

	def __contains__(self, key):
		return key in self.__dict__

	def __nonzero__(self): #???
		if len(self.keys()):
			return True
		return False

	def __deepcopy__(self, memo):
		from copy import deepcopy
		return self.__class__(deepcopy(self.__dict__))

	def __getstate__(self):
		return self.__dict__

	def __setstate__(self, memo):
		self.__dict__.update(memo)

	def __repr__(self):
		# Ugly old hack to print unicode correctly
		def uni(item):
			for key in self.keys():
				val = item[key]
				if sys.version_info[0] == 2:
					if isinstance(val, str):
						val = "'%s'" % val
					if isinstance(val, unicode):
						val = unicode("u'%s'" % val)
				else:
					if isinstance(val, str):
						val = "'%s'" % val

				yield '"%s": %s' % (key, val)

		#return lambda d,j='=',s='; ': s.join([j.join((str(k),str(v))) for k,v in self.iteritems()])
		#if any([isinstance(v, unicode) for v in self.values()]):
		#	return u'{'+u','.join(uni(self.__dict__))+u'}'
		#else:
		return '{'+','.join(uni(self.__dict__))+'}'

	def _repr_object(self, html=False):
		text = '&lt;%s at %s&gt;' if html else "<%s at %s>"
		return text % (self.__class__.__name__,
		                      hex(id(self)).upper().replace('X', 'x'))



	def __cmp__(self, other): # UserDict.DictMixin very slow
		##		if isinstance(other, dict):
		##			return cmp(self.__dict__, other) # what?
		##		elif isinstance(other, self.__class__):
		##			return cmp(self.__dict__, other.__dict__)
		##		else:
		return cmp(self.__dict__, other)

	def keys(self):
		return [k for k in self.__dict__]

	def copy(self):
		return self.__class__(**self.__dict__.copy())

	def deepcopy(self):
		'''Performs a deep copy of current ``sdict`` object.'''
		from copy import deepcopy
		return deepcopy(self)

	def get(self, key, default = _marker):
		if default != self._marker:
			return self.__dict__.get(key, default)
		return self.__dict__.get(key)

	def pprint(self):
		from pprint import pformat
		print(pformat(self.__dict__))



class sdict(DictMixin):
	'''Custom dict class where everything is always returned alphabetized by key.'''
	"""
	>>> e = sdict(a=1,b=2,c={'a':1,'f':2})
	>>> uu = sdict(e)
	>>> uu
	{'a': 1, 'c': {'a': 1, 'f': 2}, 'b': 2}
	>>> uu.c['a'] = 666
	>>> a
	Traceback (most recent call last):
	  File "<string>", line 1, in <fragment>
	NameError: name 'a' is not defined
	>>> e
	{'a': 1, 'c': {'a': 666, 'f': 2}, 'b': 2}
	>>> pung = {'a': 1, 'c': {'a': 1, 'f': 2}, 'b': 2}
	>>> pang = pung['c'['a']
	...
	>>> pang = pung['c']['a']
	>>> pang
	1
	>>> pang = pung['c']
	>>> pang['a']
	1
	>>> pang['a']=33212
	>>> pung
	{'a': 1, 'c': {'a': 33212, 'f': 2}, 'b': 2}
	"""
	# TODO:
	# bunch of bugs when acting on self.__dict__, because of _keys entry

	def __init__(self, *args, **kwargs):
		#self.__class__.__length__ = 0
		# TODO: Do we allow sdict to have int/long as keys. Fails when we try to do lowercase sorting
		if len(args)==1:
			if isinstance(args[0], self.__class__):
				self.__dict__ = args[0].__dict__.copy()
			elif isinstance(args[0], dict):
				self.__dict__ = args[0].copy()
			elif isinstance(args[0], list) and all([len(x)==2 for x in args[0]]):
				self.__dict__ = dict([x for x in args[0]])
		elif args:
			self.__dict__ = args[0]
		else:
			self.__dict__ = kwargs


	def __getattr__(self, key):
		if key in self.__dict__:
			return self.__dict__[key]
		elif isinstance(key, basestring) and key.lower() in self.__dict__: # lowercase key
			return self.__dict__[key.lower()+key[1:]]
		elif key[0].lower()+key[1:] in self.__dict__: #lowerCase key (first character)
			return self.__dict__[key[0].lower()+key[1:]]
		elif key[0].upper()+key[1:] in self.__dict__: #UpperCase key (first character)
			return self.__dict__[key[0].upper()+key[1:]]
		#if hasattr(self.__class__, "__missing__"):
		#	return self.__class__.__missing__(self, key)

		if key=='__objclass__':
			# pydoc won't work without this
			return self.__class__

		raise AttributeError(key)

	def __deepcopy__(self, memo):
		from copy import deepcopy
		new = self.__class__()
		for k, v in self.items():
			new[deepcopy(k)] = deepcopy(v)
		return new

	def __getstate__(self):
		return self.__dict__

	def __setstate__(self, memo):
		self.__dict__.update(memo)

	def __len__(self):
		return len(self.__dict__)

	def __repr__(self):
		'''Ugly old hack to print unicode correctly'''

		def uni(item):
			for key in self.keys():
				val = item[key]
				if isinstance(val, str):
					val = "'"+val+"'"
				if isinstance(val, unicode):
					val = unicode("u'%s'" % val)

				yield '"%s": %s' % (key, val)

		#return lambda d,j='=',s='; ': s.join([j.join((str(k),str(v))) for k,v in self.iteritems()])
		#if any([isinstance(v, unicode) for v in self.values()]):
		#	return u'{'+u','.join(uni(self.__dict__))+u'}'
		#else:
		address = hex(id(self)).upper().replace('X', 'x')
		try:
			return '<%s  %s at %s>' % (self.__class__.__name__, str(self.__dict__), address)
		except:
			try:
				return '<%s  {%s} at %s>' % (self.__class__.__name__,
				                        ', '.join(uni(self.__dict__)), address)
			except:
				return '<%s at %s>' % (self.__class__.__name__, address)


	#---------------------------------------------------------------------------


	def keys(self, lowercase=True):
		'''Returns case insensitive sorted list of keys.'''
		# TODO: Do we really want case insensitive by default?
		keys = sorted(self.__dict__.keys())

		if lowercase and not all([isinstance(k, (int, long, float))
								  for k in self.__dict__.keys()]):
			# Hmmm... I think class is supposed to fail if all the keys are int or long,
			# but we do get dicts where t
			value_list = [(k.lower(),k) for k in sorted(self.__dict__.keys())]
			return [k[1] for k in sorted(value_list)]
		return sorted(self.__dict__.keys())

	def values(self):
		return [self.__dict__[k] for k in self.keys()]

	def items(self):
		return [(k, self.__dict__[k]) for k in self.keys()]

	def update(self, dct=None, **kwargs):
		if dct is None:
			pass
		elif isinstance(dct, sdict):
			self.__dict__.update(dct.__dict__)
		elif isinstance(dct, type({})) or not hasattr(dict, 'items'):
			self.__dict__.update(dct)
		else:
			for k, v in dct.items():
				self[k] = v
		if len(kwargs):
			self.__dict__.update(kwargs)




#### {{{ http://code.activestate.com/recipes/107747/ (r3)
class odict(sdict):
	"""
	Dict-like class that records the order in which items are added. Calling
	keys(), values(), items(), etc. will return results in this order.

	Based on http://code.activestate.com/recipes/107747/
	"""
	# Should perhaps replace this with collections.OrderedDict, but that is case
	# insensitive, which probably doesnt mater, but... This class isnt much used
	# in any case
	_MARKER = object()

	def __init__(self, *args, **kwargs):
		self._keys = []
		if args or len(kwargs)>1:
			raise ValueError("odict can't be initialized with more than one dict value")
		if kwargs:
			self.__setattr__(*list(kwargs.items())[0])

	def __delitem__(self, key):
		#sdict.__delitem__(self, key)
		self._keys.remove(key)

	def __setattr__(self, key, item):
		#sdict.__setitem__(self, key, item)
		self.__dict__[key] = item
		if key not in self._keys and key != '_keys':
			self._keys.append(key)
	__setitem__ = __setattr__

	def __len__(self):
		# Return one less
		return len(self.__dict__) - 1

	def __iter__(self):
		for k in self._keys:
			yield k

	def iterkeys(self):
		'''An iterator over sorted keys.'''
		return iter(self._keys)

	def clear(self):
		sdict.clear(self)
		self._keys = []

	def copy(self):
		new_dict = self.__class__()
		for k in self._keys:
			new_dict[k] = self.__dict__[k]
		return new_dict

	def items(self):
		return zip(self._keys, self.values())

	def keys(self):
		return self._keys
	def viewkeys(self):
		return self._keys

	def pop(self, key, default=_MARKER):
		if default is _MARKER:
			value = self.__dict__.pop(key)
		else:
			value = self.__dict__.pop(key, default)

		if key in self._keys:
			self._keys.pop(self._keys.index(key))

	def popitem(self):
		try:
			key = self._keys[-1]
		except IndexError:
			raise KeyError('dictionary is empty')

		val = self[key]
		del self[key]

		return (key, val)

	def setdefault(self, key, failobj = None):
		sdict.setdefault(self, key, failobj)
		if key not in self._keys:
			self._keys.append(key)

	def update(self, dict):
		sdict.update(self, dict)
		for key in dict.keys():
			if key not in self._keys:
				self._keys.append(key)

	def values(self):
		return list(map2(self.get, self._keys)) # py2 style

	def pprint(self):
		from pprint import pformat
		d = self.__dict__.copy()
		d.pop('_keys')
		print(pformat(d))



##def rekey(key,data):
##	'''Returns new dict keyed by value of given key in each item.'''
##	returnData={}
##	for d in data:
##		if key in data[d]:
##			returnData[data[d][key]]=data[d]
##	return returnData
##
##def fromlist(key, data):
##	'''Given a list or tuple of dicts, returns dict with items keyed by given key.
##
##	DEPRECATEd; ``group_by`` does the same thing with more bells and whistles.'''
##	if isinstance(data, str) and (isinstance(key, list) or isinstance(key, tuple)):
##		print 'Key first, then the list, mkay?'
##		k = data
##		data = key
##		key = k
##
##	returnData = {}
##	for d in data:
##		returnData[d[key]] = d
##	return returnData
##listToDict = fromlist

def dict2sdict(dct):
	'''Recursively convert a standard dict to sorted dict'''
	for k, v in dct.items():
		if isinstance(v, dict):
			dct[k] = dict2sdict(dct[k])
	return sdict(dct)

def group_by(data, key, include_orphans=False):
	"""
	Given a dict or list of dicts, returns a new dict where items are keyed
	by given key's value in each sub dict. ::
	"""
	# Deprecate? I don't think this has ever been used
	if isinstance(data, dict):
		data = data.items()
##   Doesnt work - http://stackoverflow.com/questions/1241029/how-to-filter-a-dictionary-by-value
##   data = sorted(data, key=lambda x: x[key])
##   groups = itertools.groupby(data, key=lambda x: x[key])
	sorted_dict = {}
	orphans = []
	for item in data:
		if key in item:
			new_key = item[key]
			sorted_dict.setdefault(new_key, [])
			sorted_dict[new_key].append(item)
		elif include_orphans:
			sorted_dict.setdefault('_orphans', [])
			sorted_dict['_orphans'].append(item)
	return sorted_dict

def dict_update(orig, new):
	"""Add data to dict, exluding keys that already exist"""
	for k, v in new.items():
		if k not in orig:
			orig[k] = v
	return orig

def dict_remove(dct, *keys):
	"""Remove given keys from dict"""
	for k in keys:
		if k in dct:
			dct.pop(k)
	return dct

if __name__=='__main__':
	x = sdict(**{'a':1, '2':2, 'B':3})
	#assert len(x) == 3
	sorted(['b',2,'A'])
	assert x.keys() == ['2', 'a', 'B']
	assert x.values() == [2, 1, 3]
	assert [(k,v) for (k,v) in x.items()] == [('2', 2), ('a', 1), ('B', 3)]
	x.pop('x',123)

	od = odict(a=1)
	od['b'] = 2
	od.A = 3
	od.pop('a')
	assert od.keys() == ['b', 'A']


"""
# SortedDict looks good, but is 10 times slower than sdict
# has better Py3 compatibility though
from sortedcontainers import SortedDict
from collections import OrderedDict

if __name__=='__main__':
	dct = dict((x,x) for x in list('abcdefghijklmnopqrstuvwxyz'))
	tm = time.time()
	for i in range(10000):
		x = sdict(**dct)
	print 'sdict     ', round(time.time()-tm, 3)


	tm = time.time()
	for i in range(10000):
		x = SortedDict(**dct)
	print 'SortedDict',round(time.time()-tm, 3)

	tm = time.time()
	for i in range(10000):
		x = odict(a=1)
		x.b = 2
		x.c = 3
	print 'odict     ', round(time.time()-tm, 3)


	tm = time.time()
	for i in range(10000):
		x = OrderedDict(a=1)
		x.b = 2
		x.c = 3
	print 'OrdererDict', round(time.time()-tm, 3)
"""


if __name__=='__main__':
	import time
	dd = {'ae': 'æ',
		  'oe': 'ø',
		  'aa': 'å',
		  'æ': 'ae',
		  'ø': 'oe',
		  'å': 'aa'}
	DD = sdict(dd)

	print(('unicode', str(dd))) # doesnt work
	print(('__repr__', DD.__repr__())) # works
	try:
		print(DD) # nah
	except UnicodeEncodeError:
		pass

	import doctest
	doctest.testmod(verbose=True)
	print('tests passed)')


	for k in dd:
		print(k)
	print()
	for k in DD:
		print(k)

	import time
	tm = time.time()
	for i in range2(0,1000000):
		e = sdict(a=1,b=2,c=3, d="a", e='ø')
	print('* ``sdict()``    : %s seconds' % round(time.time()-tm, 5))
	tm = time.time()

	from UserDict import UserDict
	for i in range2(0,1000000):
		e = UserDict(a=1,b=2,c=3, d="a", e='ø')
	#print '* ``UserDict()``: ', round(time.time()-tm, 5), 'seconds'
	tm = time.time()

	for i in range2(0,1000000):
		e = dict(a=1,b=2,c=3, d="a", e='ø')
	#print '* ``dict()``    : ', round(time.time()-tm, 5), 'seconds'
	tm = time.time()

	for i in range2(0,1000000):
		e = {'a': 1,'b':2,'c':3, 'd':"a", 'e':'ø'}
	#print '* ``{}``        : ', round(time.time()-tm, 5), 'seconds'

	# result:
	# sdict()   :  1.013 seconds
	# UserDict():  2.916 seconds
	# dict()    :  0.506 seconds
	# {}        :  0.277 seconds