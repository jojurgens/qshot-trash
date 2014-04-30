import os
def getApplicationVersionAsFloat():
	return 2012.0

def source(f):
	assert os.path.exists(f), f+' does not exist'

def svnInit(z):
	return True

def evalDeferred(x):
	return True