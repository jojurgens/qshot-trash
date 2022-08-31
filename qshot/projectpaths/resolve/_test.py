import sys

if __name__=='__main__':
	sys.path.insert(0, '..')
	from resolve import project, version

	project._test_resolve_project()
	project._test_split_projectdir()
	version._test_versiondata()
	version._test_resolve_version()

	sys.exit(1)
