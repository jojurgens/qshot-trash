#!/usr/bin/env python
# -*- coding: utf-8 -*-

# Miville
# Copyright (C) 2008 Société des arts technologiques (SAT)
# http://www.sat.qc.ca
# All rights reserved.
#
# This file is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 2 of the License, or
# (at your option) any later version.
#
# Miville is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Miville.  If not, see <http://www.gnu.org/licenses/>.

"""
https://svn.sat.qc.ca/trac/miville/browser/trunk/py/docs/generate_modules.py?rev=3474

This script parses a directory tree looking for python modules and packages and
create ReST files appropriately to create code documentation with Sphinx.
It also create a modules index.
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, r'C:\qvisten_pipeline\qload')
sys.path.insert(0, r'C:\qvisten_pipeline\qrender')
import qshot
print qshot
import optparse

# automodule options
OPTIONS = ['members',
           'undoc-members',
           #'inherited-members', # disable because there's a bug in sphinx
           'show-inheritance']

#PACKAGES = ['/qshot/api',



def recurse_tree(startDir, excludes, opts, packages):
	"""
	Look for every file in the directory tree and create the corresponding
	ReST files.
	"""
	startDir = startDir.replace('\\','/')+'/'
	package_name = None

	# check if the base directory is a package and get its name
	if '__init__.py' in os.listdir(startDir):
		package_name = os.path.abspath(startDir).split(os.path.sep)[-1]

	toc = []
	#excludes = []
	#excludes = format_excludes(startDir, excludes)
	# dir path/import path

	for file_path, import_path in packages:
		# walk source dir, looking for .py files
		tree = os.walk(os.path.join(startDir, file_path), False)
		for root, subs, files in tree:
			root = root.replace('\\', '/')

			if excludeDir(root):
				# skip ecxluded dirs
				continue

			if '/.' in root or '/_' in root:
				# skip private dirs, .svn, .git, etc
				continue

			# remove hidden ('.') and private ('_') directories
			subs = [sub for sub in subs if sub[0] not in ['.', '_']]

			# keep only the Python script files, and exclude those we dont like
			py_files = [f for f in files if os.path.splitext(f)[1] == '.py' and not exclude(root+'/'+f)]

			if not py_files or not os.path.exists(os.path.join(root, '__init__.py')):
				# No py files found, or not a package (no __init__.py in directory)
				continue

##			print root, subs, files

			'''package_name = root.replace(startDir, '').replace('/', '.').replace('\\', '.')'''
			package_name = root.replace(startDir, '').replace('/', '.').replace('\\', '.')
			if import_path:
				package_name = import_path + package_name.split(import_path)[-1]

			toc.extend(doPackage(root, package_name, py_files, startDir, subs, opts))

		# create the module's index
		if not opts.notoc:
			write_modules_toc(toc, opts)

def doPackage(root, package_name, py_files, startDir, subs, opts):
	'''Go through files in package and create one package file, and separate module files'''
	print 'doPackage', package_name, len(py_files)

	toc = []
	subroot = root[len(startDir):].lstrip(os.path.sep).replace(os.path.sep, '.')
	if root == subroot:
		pass
##				# we are at the root level so we create only modules
##				for py_file in py_files:
##					module = os.path.splitext(py_file)[0]
##					# add the module if it contains code
##					if check_for_code(os.path.join(path, '%s.py' % module)):
##						write_module_file(package_name, module, opts)
##						toc.append(module)
	elif not subs and "__init__.py" in py_files:
		# todo: will this still walk further down? think so...
		pass
		# we are in a package without sub package
		# check if there's only an __init__.py file
		if len(py_files) == 1:
			# check if there's code in the __init__.py file
			if check_for_code(os.path.join(root, '__init__.py')):
				write_packageFile(root, package_name, subroot, py_files, opts=opts)
				toc.append(subroot)
		else:
			write_packageFile(root, package_name, subroot, py_files, opts=opts)
			toc.append(subroot)
	elif os.path.exists(os.path.join(root, '__init__.py')):
		# we are in package with subpackage(s)
		write_packageFile(root, package_name, subroot, py_files, opts, subs)
		toc.append(subroot)
	else:
		# if recurse, go looking for subdirectories containing __init__.py
		pass

##	# write package's module files
##	for py_file in py_files:
##		if py_file=='__init__.py':
##			continue
##		module = os.path.splitext(py_file)[0]
##
##		# add the module if it contains code
##		if check_for_code(os.path.join(root, module+'.py')):
##			write_module_file(package_name, module, opts)
##			toc.append(package_name+'.'+module)
	return toc

def write_module_file(package, module, opts):
	"""Build the text of the file and write the file."""
	fname = create_file_name('modules', package+'.'+module, opts)
	if not opts.force and os.path.isfile(fname):
		pass#print "already exists: %s" % os.path.basename(fname)
	else:
		print 'Creating file %s (module).' % os.path.basename(fname)
		#text = text_heading2('', module)
		text = text_sub(module)
		text += text_directive(package, module)

		writeFile(fname, text, opts)


def write_packageFile(root, master_package, subroot, py_files, opts, subs=None):
	'''Build a single file for each package in geneerated/packages, containing links to the module fioles. For example: ::

	   edl
	   ===

	   .. automodule:: edl.__init__
		   :members:

	   **Modules:**

	   .. toctree::
		  :maxdepth: 1

		  ../modules/edl.EDL
		  ../modules/edl.grid
		  ../modules/edl.timecode
		  ../modules/edl.util

	'''
	package = master_package#os.path.split(root)[-1].lower()
	fname = create_file_name('packages', master_package, opts)

##	pyf = []
##	for f in py_files:
##		if not exclude(root+'/'+f, []):
##			pyf.append(f)
##	py_files = pyf # todo: combine w module
##	if not py_files:
##		return

##	if not opts.force and os.path.isfile(fname):
##		print 'File already exists: %s' % os.path.basename(fname)
##		return

	print 'Creating file %s (package).' % os.path.basename(fname)

	text = text_heading2('', package, 'Package')

	#kind = "Package" # MOVE TO TOP OF PAGE!
	#continue # todo: handle init
	text += '''
.. automodule:: %s.__init__
    :members:

**Modules:**

''' % package

	text += _write_packageFile__toc(root, py_files, package)
	#text = write_packageFile_subPackages(text, subs, root, subroot)
	text = _write_packageFile__fullDoc(text, py_files, root, subroot, package, master_package)

	writeFile(fname, text, opts)

def _write_packageFile__toc(root, py_files, package):
	# add each package's module
	lines = [
	    '.. toctree::',
	    '   :maxdepth: 1',
	    '']
	for py_file in py_files:
		if not check_for_code(os.path.join(root, py_file)):
			# don't build the file if there's no code in it
			continue
		moduleFile = os.path.splitext(py_file)[0]
		if moduleFile == '__init__':
			continue
		lines.append('   ../modules/%s.%s' % (package, moduleFile))
	t = '\n'.join(lines)
	return t

def _write_packageFile__fullDoc(text, py_files, root, _subroot, package, master_package):
	# add each package's module
	lines = []
	for py_file in py_files:
		if not check_for_code(os.path.join(root, py_file)):
			# don't build the file if there's no code in it
			continue
		moduleFile = os.path.splitext(py_file)[0]
		py_path = '%s.%s' % (master_package, moduleFile)
		kind = "Module"
		if moduleFile == '__init__':
			continue
		else:
			lines.append(text_sub(moduleFile, 'Module'))
			lines.append(text_directive(package, moduleFile))
			lines.append('')
	t = '\n'.join(lines)
	return text+t

def write_packageFile_subPackages(text, subs, root, subroot):
	if subs == None: # todo: get subs here, not in caller
		subs = []
	else:
		# build a list of directories that are package (they contain an __init_.py file)
		subs = [sub for sub in subs if os.path.isfile(os.path.join(root, sub, '__init__.py'))]
		# if there's some package directories, add a TOC for theses subpackages
		if subs:
			text += '\n\n'+title_line('Subpackages', '-')
			text += '.. toctree::\n'
			text += '   :maxdepth: 1\n\n'
			for sub in subs:
				text += '   ../modules/%s.%s\n' % (subroot.replace('/', '.'), sub)
			text += '\n'
	return text

def write_modules_toc(modules, opts, name='modules'):
	"""
	Create the module's index.
	"""
	fname = create_file_name('', name, opts)
	if not opts.force and os.path.exists(fname):
		#print "already exists: %s" % os.path.basename(name)
		return

	print "Creating module's index modules.txt."
	text = text_heading2(opts.header, 'Modules')
	text += title_line('Modules:', '-')
	text += '.. toctree::\n'
	text += '   :maxdepth: %s\n\n' % opts.maxdepth

	modules.sort()
	prev_module = ''
	for module in modules:
		# look if the module is a subpackage and, if yes, ignore it
		if module.startswith(prev_module + '.'):
			continue
		if module.startswith('_') or '._' in module:
			continue
		prev_module = module
		text += '   %s\n' % module

	writeFile(fname, text, opts)


def create_file_name(what, base, opts):
	"""Create file name from base name, path and suffix"""
	return os.path.join(opts.destdir, what, "%s.%s" % (base, opts.suffix))

def text_directive(package, module):
	"""Create the automodule directive and add the options"""
	if package:
		directive = '.. automodule:: %s.%s\n' % (package, module)
	else:
		directive = '.. automodule:: %s\n' % module
	for option in OPTIONS:
		directive += '    :%s:\n' % option
	return directive

def text_heading(module, kind='Module'):
	"""Create the page heading."""
	module = module.title()
	heading = title_line(module + ' Documentation', '=')
	#heading += 'Documentation for %s %s documentation.\n\n' % (module, kind)
	heading += '%s documentation.\n\n' % module
	return heading

def text_heading2(subroot, module, kind='Module'):
	"""Create the page heading. ::

	  qbrain.gui
	  ==========

	  gui documentation.

	"""
	#module = module.title() sont capitalize!
	if subroot:
		heading = title_line(subroot, '=')#+'.'+module
	else:
		heading = title_line(module, '=')
	#heading += 'Documentation for %s %s documentation.\n\n' % (module, kind)
	#heading += '%s documentation.\n\n' % module
	return heading

def text_sub(module, kind='Module'):
	"""Create the module subtitle"""
	#sub = title_line('The :mod:`%s` %s' % (module, kind), '-')
	sub = title_line(module, '-')#+' ('+kind+')', '-')
	return sub

def title_line(title, char):
	""" Underline the title with the character pass, with the right length."""
	return '%s\n%s\n\n' % (title, len(title) * char)


def check_for_code(module):
	"""
	Check if there's at least one class or one function in the module.
	"""
	fd = open(module, 'r')
	for line in fd:
		if line.startswith('def ') or line.startswith('class '):
			fd.close()
			return True
	fd.close()
	return False

def writeFile(pth, text, opts):
	dirPath = os.path.dirname(pth)
	if not os.path.exists(dirPath):
		os.mkdir(dirPath)
	if not opts.dryrun:
		fd = open(pth, 'w')
		fd.write(text)
		fd.close()


##def format_excludes(path, excludes):
##	"""
##	Format the excluded directory list.
##	(verify that the path is not from the root of the volume or the root of the
##	package)
##	"""
##	f_excludes = []
##	for exclude in excludes:
##		if not os.path.isabs(exclude) and exclude[:len(path)] != path:
##			exclude = os.path.join(path, exclude)
##		# remove trailing slash
##		f_excludes.append(exclude.rstrip(os.path.sep))
##	return f_excludes

def exclude(root, excludes=None):
	"""
	Check if the directory is in the exclude list. or begins with . or _
	"""
	if '/_' in root or '/.' in root:
		return True

	excludes = excludes and excludes or []
	excludes += [ '_test', 'gui/browser/browserExtras', '_kill_pyc',
	              '/browser/menuBar_toolBar', '/browser/resources', 'lib/pycallgraph']
	for x in excludes:
		if x in root:
			return True

##	for exclude in excludes:
##		if root.endswith('/'+exclude):#[:len(exclude)] == exclude:
##			return True
##		if '/%s/' % exclude in root:
##			return True

	return False

def excludeDir(root, excludes=None):
	"""
	Check if the directory is in the exclude list. or begins with . or _
	"""
	if '/_' in root or '/.' in root:
		return True

	excludes = excludes and excludes or []
	excludes += ['project_overrides', 'unittest', 'decrepated',  '/ui', '/qt_ui/']
	for x in excludes:
		if x in root:
			return True

	return False


	# skip .svn, .git etc
	# todo: do we always wanna skip folders starting with _
	#currDir = os.path.basename(root)

##def check_py_file(files):
##	"""
##	Return a list with only the python scripts (remove all other files).
##	"""
##	py_files = [fich for fich in files if os.path.splitext(fich)[1] == '.py']
##	return py_files


def main():
	"""
	Parse and check the command line arguments
	"""
	parser = optparse.OptionParser(usage="""usage: %prog [options] <package path> [exclude paths, ...]

Note: By default this script will not overwrite already created files.""")
	parser.add_option("-n", "--doc-header", action="store", dest="header", help="Documentation Header (default=Project)", default="Project")
	parser.add_option("-d", "--dest-dir", action="store", dest="destdir", help="Output destination directory", default="")
	parser.add_option("-s", "--suffix", action="store", dest="suffix", help="module suffix (default=txt)", default="txt")
	parser.add_option("-m", "--maxdepth", action="store", dest="maxdepth", help="Maximum depth of submodules to show in the TOC (default=4)", type="int", default=4)
	parser.add_option("-r", "--dry-run", action="store_true", dest="dryrun", help="Run the script without creating the files")
	parser.add_option("-f", "--force", action="store_true", dest="force", help="Overwrite all the files")
	parser.add_option("-t", "--no-toc", action="store_true", dest="notoc", help="Don't create the table of content file")
	(opts, args) = parser.parse_args()
	if len(args) < 1:
		parser.error("package path is required.")
	else:
		if os.path.isdir(args[0]):
			# check if the output destination is a valid directory
			if opts.destdir and os.path.isdir(opts.destdir):
				# if there's some exclude arguments, build the list of excludes
				excludes = args[1:]
				print 'recurse_tree('+str(args[0])+', ',str(excludes)+',',str(opts)+')'
				recurse_tree(args[0], excludes, opts)
			else:
				print '%s is not a valid output destination directory.' % opts.destdir
		else:
			print '%s is not a valid directory.' % args


if __name__ == '__main__':
	import qshot
	from qshot.lib.dicts import sdict
	destdir = os.path.dirname(__file__)+'/individual_modules'
	if not os.path.exists(destdir):
		os.mkdir(destdir)

	#for pth in [qshotINCLUDE:
	recurse_tree(qshot.ROOT_PACKAGE, [],
                 sdict(
                     dryrun = None,
                     suffix = 'rst',
                     destdir = destdir,
                     header = 'Qshot',
                     maxdepth = 1,
                     force = None,
                     notoc = None),	             
	             [('qshot/api', 'qshot.api'),
	              ('qshot/apps/schedule', 'qshot.apps.schedule'),
	              ('qshot/lib', 'qshot.lib'),
	              ('qshot/lib/qpath', 'qshot.qpath'),
	              ('qshot/programs/dragon', 'qshot.programs.dragon'),
	              ('qshot/programs/maya', 'qshot.programs.maya'),
	              ('qshot/programs/rv', 'qshot.programs.rv'),
	              ('qshot/programs/subversion', 'qshot.programs.subversion'),
	              ('qshot/sql', 'qshot.sql')
		])

	recurse_tree(r'C:\qvisten_pipeline\qrender', [],
                 sdict(
                     dryrun = None,
                     suffix = 'rst',
                     destdir = destdir,
                     header = 'QRender',
                     maxdepth = 1,
                     force = None,
                     notoc = None),
	             [('qrender', 'qrender'),
	              ('qrender.submit', 'qrender.submit')])

	recurse_tree(r'C:\qvisten_pipeline\qload\qload', [],
                 sdict(
                     dryrun = None,
                     suffix = 'rst',
                     destdir = destdir,
                     header = 'QLoad',
                     maxdepth = 1,
                     force = None,
                     notoc = None),
	             [('qload', 'qLoad')])

	recurse_tree(r'S:\pipeline\qscripts\qScripts_beta\qscripts\apps\maya', [],
                 sdict(
                     dryrun = None,
                     suffix = 'rst',
                     destdir = destdir,
                     header = 'Qscripts Maya',
                     maxdepth = 2,
                     force = None,
                     notoc = None),
	             [('qscripts.maya', 'qscripts.maya')])