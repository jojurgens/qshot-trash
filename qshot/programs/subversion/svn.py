#!/usr/bin/python
# -*- coding: utf-8-*-

'''
Class and functions functions for creating and checking out repositories, adding and
committing files, etc.


.. |config.subversion| replace:: ``Config.``:meth:`~qbrain.config.config.Config.subversion`
.. |config.mail| replace:: ``Config.``:meth:`~qbrain.config.config.Config.mail`
.. |add| replace:: :meth:`~qlib.svn.Client.add`
.. |commit| replace:: :meth:`~qlib.svn.Client.commit`
.. |add_commit| replace:: :meth:`~qlib.svn.Client.add_commit`
.. |add_all| replace:: :meth:`~qlib.svn.Client.add_all`
'''

# IGNORE STRING:
# texture temp work_*  *.obj *.abc *.ass *.pyc *-.iff *.png *.exr *.dpx *.png *.jpg *.jpeg *.mayaSwatches

import time, sys, os
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


from qshot import Path
from qshot import sdict
import qshot.lib.helpers as h
try:
	import pysvn
except:
	sys.path.append(r's:\pipeline\external\python\site-packages')
	import pysvn

class SvnError(BaseException):
	pass
class UserError(BaseException):
	pass
def handleException2(ex):
	raise ex

##from qbrain.config.config import Config
##cnf = Config()

svn_paths = sdict(
    #repositories_file = r'\\qweb\subversion_repositories\\',
    #repositories_file = r'\\qweb\subversion_repositories\\',
    repositories_file = r'S:\subversion',
    repositories_web = 'https://www.qvisten.no:6816/svn/',
    #svn = r'"C:\Program Files\CollabNet Subversion\svn.exe"',
    svnadmin = r'S:\pipeline\programfiles\svn\bin\svnadmin.exe',
    require_message = False
)
if os.getenv('USERDOMAIN', '').lower() != 'qvisten':
	svn_paths = sdict(
	    #repositories_file = r'\\qweb\subversion_repositories\\',
	    #repositories_file = r'\\qweb\subversion_repositories\\',
	    repositories_file = r'C:\qvisten\S\subversion',
	    repositories_web = 'https://www.qvisten.no:6816/svn/',
	    #svn = r'"C:\Program Files\CollabNet Subversion\svn.exe"',
	    svnadmin = r'C:\qvisten\svn\bin\svnadmiXn.exe',
	    require_message = False
	)

class Client(object):
	'''
	Front end to ``pysvn.Client``. Does the main Subversion operations; add, commit, etc.

	Requires ``pysvn`` to be installed. http://pysvn.tigris.org/

	Note: Adding and committing is slightly different than in pysvn.

	* When adding an item that resides in a version controlled folder structure,
	  but the nearest parent(s) isn't versioned controlled, the parent is added
	  as well.
	* Add and commit are non recursive by default. Only the specified items are
	  committed, not the children.
	* Trying to add an already version controlled item completes silently, rather
	  than raising an exception.
	* When adding new files, you should generally use |add_commit|, not |add|
	  and |commit| separately. NO! Use commit with autoAdd!\n
	  * |add_commit| does adding and committing in a single operation, including
	    adding nonversioned parents.
	  * It also splits the commit into separate batches,
	    thereby reducing the risk of errors (Subversion has a tendency to mess up
	    when committing a large number of newly added files).

	**TODO**:

	* Handle authentication, usernames, etc!
	* Get rid of add_commit; should be integrated with standard andd and committ methods.
	* Retry on errors, including splitting large commits up into smaller batches.
	* Generator version of commit (yield each batch - for PyQt progressbars etc)
	* Move error handling to decorator.

	Example: ::

	   from random import randint
	   from qpath import Path

	   name = 'unittest_%s' %  randint(0,999999)

	   # create repository
	   repo = create_repository('S:/subversion/'+name)

	   # Instance Client class
	   client = Client()

	   # check out
	   projectFolder = Path('S:/projects/'+name).mkdir()
	   client.checkout(
	       url=unicode('file:///'+repo),
	       path=unicode(projectFolder))

	   # make some folders
	   children = []
	   for i in range(4):
	   	children.append(Path(projectFolder, i).mkdir())

	   # Add and commit all children in one go
	   client.add_commit(children, 'Adding stuff')
	   assert client.is_svn(children[0])

	   # Add a folder and a subfolder
	   f1 = Path(projectFolder, 'folder1').mkdir()
	   f2 = Path(f1, 'subFolder').mkdir()

	   # Add the subfolder. client.add() will automatically add the parent as well
	   added = client.add(f2)

	   # Commit both
	   client.commit([f1,f2], 'Adding stuff')
	'''
	errorLevel = 'strict'
	errorLog = True # disable while unittesting

	def __init__(self, username=None):
		self.client = pysvn.Client()

		if not username:
			username = os.getenv('USERNAME', os.getenv('USER'))

		self.init_loginData()

	def init_loginData(self):
		'''Sets the username and password on ``svn.client``. Called by the constructor.

		This is just a cheap hack for the time being.
		'''

		self.client.callback_get_login = \
		    lambda realm, username, may_save:(True, username, "Polsevev4", True)


	def __getattr__(self, key):
		if key=='checkin':
			return self.commit
		if key == 'create_repository':
			raise AttributeError(
			    'svn.create_repository is a separate function, not a method on svn.Client')
		if key in dir(self.client):
			raise AttributeError("'%s' is not an attribute on Client. " % key+\
			                     'If you were trying to access a pysvn method, go trough Client.client')
		raise AttributeError(key)

	def checkout(self, url, checkout_target, recurse=True, http=False, **kwargs):
		'''Checkout the repository at ``url`` into the location specified by ``checkout_target``.

		:param str url:
		  Repository url. This may be the repository name only when using default
		  repository location as set in |config.subversion|
		:param str checkout_target:
		  Directory to do checkout in.
		:param bool recurse:
		  Recursively check out a directory's children. Default True.
		:param int revision:
		  Check out a particular version of the source tree. Pass int or pysvn.Revision
		:param bool ignore_externals:
		  Ignore externals definitions (ie sub repositories). Default False.

		**Return:** the number of the checked out revision (int).
		'''
		checkout_target = Path(checkout_target)
		checkout_target.mkdir()

##		if ':' not in url:
##			if cnf.hostname!='balle':
##				url = cnf.subversion.repositories_web + url
##			else:
##				url = 'file:///' + url
##				#url +='/xp' # test this
##
##				#try:


		# URL TEMP HACK
##		if not url.startswith('file:///'):
##			url = 'file:///' + str(url).replace('\\', '/')

		url = self.get_url(url)
		checkout_target = str(checkout_target)
		try:
			revision = self.client.checkout(url, checkout_target,  recurse=recurse)
		except Exception as err:
			if 'is already a working copy for a different URL' in str(err):
				raise err

			print err
			print 'retrying'

			retry = os.system('svn checkout "%s" "%s"' % (url,checkout_target))
			if retry == 1:
				raise Exception('That went straight down the drain, man')

		#, **kwargs)
##				except pysvn._pysvn.ClientError, err:
##					raise handleException2(SvnError,
##							               'svn checkout '+self._exception_message(err),
##							               self.errorLevel, locals())
##				except Exception, err:
##					raise err

		print 'Checked out repository %s in %s' % (revision.number, checkout_target)
		print 'Revision:', revision

		return int(revision.number)

	def _exception_message(self, err):
		exceptionName = str(type(err)).split('.')[-1].split("'")[-2]
		return exceptionName + ': '+ err.message

	def get_url(self, url):
		url = str(url).replace('\\', '/')
		if not url.startswith('file:///'):
			url = 'file:///' + str(url)
		return url

	def add_all(self, path_list, recurse=True, force=False, ignore=False, depth=None):
		'''
		Schedules all the files or directories specified in ``path_list`` for addition to
		the repository.

		:param list path_list:
		  Files to add/commit.
		:param bool recurse:
		  Recursively add a directory's children. Default True.
		:param bool force:
		  Force operation to run. (No idea what that means.) Default False.
		:param bool force:
		  If True disregard default and ``svn:ignore`` property ignores.
		  Default False (opposite of pysvn - we really dont need people
		  to add 4 gigabytes of exr files, thank you very much).
		:param int depth:
		  Recursion depth. i think...

		This is the default pysvn.client.add behaviour. |add| only adds the
		specified items.

		TODO: Integrate with |add|.
		'''
		return self.client.add(path_list, recurse, force, ignore, depth)


	def add(self, f, climb=False, prnt=True):
		'''Adds a file or list of files to Subversion.

		This ONLY adds the specified files, not any children. To add children as
		well, use |add_all|.

		If parent folder isn't subversioned, walks the hierarchy upwards until it
		finds one that is, then adds all parent folders down again to the original
		target file/folder.'''
		added = []
		if climb:
			if isinstance(f, (list, tuple)):
				# Adding multiple files. Just call add with one file at the time.
				for ff in f:
					added = self._get_files_to_add(ff, climb, added, 0)
			else:
				added = self._get_files_to_add(Path(f), climb, added, 0)
		else:
			if isinstance(f, (list, tuple)):
				added = f
				# todo: find commmon parent
				pass#raise Exception('blahhhrggh')
			else:
				if not self.is_svn(Path(f).parent):
					raise Exception('parent not versioned')
				added = [f]

		if added:
			added.sort() # important, so shit is added in the correct order
			added = [unicode(f) for f in added]
			for f in added:
				print 'Adding', f
				try:
					print self.client.add(unicode(f), recurse=False)
				except Exception as err:
					print 'Add error:', err
		if prnt:
			if len(added)==0:
				print 'No new files added.'
			elif len(added)==1:
				print 'Added',f
			elif len(added)>1:
				print 'Added', h.plural(len(added), 'file')+':\n\t','\n\t'.join(added)

		return added


	def _get_files_to_add(self, f, climb, added, itrs):
		trying = f
		if self.is_svn(f) or f in added:
			# file is already subversioned, so no point adding
			return added
		# avoid infinite recursion
		if itrs>100:
			raise Exception, 'Iterating for way too long'

		if not isinstance(f, Path):
			f = Path(f)

		# make sure parent is subversioned
		if not self.is_svn(f.parent) and f.parent not in added: # is parent version controlled
			if not climb:
				raise SvnError('add', "Parent folder isn't version controlled", locals())
			# Parent folder isnt subversioned, so got to step upwards until we
			# reach a parent that is
			if f.ismount():
				# We've stepped all the way up to the main drive and still nothing
				# is subversioned. About time to give up.
				raise SvnError("Failed to add '%s'" % trying)

			# For each step we walk upwards, add the current step to added
			added.append(f)

			self._get_files_to_add(f.parent, climb, added, itrs)

		else:
			# The item's parent is subversioned, so it's safe to add right away
			added.append(f)
		return added


	def commit(self, path_list, log_message=None, recurse=False, **kwargs):
		'''
		Commits a file or a list of files.

		:param list path_list:
		  List of files to commit.
		:param str log_message:
		  Commit message. Raises an exception if empty and
		  |config.subversion| ``.require_message`` is True.
		:param bool recurse:
		  Recursively commit a directory's children with the same log message. Default False.
		:param bool keep_locks:
		  Prevent locks in the path being unlocked.

		**Return:** revision number (int), or ``None`` if nothing was committed (no files changed).

		Note: PySvn calls commit ``checkin`` for some stupid reason, so we allow both here.
		'''
##		if not log_message:# and cnf.subversion.require_message:
##			handleException2(UserError, 'You must enter a commit message', self.errorLevel, locals())

		if not log_message:
			print 'You ought to write a log message'
		commits = []

		if isinstance(path_list,basestring):
			# if user passed list or tuple of files, convert to string
			path_list = path_list,

		if not path_list:
			handleException2(UserError, 'Nothing to commit', 'warn', locals())

		path_list = h.list_cleanup(path_list, sort=False)
		path_list = [unicode(p) for p in path_list]

		AUTO_ADD = True
		if AUTO_ADD:
			for f in path_list:
				if not self.is_added:
					self.add(f)

##		try:
		log_message = log_message or ''
		revision = self.client.checkin(path_list, log_message, recurse=recurse, **kwargs)
##		except pysvn._pysvn.ClientError, err:
##			#if 'is not under version control' in str(err)
##			raise handleException2(SvnError,
##			                       'svn commit '+self._exception_message(err),
##			                       self.errorLevel, locals())
##		except Exception, err:
##			raise err

		if not revision:
			print 'Nothing to commit.'
			return None
		else:
			print 'Commited revision %i' % revision.number
		return revision.number

	def add_commit(self, path_list, log_message, batchSize=5, climb=True):
		'''Perform batch add/commit on a list of files.

		All files are added in one go, then committed in batches. Subversion has a
		tendency to screw up when trying to commit a lot of files at the same time,
		so including only a limited number of files in each commit is a lot safer.

		Note that this does *not* commit files that have already been added and commited.
		TODO: retry on error.

		:param list path_list:
		  Files to add.
		:param str log_message:
		  Commit message.
		:param int batchSize:
		  Number of files to commit at a time.
		:param bool climb:
		  If parent file/folder that is being added isn't subversioned, walk up path
		  until we hit a parent folder that is, then add/commit downwards from there.
		  Default True.

		**Return:** list of tuples for each batch, containing commit revision number
		and files in batch.
		'''
		batches = []; batch = []; added = []; committed= []
		if (isinstance(path_list, basestring)):
			path_list = [path_list]
		if isinstance(path_list, tuple):
			path_list = list(path_list)
		path_list.sort()

		# Add/sort files into batches of given size
		for i, f in enumerate(path_list):
			# Add files. Note that we may add multiple parent folders as well - in cases
			# where user passed a file whose parents isnt subversioned - so some batches
			# may be a bit larger than they're supposed to
			batch += self.add(f, climb=True)

			if len(batch)>=batchSize or i==len(path_list)-1:
				batches.append(batch)
				batch=[]

		# svn commit batches
		for i, batch in enumerate(batches):
			if len(batch)==0:
				continue

			# Here we commit only those that were added. Actually, if we tried to add a
			# file that was already added, what happens to that? Should we commit in any
			# case? Food for thought, man. Food for thought.
			commitResult = self.commit(batch, log_message)
			committed.append([commitResult, batch]) # revision, files

		return committed

	#def info(self, f):
	#	'''**Return:** dict with the results of ``self.client.info2`` flattened into a single dict.'''
	#	info = self.clieF

	def is_svn(self, f):
		'''
		* Return ``True`` if file/folder is version controlled.
		* Return ``True`` if item has been added but not committed yet
		  (use ``is_added`` to know if it's been added but not committed yet)
		* Return ``False`` if file isn't subversioned.

		TODO: What if it isnt, but its inside a subversioned folder?
		'''
		try:
			self.client.info2(unicode(f))
		except Exception as err:
			if 'is not a working copy' in err.message\
			   or 'not under version control' in err.message:
				return False
			else:
				print err
		return True

	def is_added(self, f):
		'''
		* Return ``True`` if file/folder is added but NOT committed.
		* Return ``None`` if item is version controlled already.
		* Return ``False`` if file isn't subversioned.
		'''
		if not self.is_svn(f):
			return False

		try:
			info = self.client.info2(unicode(f))
		except Exception as err:
			if 'not under version control' in err.message:
				return False
			raise err

		status = str(info[0][1].data['wc_info'].schedule)

		if status=='add':
			return True
		else:
			return False


	def status(self, f):
		'''Returns ``wc_schedule`` status.

		* ``False`` - Not version controlled.
		* ``normal`` - Nothing to commit.
		* ``add`` - Slated for addition.
		* ``delete`` - Slated for deletion.
		* ``replace`` - Slated for replacement (delete + add).
		'''
		try:
			return str(self.client.info2(unicode(f))[0][1].data['wc_info'].schedule)
		except:
			return False

def create_repository(repository_dir, repository_name, errors='ignore'):
	'''Create a new repository with svnadmin.

	Note:

	* The user MUST have file access to the repository location.
	* Path to svnadmin must be set in |config.subversion|.
	* Gotta figure out how to use svnadmin remotely at some point.

	**Return:** path to repository.
	'''
	# TEMP HACK FUCK YOU
	#name
	#repository_dir = repository_dir or
	repo = Path(svn_paths.repositories_file, repository_dir, repository_name)

	if repo.exists(): # todo: assert that folder contains repository files
		message = "Repository '%s' already exists" % repo # use handleError here
		#if errors=='ignore':
		#	return repo
		if errors=='warn':
			print "Warning: "+message
		if errors=='strict':
			raise SvnError('create', message, 0, locals())

		return repo
	else:
		repo.mkdir()

	cmd = svn_paths.svnadmin+' create '+repo#; print cmd; os.system(cmd)
	print cmd
	result = _execute(str(cmd))

	# svnadmin finished quietly, so die if there was a message
	if result or not repo.exists():
		raise SvnError('create repository',
		               'Failed to create repository in '+repo+'. Error: \''+result+'\'', locals())

	print 'Created new repository in '+repo
	return repo



def _execute(command):
	'''_executes a command with ``subprocess.Popen``'''
	from subprocess import Popen, PIPE, STDOUT
	#if 'maya' in sys.path:
	#	import maya.cmds as m
	p = Popen(command, shell=False, stdin=PIPE, stdout=PIPE, stderr=STDOUT)#, close_fds=True)
	output = p.stdout.read()
	return output#handleMessages(output)



################################################################################
################################################################################
################################################################################

def _demo():
	from random import randint
	name = 'unittest_%s' %  randint(0,999999)

	# create repository
	repo = create_repository('S:/subversion/'+name)

	# Instance Client class
	client = Client()

	# check out
	projectFolder = Path('S:/projects/'+name).mkdir()
	client.checkout(
	    url=unicode('file:///'+repo),
	    path=unicode(projectFolder))

	# make some folders
	children = []
	for i in range(4):
		children.append(Path(projectFolder, i).mkdir())

	# Add and commit all children in one go
	client.add_commit(children, 'Adding stuff')
	assert client.is_svn(children[0])

	# Add a folder and a subfolder
	f1 = Path(projectFolder, 'folder1').mkdir()
	f2 = Path(f1, 'subFolder').mkdir()

	# Add the subfolder. client.add() will automatically add the parent as well
	added = client.add(f2)

	# Commit both
	client.commit([f1,f2], 'Adding stuff')


if __name__=='__main__':
	message = sys.argv[1]
	files = sys.argv[2:]
	print sys.argv
	#try:
	try:
		client = Client()
		client.add_commit(files, message)
		print ('Added and committed files.')
		time.sleep(1)
	except Exception as err:
		print err.__class__.__name__, err
		raw_input('An error has ocurred. Please send a screengrab of this window to Jo,\n'
		          'and add the files to Subversion manually.')


	#except:
	#	raw_input('An error has ocurred. Please tell Jo immediately')