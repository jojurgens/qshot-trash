from __future__ import print_function
from qshot.qsix import unicode
try:
	import maya.cmds as cmds
except:
	pass

PRINT = True

class Node(unicode):
	__items__ = []
	__nodename__ = None
	def __new__(class_, name, maya, siblings=None, **kwargs):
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
					print("cmds.shot('%s', **%s) # Result: %s # ef42" \
						  % (orig_name, str(kwargs), name))

			elif class_.type == 'audio':
				name = cmds.createNode("audio", name=name)
				if PRINT:
					print("cmds.createNode('audio', '%s') # Result: %s # ar85" % (orig_name, name))

			elif class_.type == 'shotTrack':
				#name = cmds.sound(name, **kwargs)
				#name = cmds.createNode("audio", name=name)
				name = cmds.shotTrack(name, **kwargs)
				if PRINT:
					print("cmds.shotTrack('%s', **%s) # Result: %s # kp98" \
						  % (orig_name, str(kwargs), name))
		else:
			'''If NOT maya, we need to ensure that the shot is assigned a
			unique name, so shots in the dict dont overwrite eachother

			For now, just add a number to the end. Not sure that's the best way,
			although it's default Maya behaviour

			TODO: Parser has to look out for duplicate names
			'''
			#i = 1
			#name = 'temp_shotName'+name.replace('shot', '')
			#basename = name
			i = 1
			nameOrig = name
			# make sure that we dont get identically named shots in the sequence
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
		self.MAYA = maya
		# name is NOT what is passed to the constructor, because the name may
		# have been changed by __new__ (to avoid duplicate nodes names)
		self.name = self.__nodename__
		self.__dict__.update(kwargs)

	def __getitem__(self, k):
		return self.__dict__[k]

	def edit(self, **kwargs):
		self.__dict__.update(kwargs)
		if self.MAYA and self.type=='shot':
			cmds.shot(self.name, edit=True, **kwargs)
		elif self.MAYA:
			cmds.sound(self.name, edit=True, **kwargs)

		if PRINT or self.type=='audio':
			print("cmds.%s('%s', edit=True, **%s)" % (self.type, self.name, str(kwargs)))


	def query(self, **kwargs):
		if self.MAYA:
			if self.type=='shot':
				return cmds.shot(self.name, query=True, **kwargs)
			else:
				return cmds.sound(self.name, query=True, **kwargs)
		else:
			assert len(kwargs)==1
			return getattr(self, kwargs.keys()[0])

	def update(self, **kwargs):
		self.__dict__.update(kwargs)

	def setAttr(self, attr, value):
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