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
'''
	def __init__(self, *args, **kwargs):
		#self.__class__.__length__ = 0
		case_error = (" - sdict is case insensitive, so can't have keys "+\
		              "with identical characters and different case")
		if args:
			for k, v in args.keys():
				if isinstance(k, basestring) and k!=k.lower() and k.lower() in args:
					raise KeyError(key + case_error)
			self.__dict__ = args[0]
		else:
			for k in kwargs.keys():
				if isinstance(k, basestring) and k!=k.lower() and k.lower() in args:
					raise KeyError(key + case_error)
			self.__dict__ = kwargs
'''


##class InsensitiveDict(sdict):
##	def __getattr__(self, key):
##		for k, v in self.iteritems():
##			if k.lower() == key:
##				return self.__dict__[k]
##		raise KeyError(key)

##	def get(self, key, failobj=None):
##		if key in self.__dict__.keys()
##		value = self.__dict__.get(key, failobj)
##		if not value and isinstance(key, basestring):
##			value = self.__dict__.get(key, failobj)
##			for k, v in self.iteritems():
##				if k.lower() == key:
##					value = self.__dict__[k]
##					break
##		return value

class sdict(object):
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
	__getitem__ = __getattr__


	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def __delitem__(self, key):
		del self.__dict__[key]
		#self.__class__.__length__ -= 1

	def __len__(self):
		return len(self.__dict__)

	def __deepcopy__(self, memo):
		from copy import deepcopy
		return self.__class__(deepcopy(self.__dict__))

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


	def keys(self):
		'''Returns case insensitive sorted list of keys.'''
		# todo: no case sensitivity
		# cannot use sorted(x, key=str.lower] in case any keys are unicode, and vice versa
		keys = sorted([(k.lower(), k) for k in vars(self).keys()])
		return [k[1] for k in keys]

	def __iter__(self):
		for k in self.keys():
			yield k

	def iterkeys(self):
		'''An iterator over sorted keys.'''
		return iter(self.keys()) # not really itering; everything has to be unpacked for sorting

	def iteritems(self, key=None):
		'''An iterator over (key, value) pairs sorted by keys.'''
		if key:
			rekeyed = self.rekey(key)
			return ((k, rekeyed.__dict__[k]) for k in rekeyed.iterkeys())
		return ((k, self.__dict__[k]) for k in self.keys())

	def itervalues(self):
		'''An iterator over values sorted by keys.'''
		return (vars(self)[key] for key in self.keys())

	def values(self):
		'''Returns list of values sorted by keys.'''
		return list(self.itervalues())

	def items(self):
		'''Returns list of (key, value) pairs sorted by keys.'''
		return list(self.iteritems())

	#---------------------------------------------------------------------------

	# the remainder is copied from sdict:

	#def __repr__(self):
	#	return repr(self.__dict__)

	def __cmp__(self, dct):
		if isinstance(dct, sdict):
			return cmp(self.__dict__, dct.__dict__) # what?
		else:
			return cmp(self.__dict__, dct)

	def __nonzero__(self): #???
		if len(self.__dict__):
			return True
		return False

	def __len__(self):
		return len(self.__dict__)

	#def __eq__(self, obj):
	#	# Make isinstamnce return True on dict. Stoopid
	#	type(obj) is dict or type(obj) is self.__class__

	#def __setitem__(self, key, item):
	#	self.__dict__[key] = item

	#def __delitem__(self, key):
	#	del self.__dict__[key]

	def clear(self):
		self.__dict__.clear()

	def copy(self):
		'''Performs a shallow copy of current ``sdict`` object.

		This returns a new ``sdict`` object. To copy to a standard dict, use
		``sdict.__dict__.copy()`` or sdict.copy().__dict__``.
		'''
##		# Note: If you try to copy a subclass of sdict and get errors caused by too
##		# much magic going on in the __getattr__ method, wrap the magic stuff in
##		# if not '__copying__' in self.__dict__. The copy function pounds __getattr__ like
##		# crazy, so this stops whatever you're doing rom happening during the copy operation.
##		self.__copying__ = True

		#if self.__class__ is sdict:
		return sdict(self.__dict__.copy())
##		import copy
##		data = self.__dict__
##		try:
##			self.__dict__ = {}
##			c = copy.copy(self)
##		finally:
##			self.__dict__ = data
##		c.update(self)
####		del(self.__copying__)
##		return c

	def deepcopy(self):
		'''Performs a deep copy of current ``sdict`` object.'''
		from copy import deepcopy
		return deepcopy(self)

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

	def get(self, key, failobj=None):
		if not key in self.__dict__:
			return failobj
		return self.__dict__[key]

	def setdefault(self, key, failobj=None):
		if key not in self.__dict__:
			self.__dict__[key] = failobj
		return self.__dict__[key]

	def pop(self, key, *args):
		try:
			self._keys.remove(key) # goddamnit
		except:
			pass
		return self.__dict__.pop(key, *args)

	def popitem(self):
		return self.__dict__.popitem()

	def __contains__(self, key):
		return key in self.__dict__

sdict = sdict # backwards compatibility


## {{{ http://code.activestate.com/recipes/107747/ (r3)
class odict(sdict):
	'''This dictionary class extends ``sdict`` to record the order in which items
	are added. Calling keys(), values(), items(), etc. will return results in
	this order. This works similarly to the array type in PHP.'''
	def __init__(self, *args, **kwargs):
		#sdict.__init__(self, *args, **kwargs)
		self._keys = []
		if args or len(kwargs)>1:
			raise ValueError, "odict can't be initialized with more than one dict value"

	def __delitem__(self, key):
		#sdict.__delitem__(self, key)
		self._keys.remove(key)

	def __setattr__(self, key, item):
		#sdict.__setitem__(self, key, item)
		self.__dict__[key] = item
		if key not in self._keys and key != '_keys':
			self._keys.append(key)
	__setitem__ = __setattr__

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
		return map(self.get, self._keys)



def rekey(key,data):
	'''Returns new dict keyed by value of given key in each item.'''
	returnData={}
	for d in data:
		if key in data[d]:
			returnData[data[d][key]]=data[d]
	return returnData

def fromlist(key, data):
	'''Given a list or tuple of dicts, returns dict with items keyed by given key.

	Decrepated; ``group_by`` does the same thing with more bells and whistles.'''
	if isinstance(data, str) and (isinstance(key, list) or isinstance(key, tuple)):
		print 'Key first, then the list, mkay?'
		k = data
		data = key
		key = k

	returnData = {}
	for d in data:
		returnData[d[key]] = d
	return returnData
listToDict = fromlist

def dict2sdict(dct):
	'''Recursively convert a standard dict to sorted dict'''
	for k, v in dct.items():
		if isinstance(v, dict):
			dct[k] = dict2sdict(dct[k])
	return sdict(dct)

def group_by(data, key, include_orphans=False):
	'''Given a dict or list of dicts, returns a new dict where items are keyed
	by given key's value in each sub dict. ::
	'''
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


##shots = [
##    {'seq': 'q001', 'code': 'q001_s001', 'status': 'ip'},
##    {'seq': 'q002', 'code': 'q002_s001', 'status': 'ip'},
##    {'seq': 'q003', 'code': 'q003_s001', 'status': 'fin'},
##    {'seq': 'q004', 'code': 'q001_s004', 'status': 'wtg'},
##    {'seq': 'q001', 'code': 'q001_s002', 'status': 'fin'},
##    {'seq': 'q002', 'code': 'q002_s002', 'status': 'ip'},
##    {'seq': 'q003', 'code': 'q003_s002', 'status': 'wtg'},
##    {'seq': 'q001', 'code': 'q001_s003', 'status': 'fin'},
##    {'seq': 'q001', 'code': 'q001_s004', 'status': 'ip'},
##    {'seq': 'q002', 'code': 'q002_s003', 'status': 'ip'},
##    {'code': 'q001_s004'}]

##assert sorted(group_by(shots, 'seq').keys()) == ['q001', 'q002', 'q003', 'q004']
##assert sorted(group_by(shots, 'status').keys()) == ['fin', 'ip', 'wtg']
##assert sorted(group_by(shots, 'seq', include_orphans=True).keys()) == ['_orphans', 'q001', 'q002', 'q003', 'q004']
# FAIL
##assert [len(d) for d in sorted(group_by(shots, 'status').values(), key=lambda x: x['status'])] == ['fin', 'ip', 'wtg']
##ping = group_by(shots, 'status')
##assert [(k, len(ping[k])) for k in sorted(ping.keys())] == [('fin', 3), ('ip', 5), ('wtg', 2)]



if __name__=='__main__':
	import time
	dd = {'ae': u'æ',
	      'oe': u'ø',
	      'aa': u'å',
	      u'æ': 'ae',
	      u'ø': 'oe',
	      u'å': 'aa'}
	DD = sdict(dd)

	print 'unicode', unicode(dd) # doesnt work
	print '__repr__', DD.__repr__() # works
	try:
		print DD # nah
	except UnicodeEncodeError:
		pass

	try:
		repr(DD) # nah
	except UnicodeEncodeError:
		pass


	from qshot.lib.qpath import Path
	this = Path(__file__)
	here = this.parent
	for dir in (
	    r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\qlib',
	    r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\qshot\qshot_1_5\qshot\_dependencies',
	    r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\qshot\qshot_1_5\qshot\qgrid\_dependencies',
	    #r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\qrender\qrender_2_1\qrender\_dependencies',
	    r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\qbrain\qbrain2\_dependencies'):
		if here==dir:
			continue
		this.copy(dir + '/dicts.py', overwrite=True)





##	for k in dd:
##		prinxt k
##	prinxt
##	for k in DD:
##		prinxt k
##
##	import time
##	tm = time.time()
##	for i in range(0,100000):
##		e = sdict(a=1,b=2,c=3, d="a", e='ø')
##	prinxt '* ``sdict()``    : ', round(time.time()-tm, 5), 'seconds'
##	tm = time.time()
##
##	import time
##	tm = time.time()
##	_dict = sdict
##	for i in range(0,100000):
##		e = _dict(a=1,b=2,c=3, d="a", e='ø')
##	prinxt '* ``_dict()``    : ', round(time.time()-tm, 5), 'seconds'
##	tm = time.time()
##
##	from UserDict import UserDict
##	for i in range(0,100000):
##		e = UserDict(a=1,b=2,c=3, d="a", e='ø')
##	prinxt '* ``UserDict()``: ', round(time.time()-tm, 5), 'seconds'
##	tm = time.time()
##
##	for i in range(0,100000):
##		e = dict(a=1,b=2,c=3, d="a", e='ø')
##	prinxt '* ``dict()``    : ', round(time.time()-tm, 5), 'seconds'
##	tm = time.time()
##
##	for i in range(0,100000):
##		e = {'a': 1,'b':2,'c':3, 'd':"a", 'e':'ø'}
##	prinxt '* ``{}``        : ', round(time.time()-tm, 5), 'seconds'
##
##	prinxt sdict(a=1,b=2,c=3, d="a", e='ø').str()
##	import doctest
##	doctest.testmod(verbose=True)
##	prinxt 'tests passed'