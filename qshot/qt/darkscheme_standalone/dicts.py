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
import time


class BasicDict(object):
	"""A class that emulates most - but not all - of the functionality of a
	standard dict. Keys are sorted ("""
	__marker = object()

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

	def __len__(self):
		return len(self.keys())

	def keys(self):
		return sorted([x for x in self.__dict__.keys()])

	def values(self):
		return [self.__dict__[k] for k in self.keys()]

	def items(self):
		return [(k,self.__dict__[k]) for k in self.keys()]

	def clear(self):
		for key in self.keys():
			del self[key]

	def setdefault(self, key, default=None):
		if key in self:
			return self[key]
		self[key] = default
		return default

	def pop(self, key, default=__marker):
		if default is self.__marker:
			return self.__dict__.pop(key)
		return self.__dict__.pop(key, default)

	def get(self, key, default=__marker):
		try:
			return self[key]
		except KeyError:
			if default is not self.__marker:
				return default
		raise KeyError(key)

	def update(self, other):
		if isinstance(other, sdict):
			self.__dict__.update(data)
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
##	def has_key(self, key):
##		try:
##			value = self[key]
##		except KeyError:
##			return False
##		return True
##	def __contains__(self, key):
##		return self.has_key(key)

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

	def pop(self, key, *args):
		if len(args) > 1:
			raise TypeError, "pop expected at most 2 arguments, got "\
				  + repr(1 + len(args))
		try:
			value = self[key]
		except KeyError:
			if args:
				return args[0]
			raise
		del self[key]
		return value

	def popitem(self):
		try:
			k, v = self.iteritems().next()
		except StopIteration:
			raise KeyError, 'container is empty'
		del self[k]
		return (k, v)

	def update(self, other=None, **kwargs):
		# Make progressively weaker assumptions about "other"
		if other is None:
			pass
		elif hasattr(other, 'iteritems'):  # iteritems saves memory and lookups
			for k, v in other.iteritems():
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
				if isinstance(val, str):
					val = "'"+val+"'"
				if isinstance(val, unicode):
					val = unicode("u'%s'" % val)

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
		return self.__dict__.keys()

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
		print pformat(self.__dict__)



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
	__name__ = 'sdict'
	def __init__(self, *args, **kwargs):
		#self.__class__.__length__ = 0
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
		return '{'+','.join(uni(self.__dict__))+'}'

	#---------------------------------------------------------------------------


	def keys(self, lowercase=True):
		'''Returns case insensitive sorted list of keys.'''
		# TODO: Do we really want case insensitive by default?
		# cannot use sorted(x, key=str.lower] in case any keys are unicode, and vice versa
		keys = vars(self).keys()
		if lowercase:
			if all([isinstance(k, basestring) for k in keys]):
				keys_sorted = sorted([(k.lower(),k) for k in keys if k != '_keys'])
				if len(keys_sorted) == len(set(keys_sorted)):
					return [k[1] for k in keys_sorted]
		return keys


		return [k[1] for k in keys]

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