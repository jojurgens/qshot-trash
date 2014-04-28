try:
	import maya.cmds as cmds
except:
	pass

PRINT = False
import qshot.config
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class Node(unicode):
	__items__ = []
	__nodename__ = None

	log = register_logger(_LOGNAME+'.FCP').debug
	log2 = log
	logging = True
	log_indent = 5

	def __new__(class_, name, maya, siblings=None, **kwargs):
		#log(None, text="%s.__new__(name='%s', maya=%s, siblings=%s, **%s" % (class_.__name__, name, maya, siblings, kwargs))

		siblings_ = siblings or {}
		del(siblings)
		if siblings_:
			siblings_ = [s['name'] for s in siblings_]
		orig_name = name
		if maya:
			if class_.type == 'shot':
				name = cmds.shot(name, **kwargs)
				#name = cmds.rename(shot, name)
				if PRINT:
					print "cmds.shot('%s', **%s) # Result: %s #" \
						  % (orig_name, str(kwargs), name)

			elif class_.type == 'audio':
				name = cmds.createNode("audio", name=name)
				if PRINT:
					print "cmds.createNode('audio', '%s') # Result: %s #" % (orig_name, name)

			elif class_.type == 'shotTrack':
				#name = cmds.sound(name, **kwargs)
				#name = cmds.createNode("audio", name=name)
				name = cmds.shotTrack(name, **kwargs)
				if PRINT:
					print "cmds.shotTrack('%s', **%s) # Result: %s #" \
						  % (orig_name, str(kwargs), name)
		else:
			'''If NOT maya, we need to ensure that the shot is assigned a
			unique name, so shots in the dict don't overwrite eachother

			For now, just add a number to the end. Not sure that's the best way,
			although it's default Maya behaviour

			TODO: Parser has to look out for duplicate names
			'''
			#i = 1
			#name = 'temp_shotName'+name.replace('shot', '')
			#basename = name
			i = 1
			nameOrig = name
			# make sure that we don't get identically named shots in the sequence
			while name in siblings_:
				name = '%s_%03d' % (nameOrig, i)
				i += 1

		#if not maya and 'maya_shotFucker_' not in name: # is first shot
		#	name = 'maya_shotFucker_%s%03d' % (basename, 0)

		instance = unicode.__new__(class_, name)
		#class_.__items__.append(instance)
		class_.__nodename__ = instance

		return instance

	def __init__(self, name, maya, **kwargs):
		self.log(a="name='%s', maya=%s, **%s" % (name, maya, kwargs))

		self.MAYA = maya
		# name is NOT what is passed to the constructor, because the name may
		# have been changed by __new__ (to avoid duplicate nodes names)
		self.name = self.__nodename__
		self.__dict__.update(kwargs)

	def __getitem__(self, k):
		return self.__dict__[k]

	def edit(self, **kwargs):
		self.log(loc=locals())
		self.__dict__.update(kwargs)
		if self.MAYA and self.type=='shot':
			cmds.shot(self.name, edit=True, **kwargs)
		elif self.MAYA:
			cmds.sound(self.name, edit=True, **kwargs)

		if PRINT:
			print "cmds.%s('%s', edit=True, **%s)" % (self.type, self.name, str(kwargs))


	def query(self, **kwargs):
		self.log2(loc=locals())
		if self.MAYA:
			if self.type=='shot':
				return cmds.shot(self.name, query=True, **kwargs)
			else:
				return cmds.sound(self.name, query=True, **kwargs)
		else:
			assert len(kwargs)==1
			return getattr(self, kwargs.keys()[0])

	def update(self, **kwargs):
		self.log2(message = kwargs.keys())
		self.__dict__.update(kwargs)

	def setAttr(self, attr, value):
		self.log2(a="'%s', %s" % (attr, isinstance(value, basestring) and "'%s'"%value or value))
		if self.MAYA:
			cmds.setAttr('%s.%s' % (str(self), attr), value)
		self.__dict__[attr] = value

	def keys(self):
		return sorted(self.__dict__.keys())

class Shot(Node):
	type = 'shot'

class Audio(Node):
	type = 'audio'
class ShotTrack(Node):
	type = 'shotTrack'


class MayaCmds(object):
	def __init__(self):
		self.calls = []
		self.shots = {}
		self.sounds = {}

	def shotTrack(self, *args, **kwargs):
		self.calls.append(('shotTrack', args, kwargs))
		return cmds.shotTrack(*args, **kwargs)

	def setAttr(self, name, value, **kwargs):
		self.calls.append((name, value, kwargs))