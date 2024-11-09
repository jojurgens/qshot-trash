"""
Here are some Python packages that generate .rst files for Sphinx
documentation with .. automodule:: links:

`Sphinx-apidoc`:
A built-in tool that comes with Sphinx, sphinx-apidoc generates .rst files
for Python modules, automatically adding .. automodule:: entries for each
module. It also handles package hierarchies and can be run as a
command-line tool.

`sphinx-autoapi`:
sphinx-autoapi is a Sphinx extension that generates .rst files by scanning
Python packages and modules. It automatically creates pages for each
module and adds .. automodule:: links, providing a flexible approach to
API documentation generation.

`Sphinx-quickstart` and `sphinx.ext.autodoc`:
Using sphinx-quickstart to set up your Sphinx project, followed by
sphinx.ext.autodoc as a Sphinx extension, can help in automating the
generation of documentation from docstrings. While autodoc doesn't
directly generate .rst files, it can be configured to include ..
automodule:: in the Sphinx documentation.

`autodocsumm`:
A Sphinx extension that works with autodoc to create summary .rst files
that include .. automodule:: entries for all modules in a package. It
helps to generate a more detailed and organized module summary for each
package.

`sphinxcontrib-napoleon`:
Though primarily aimed at supporting Google and NumPy-style docstrings,
sphinxcontrib-napoleon also helps automate the creation of .rst files with
proper .. automodule:: sections. It works alongside autodoc to generate
the necessary .rst files for Sphinx.
"""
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


#!/usr/bin/env python
# -*- coding: utf-8 -*-

from __future__ import print_function

import os
import sys
import qshot
import optparse
from typing import List, Optional, Tuple

# automodule options
OPTIONS = ['members', 'undoc-members', 'show-inheritance']

def recurse_tree(
    startDir: str,  # The base directory to begin the search.
    excludes: List[str],  # A list of paths to exclude from the search.
    opts: optparse.Values,  # Options parsed from command-line arguments.
    packages: List[Tuple[str, Optional[str]]],  # A list of tuples containing the directory and import paths of packages.
) -> None:
    """ Recursively traverse a directory tree to find Python modules and packages,
    creating corresponding ReST files for Sphinx documentation.
    Parameters:
    - startDir: The base directory to begin the search.
    - excludes: A list of paths to exclude from the search.
    - opts: Options parsed from command-line arguments.
    - packages: A list of tuples containing the directory and import paths of packages.
    """
    startDir = startDir.replace('\\','/') + '/'
    package_name = None

    # Check if the base directory is a package and retrieve its name
    if '__init__.py' in os.listdir(startDir):
        package_name = os.path.abspath(startDir).split(os.path.sep)[-1]

    toc = []
    #excludes = []
    #excludes = format_excludes(startDir, excludes)
    # dir path/import path

    for file_path, import_path in packages:
        # Walk through the directory tree, looking for .py files
        # eg `file_path`='qshot/api', `import_path`='qshot.api'
        tree = os.walk(os.path.join(startDir, file_path), False)
        for root, subs, files in tree:
            root = root.replace('\\', '/')

            if excludeDir(root):
                # Skip excluded directories
                continue

            if '/.' in root or '/_' in root:
                # Skip private directories (e.g., .svn, .git)
                continue

            # Remove hidden and private directories
            subs = [sub for sub in subs if sub[0] not in ['.', '_']]

            # Filter Python script files and exclude specified files
            py_files = [f for f in files if os.path.splitext(f)[1] == '.py' and not exclude(root + '/' + f)]

            if not py_files or not os.path.exists(os.path.join(root, '__init__.py')):
                # No Python files found or not a package (missing __init__.py)
                continue

            package_name = root.replace(startDir, '').replace('/', '.').replace('\\', '.')
            if import_path:
                package_name = import_path + package_name.split(import_path)[-1]

            toc.extend(doPackage(root, package_name, py_files, startDir, subs, opts))

        # Create the module index
        if not opts.notoc:
            write_modules_toc(toc, opts)

def doPackage(
    root: str,  # The root directory of the package.
    package_name: str,  # The name of the package.
    py_files: List[str],  # List of Python files within the package.
    startDir: str,  # The base directory for path calculations.
    subs: List[str],  # List of subdirectories within the package.
    opts: optparse.Values,  # Options parsed from command-line arguments.
) -> List[str]:
    """ Create documentation files for each package and its modules.

    Parameters:
    - root: The root directory of the package.
    - package_name: The name of the package.
    - py_files: List of Python files within the package.
    - startDir: The base directory for path calculations.
    - subs: List of subdirectories within the package.
    - opts: Options parsed from command-line arguments.

    Returns:
    - A list of module names for the table of contents (TOC).
    """
    print('doPackage', package_name, len(py_files))

    toc = []
    subroot = root[len(startDir):].lstrip(os.path.sep).replace(os.path.sep, '.')

    if root == subroot:
        pass
##                # we are at the root level so we create only modules
##                for py_file in py_files:
##                    module = os.path.splitext(py_file)[0]
##                    # add the module if it contains code
##                    if check_for_code(os.path.join(path, '%s.py' % module)):
##                        write_module_file(package_name, module, opts)
##                        toc.append(module)
    elif not subs and "__init__.py" in py_files:
        # todo: will this still walk further down? think so...
        # In a package without sub-packages
        if len(py_files) == 1:
            # check if there's code in the __init__.py file
            if check_for_code(os.path.join(root, '__init__.py')):
                write_packageFile(root, package_name, subroot, py_files, opts=opts)
                toc.append(subroot)
        else:
            write_packageFile(root, package_name, subroot, py_files, opts=opts)
            toc.append(subroot)
    elif os.path.exists(os.path.join(root, '__init__.py')):
        # We are in package with subpackage(s)
        write_packageFile(root, package_name, subroot, py_files, opts, subs)
        toc.append(subroot)
    else:
        # if recurse, go looking for subdirectories containing __init__.py
        pass

##    # write package's module files
##    for py_file in py_files:
##        if py_file=='__init__.py':
##            continue
##        module = os.path.splitext(py_file)[0]
##
##        # add the module if it contains code
##        if check_for_code(os.path.join(root, module+'.py')):
##            write_module_file(package_name, module, opts)
##            toc.append(package_name+'.'+module)
    return toc

def write_module_file(
    package: str,  # The package name.
    module: str,  # The module name.
    opts: optparse.Values,  # Options parsed from command-line arguments.
) -> None:
    """
    Build the content for a module file and write it to disk.
    Parameters:
    - package: The package name.
    - module: The module name.
    - opts: Options parsed from command-line arguments.
    """
    fname = create_file_name('modules', package + '.' + module, opts)
    if not opts.force and os.path.isfile(fname):
        pass
    else:
        print('Creating file %s (module).' % os.path.basename(fname))
        text = text_sub(module)
        text += text_directive(package, module)
        writeFile(fname, text, opts)

def write_packageFile(
    root: str,  # The root directory of the package.
    master_package: str,  # The main package name.
    subroot: str,  # The relative path of the package.
    py_files: List[str],  # List of Python files within the package.
    opts: optparse.Values,  # Options parsed from command-line arguments.
    subs: Optional[List[str]] = None,  # List of subdirectories within the package.
) -> None:
    """
    Build a documentation file for each package, containing links to its modules.::

       edl
       ===

       .. automodule:: edl.__init__
           :members:

       **Modules:**

       .. toctree::
          :maxdepth: 4

          ../modules/edl.EDL
          ../modules/edl.grid
          ../modules/edl.timecode
          ../modules/edl.util

    Parameters:
    - root: The root directory of the package.
    - master_package: The main package name.
    - subroot: The relative path of the package.
    - py_files: List of Python files within the package.
    - opts: Options parsed from command-line arguments.
    - subs: List of subdirectories within the package.
    """
    package = master_package  ## os.path.split(root)[-1].lower()
    fname = create_file_name('packages', master_package, opts)

##    pyf = []
##    for f in py_files:
##        if not exclude(root+'/'+f, []):
##            pyf.append(f)
##    py_files = pyf # todo: combine w module
##    if not py_files:
##        return

##    if not opts.force and os.path.isfile(fname):
##        print 'File already exists: %s' % os.path.basename(fname)
##        return
    print('Creating file %s (package).' % os.path.basename(fname))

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

def _write_packageFile__toc(
    root: str,  # The root directory of the package.
    py_files: List[str],  # List of Python files within the package.
    package: str  # The package name.
) -> str:
    """ Generate the table of contents (TOC) for a package's modules.

    Parameters:
    - root: The root directory of the package.
    - py_files: List of Python files within the package.
    - package: The package name.

    Returns:
    - The TOC string for the package.
    """
    lines = [
        '.. toctree::',
        '   :maxdepth: 4',
        ''
    ]
    for py_file in py_files:
        if not check_for_code(os.path.join(root, py_file)):
            continue
        moduleFile = os.path.splitext(py_file)[0]
        if moduleFile == '__init__':
            continue
        lines.append('   ../modules/%s.%s' % (package, moduleFile))
    lines.append('\n\n')
    return '\n'.join(lines)

def _write_packageFile__fullDoc(
    text: str,  # The initial text content.
    py_files: List[str],  # List of Python files within the package.
    root: str,  # The root directory of the package.
    _subroot: str,  # The relative path of the package.
    package: str,  # The package name.
    master_package: str,  # The main package name.
) -> str:
    """ Generate the full documentation for a package's modules. Parameters:
    - text: The initial text content.
    - py_files: List of Python files within the package.
    - root: The root directory of the package.
    - _subroot: The relative path of the package.
    - package: The package name.
    - master_package: The main package name.

    Returns:
    - The complete documentation string for the package.
    """
    lines = []
    for py_file in py_files:
        if not check_for_code(os.path.join(root, py_file)):
            continue
        moduleFile = os.path.splitext(py_file)[0]
        py_path = '%s.%s' % (master_package, moduleFile)
        if moduleFile != '__init__':
            lines.append(text_sub(moduleFile, 'Module'))
            lines.append(text_directive(package, moduleFile))
            lines.append('')
    return text + '\n'.join(lines)
"""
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
            text += '   :maxdepth: 4\n\n'
            for sub in subs:
                text += '   ../modules/%s.%s\n' % (subroot.replace('/', '.'), sub)
            text += '\n'
    return text
"""

def write_modules_toc(
    modules: List[str],  # A list of module names.
    opts: optparse.Values,  # Options parsed from command-line arguments.
    name: str = 'modules'  # The name of the index file (default is 'modules').
) -> None:
    """ Create the module's index (TOC) and write all module links to `individual_modules/modules.rst`.

    Parameters:
    - modules: A list of module names.
    - opts: Options parsed from command-line arguments.
    - name: The name of the index file (default is 'modules').
    """
    fname = create_file_name('', name, opts)
    if not opts.force and os.path.exists(fname):
        return

    print("Creating module's index modules.rst.")
    text = text_heading2(opts.header, 'Modules')
    text += title_line('Modules:', '-')
    text += '.. toctree::\n'
    text += '   :maxdepth: %s\n\n' % opts.maxdepth

    modules.sort()
    for module in modules:
        # Add each module to the TOC with correct relative path
        text += '   packages/%s\n' % module.replace('.', '/')

    writeFile(fname, text, opts)


def write_modules_toc_from_directory(
    directory: str,  # The directory to scan for `.rst` files.
    opts: optparse.Values,  # Options parsed from command-line arguments.
    name: str = 'modules'  # The name of the index file (default is 'modules').
) -> None:
    """ Create the module's index (TOC) by scanning `directory` for `.rst` files
    and write all found module links to `individual_modules/modules.rst`.

    Parameters:
    - directory: The directory to scan for `.rst` files.
    - opts: Options parsed from command-line arguments.
    - name: The name of the index file (default is 'modules').
    """
    fname = create_file_name('', name, opts)
    if not opts.force and os.path.exists(fname):
        return

    print("Creating module's index modules.rst.")
    text = text_heading2(opts.header, 'Modules')
    text += title_line('Modules:', '-')
    text += '.. toctree::\n'
    text += '   :maxdepth: %s\n\n4' #% opts.maxdepth

    # Find all `.rst` files within the specified directory
    import glob
    rst_files = glob.glob(os.path.join(directory, '**', '*.rst'), recursive=True)
    rst_files.sort()

    for rst_file in rst_files:
        # Remove base directory and extension to create the correct relative path
        relative_path = os.path.relpath(rst_file, directory)
        module_path = os.path.splitext(relative_path)[0].replace(os.path.sep, '/')

        # Add each `.rst` file to the TOC
        text += f'   {module_path}\n'

    writeFile(fname, text, opts)

def create_file_name(
    what: str,  # The type of file (e.g., 'modules' or 'packages').
    base: str,  # The base name of the file.
    opts: optparse.Values,  # Options parsed from command-line arguments.
) -> str:
    """ Create a file name for the documentation output.

    Parameters:
    - what: The type of file (e.g., 'modules' or 'packages').
    - base: The base name of the file.
    - opts: Options parsed from command-line arguments.

    Returns:
    - The full path for the generated file.
    """
    return os.path.join(opts.destdir, what, "%s.%s" % (base, opts.suffix))

def text_directive(
    package: str,  # The package name.
    module: str,  # The module name.
) -> str:
    """ Create the Sphinx automodule directive with appropriate options.

    Parameters:
    - package: The package name.
    - module: The module name.

    Returns:
    - The automodule directive string.
    """
    if package:
        directive = '.. automodule:: %s.%s\n' % (package, module)
    else:
        directive = '.. automodule:: %s\n' % module
    for option in OPTIONS:
        directive += '    :%s:\n' % option
    return directive

def text_heading(
    module: str,  # The module name.
    kind: str = 'Module'  # The kind of entity being documented (default is 'Module').
) -> str:
    """ Create a page heading for the documentation.

    Parameters:
    - module: The module name.
    - kind: The kind of entity being documented (default is 'Module').

    Returns:
    - The formatted heading string.
    """
    module = module.title()
    heading = title_line(module + ' Documentation', '=')
    heading += '%s documentation.\n\n' % module
    return heading

def text_heading2(
    subroot: str,  # The base package name.
    module: str,  # The module name.
    kind: str = 'Module'  # The kind of entity being documented (default is 'Module').
) -> str:
    """ Create a secondary page heading. Returns the formatted heading string.

    Parameters:
    - subroot: The base package name.
    - module: The module name.
    - kind: The kind of entity being documented (default is 'Module').

    Returns:
    - The formatted heading string.
    """
    if subroot:
        heading = title_line(subroot, '=')
    else:
        heading = title_line(module, '=')
    #heading += 'Documentation for %s %s documentation.\n\n' % (module, kind)
    #heading += '%s documentation.\n\n' % module
    return heading

def text_sub(
    module: str,  # The module name.
    kind: str = 'Module'  # The kind of entity being documented (default is 'Module').
) -> str:
    """
    Create a subtitle for a module in the documentation.

    Parameters:
    - module: The module name.
    - kind: The kind of entity being documented (default is 'Module').

    Returns:
    - The formatted subtitle string.
    """
    sub = title_line(module, '-')
    return sub

def title_line(
    title: str,  # The title to be underlined.
    char: str  # The character used for underlining.
) -> str:
    """ Underline a title with a character of appropriate length.

    Parameters:
    - title: The title to be underlined.
    - char: The character used for underlining.

    Returns:
    - The formatted title string.
    """
    return '%s\n%s\n\n' % (title, len(title) * char)

def check_for_code(module: str) -> bool:
    """ Check if a module contains at least one function or class.

    Parameters:
    - module: The module file path.

    Returns:
    - True if the module contains code, otherwise False.
    """
    try:
        with open(module, 'r') as fd:
            for line in fd:
                if line.startswith('def ') or line.startswith('class '):
                    return True
    except:
        print('Error reading '+module)
    return False

def writeFile(
    pth: str,  # The path to the file.
    text: str,  # The content to write.
    opts: optparse.Values  # Options parsed from command-line arguments.
) -> None:
    """ Write content to a file.

    Parameters:
    - pth: The file path where content will be written.
    - text: The content to write.
    - opts: Options parsed from command-line arguments.
    """
    dirPath = os.path.dirname(pth)
    if not os.path.exists(dirPath):
        os.mkdir(dirPath)
    if not opts.dryrun:
        with open(pth, 'w') as fd:
            fd.write(text)


##def format_excludes(path, excludes):
##    """
##    Format the excluded directory list.
##    (verify that the path is not from the root of the volume or the root of the
##    package)
##    """
##    f_excludes = []
##    for exclude in excludes:
##        if not os.path.isabs(exclude) and exclude[:len(path)] != path:
##            exclude = os.path.join(path, exclude)
##        # remove trailing slash
##        f_excludes.append(exclude.rstrip(os.path.sep))
##    return f_excludes
def exclude(
    root: str,  # The directory path to check.
    excludes: Optional[List[str]] = None  # Additional paths to exclude.
) -> bool:
    """ Check if a directory should be excluded from the search.

    Parameters:
    - root: The directory path.
    - excludes: A list of paths to exclude.

    Returns:
    - True if the directory should be excluded, otherwise False.
    """
    if '/_' in root or '/.' in root:
        return True

    excludes = excludes or []
    excludes += ['_test', 'gui/browser/browserExtras', '_kill_pyc',
                 '/browser/menuBar_toolBar', '/browser/resources', 'lib/pycallgraph']
    for x in excludes:
        if x in root:
            return True

##    for exclude in excludes:
##        if root.endswith('/'+exclude):#[:len(exclude)] == exclude:
##            return True
##        if '/%s/' % exclude in root:
##            return True
    return False

def excludeDir(
    root: str,  # The directory path to check.
    excludes: Optional[List[str]] = None  # Additional paths to exclude.
) -> bool:
    """ Check if a directory should be excluded from the search.

    Parameters:
    - root: The directory path.
    - excludes: A list of paths to exclude.

    Returns:
    - True if the directory should be excluded, otherwise False.
    """
    if '/_' in root or '/.' in root:
        return True

    excludes = excludes or []
    excludes += ['project_overrides', 'unittest', 'decrepated', '/ui', '/qt_ui/']
    for x in excludes:
        if x in root:
            return True

    return False

def main():
    """ Parse and check the command line arguments"""
    parser = optparse.OptionParser(usage=""" usage: %prog [options] <package path> [exclude paths, ...]

Note: By default this script will not overwrite already created files.""" )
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
                print( 'recurse_tree('+str(args[0])+', ',str(excludes)+',',str(opts)+')')
                recurse_tree(args[0], excludes, opts)
            else:
                print( '%s is not a valid output destination directory.' % opts.destdir)
        else:
            print( '%s is not a valid directory.' % args)


if __name__ == '__main__':
    import qshot
    from qshot.lib.dicts import sdict
    destdir = os.path.dirname(__file__)+'/individual_modules'

    write_modules_toc_from_directory(
        destdir,
        sdict(
                dryrun = None,
                suffix = 'rst',
                destdir = destdir,
                header = 'Qshot',
                maxdepth = 1,
                force = True,
                notoc = None
            )
       )

    if not os.path.exists(destdir):
        os.mkdir(destdir)

##    recurse_tree(
##        startDir = qshot.PACKAGE_ROOT,
##        excludes = [],
##        opts = sdict(
##            dryrun = None,
##            suffix = 'rst',
##            destdir = destdir,
##            header = 'Qshot',
##            maxdepth = 4,
##            force = True,
##            notoc = None
##        ),
##        packages = [
##            ('qshot', 'qshot'),
##            ('packages/qload_beta', 'qload'),
##        #    ('qshot/apps/export_versions_to_mov', 'qshot.apps.export_versions_to_mov'),
##        #    ('qshot/apps/qclock', 'qshot.apps.qclock'),
##        #    ('qshot/apps/scan_versions', 'qshot.apps.scan_versions'),
##        #    #('qshot/apps/export_shots_to_mov', 'qshot.apps.export_shots_to_mov'),
##        #    #('qshot/apps/ms_project_sync', 'qshot.apps.ms_project_sync'),
##        #    #('qshot/apps/published', 'QLoad'),
##        #    #('taskstatus', 'qload'),
##        #    ('qshot/filesys', 'qshot.filesys'),
##        #    ('qshot/lib', 'qshot.lib'),
##        #    ('qshot/qgrid2', 'qshot.qgrid2'),
##        #    ('qshot/qt', 'qshot.qt'),
##        #    ('qshot/apps/sm', 'qshot.apps.sm'),
##        #    ('qshot/lib/qpath', 'qshot.qpath'),
##        #    ('qshot/sql', 'qshot.sql')
##        ]
##    )
##
####    recurse_tree(qshot.PACKAGE_ROOT, [],
####                 sdict(
####                     dryrun = None,
####                     suffix = 'rst',
####                     destdir = destdir,
####                     header = 'Qshot',
####                     maxdepth = 5,
####                     force = None,
####                     notoc = None),
####                 [('qshot/entities', 'qshot.entities'),
####                  ('qshot/gui', 'qshot.gui')
####        ])