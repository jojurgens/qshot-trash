from svn import *


class SvnTest():
	def __init__(self, *args):
		self.client = Client()
		#self.repo = Path('s:/subversion/_unittests/').append_date()

		# create a dummy folder that will be subversioned
		self.name, self.folders = self._createFolders('s:/subversion/_unittests/', 7)

		# create and check out repository or the demo folder we just made
		self.repo = create_repository('', self.name)

##		if cnf.hostname=='balle':
		# use file protocol. TODO: make this a config
		wc = self.client.checkout('file:///'+self.repo.slash(False).str,
		                          's:/subversion/_unittests/'+self.name)
##		else:
##			# use http
##			wc = self.client.checkout(name, 's:/subversion/_unittests/'+self.name)


	def _createFolders(self, parentFolder, numFolders=5):
		from random import randint
		#name = 'unittest'+self.repo.name
		name = 'unittest_%s' %  randint(0,999999)
		target = parentFolder+name
		children = []

		for i in range(numFolders):
			children.append(Path(target, i).mkdir())

		return name, children

	def test_1_batchAdd(self):
		# Batch add and commit folder contents
		batchy = self.client.add_commit(self.folders, '123', batchSize=3)

		assert len(batchy)==3
		assert batchy[0][1] == self.folders[:3]
		assert batchy[1][1] == self.folders[3:6]
		assert batchy[2][1] == [self.folders[6]]

		for f in self.folders:
			assert self.client.is_svn(f)
			assert self.client.is_added(f) is False
			assert self.client.status(f) == 'normal'

	def test_addCommit_single(self):
		# Add/commit a single file
		ff = Path('s:/subversion/_unittests', self.name, 'hoobie.txt').write('')
		self.client.add(ff)

		assert self.client.is_svn(ff) is True
		assert self.client.is_added(ff) is True
		assert self.client.status(ff) == 'add'

		self.client.commit(ff, 'py testing') # FUCK!

	def test_addSubfolder(self):
		# Add another folder and a child file, then add only the file, without
		# the parent folder. add() figures out that it has to add both the file and its parent.
		f1 = Path('s:/subversion/_unittests/', self.name, 'subDir1').mkdir()
		f2 = Path(f1, 'file1.txt').write('')
		try:
			added = self.client.add(f2)
			raise Exception('Should have raised')
		except Exception as err:
			if str(err) != 'parent not versioned':
				raise Exception('Should have raised')
		added = self.client.add(f2, climb=True)
		assert added == [f1, f2]
		#assert is_svn(f2)

		# Commit both files. Note that add() **Return:** all files that were added. You
		# should passs these to commit(), as they may include additional parent
		# folders that had to be added.
		committed = self.client.commit(added, 'py testing')
		assert self.client.is_svn(f2)

		#add_commit() works the same way.
		f1 = Path('s:/subversion/_unittests/', self.name, '2').mkdir()
		f2 = Path(f1, 'file2.txt').write('')
		add_commit = self.client.add_commit(f2, 'py testing')

	def test_commitErrors(self):
		# Attempt to commit a file that hasnt been added. This will fail;
		# gonna deal with that later.
		f = Path(self.folders[0], 'sillyFolder')
		try:
			self.client.commit(f.mkdir())
			raise Exception, 'This should have raised'
		except:
			pass

		self.client.add(f)

		# Committing without without message fails
		try:
			self.client.commit(f, '')
			raise Exception, 'this should have raised'
		except:
			pass

		assert self.client.is_svn(f)
		self.client.client.revert(f.str)
		assert self.client.is_svn(f) is False

	def test_addCommit(self):
		## Add another folder and a subfolder
		f1 = Path('s:/subversion/_unittests/', self.name, 'subDir2').mkdir()
		f2 = Path(f1, 'subDir2b').mkdir()
		#addTwo = self.client.add(f1,f2)) FIXME: Tuuple fails
		addTwo = self.client.add([f1,f2])
		assert len(addTwo)==2
		assert addTwo == [f1, f2]

		# Committing only the second dir will fail, because parent hasnt been committed.
		# TODO: commit climb
		try:
			self.client.commit(f2, 'py testing')
			raise Exception, 'This should have raised'
		except:
			pass
##		except SvnError, err:
##			# todo; Avoid error logging/mails on every unit test run
##			pass
##		except:
##			raise Exception, 'This should have raised SvnError'


		# Committing only (second, first) will fail???, because parent hasnt been committed?? AutoSort?
		# TODO: commit climb
		# Committing BOTH works, even when in wrong order
		# NO IT DOESNT FAIL BECAUSE ITS DONE ALPHABETICALLY!
		com1 = self.client.commit([f2, f1], 'py testing')


		# Committing both at the same time, on the other hand, works.
		self.client.commit(addTwo, 'py testing')

		# Same goes for adding/committing only the second file using add_commit()
		f1 = Path('s:/subversion/_unittests/', self.name, 'subDir3').mkdir()
		f2 = Path(f1, 'subDir4').mkdir()
		add_commit = self.client.add_commit(f2, 'xyz')
		assert add_commit[0][1] == [f1,f2]

	def test_addVersioned(self):
		# trying to add a file that is already added does nothing (pysvn raises an exception)
		# NO IT DOESNT, MAN
		f = Path('s:/subversion/_unittests/', self.name, 'text.txt').mkfile()
		addCommit1 = self.client.add_commit(f, 'pypy')
		addCommit2 = self.client.add_commit(f, 'pypy')
		add = self.client.add(f)
		commit = self.client.commit(f, 'pypy')

		assert isinstance(addCommit1[0][0], int)
		assert addCommit1[0][1] == [f]
		assert addCommit2 == []
		assert add==[f]
		assert commit==None


	def test_userError(self):
		try:
			self.client.commit('c:/kuk')
			raise Exception, 'This should have raised UserError'
		except pysvn.ClientError, err:
			pass
		except Exception as err:
			raise Exception, 'This should have raised UserError'



if __name__  ==  '__main__':
	tm = time.time()
	test = SvnTest()
	test.test_1_batchAdd()
	test.test_addCommit()
	test.test_addCommit_single()
	test.test_addSubfolder()
	test.test_addVersioned()
	test.test_commitErrors()
	test.test_userError()

	print 'Ran all tests in', round(time.time()-tm, 5), 'seconds'