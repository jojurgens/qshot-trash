QPath
*************************************************

An object representing a filesystem path.

.. contents::
    :local:

``qpath`` is an object-oriented front end to the file/directory functions scattered throughout several Python library modules.

``qpath`` is based on the popular ``path`` module by Jason Orendorff (with stiff from other, similar packages thrown in).

A ``qpath.Path`` object is a unicode instance that can be passed to any function that takes a file path string, such as ``os.path``. This means that it can be treated as a unicode string AND as a full Python object at the same time.

Using ``qpath`` often makes for much more readable - and therefore maintainable -code than ``os.path``. For example...::

  if imgpath.ext == 'jpg':
      jpegdecode(imgpath)

Is better than: ::

  if os.path.splitexit(imgpath)[1] == 'jpg':
      jpegdecode(imgpath)


instead of ``os.path``

.. Note:: An object oriented approach to file system paths - such as ``qpath`` and Orendorff's ``path`` was proposed as part of Python's standard library, but was rejected. See **PEP355** for more: http://www.python.org/dev/peps/pep-0355/. Parts of this document has been taken from the PEP355 proposal.


Examples
---------------------------------

A path object behaves just like a unicode string: ::


   >>> import os
   >>> from qpath import Path
   >>> print Path('c:/unittest/example/file1.txt')
   u'c:/unittest/example/file.txt'
   >>> Path('c:/unittest/') + 'example/file2.txt'
   Path(u'c:/unittest/example/file.txt')

But it is also a Python object with dozens of methods: ::

   >>> Path('c:/unittest/').files()
   [Path(u'c:/unittest/example/file1.txt'), Path(u'c:/unittest/example/file1.txt')]

A lot of methods are identical, or close to, the equivalent ``os.path`` function.

   >>> p = Path('c:/unittest/example/file.txt')
   >>> os.path.dirname(p)
   u'c:/unittest/example'
   >>> Path('c:/unittest/example').parent
   u'c:/unittest/example'
   ...
   >>> os.path.normpath('c:\\/\\\unittest//)
   u'file.txt'
   ...
   >>> import os
   >>> os.path.normpath(r'c:\\/\\\unittest//')
   'c:\\unittest'
   >>> Path(r'c:\\/\\\unittest//').normpath()
   Path(u'c:/unittest')


All methods returns the path object itself, or a new path object, so method chaining is possible. For example, you can write a ridiculously long command such as this: ::

  >>> p = Path('c', 'unittest').mkdir().mkfile('happyFile.txt', overwrite=True).write('abc')
  >>> p
  Path(u'c/unittest/happyFile.txt')
  >>> p.read()
  u'abc'
  >>> p.isfile()
  True

Unicode
--------

We try to support unicode characters as much as possible. ::

  >>> Path(u'C:/unittest/ešcržýáíéæøå').mkdir()
  Path(u'C:/unittest/e\u0161cr\u017e\xfd\xe1\xed\xe9\xe6\xf8\xe5')
  >>> Path(u'C:/unittest/ešcržýáíéæøå').exists()
  True

You may get errors when trying to print weird characters, though. We'll fix that in the future. ::

  >>> p
  Path(u'C:/unittest/e\u0161cr\u017e\xfd\xe1\xed\xe9\xe6\xf8\xe5')


Rationale
---------------------

Dealing with filesystem paths is a common task in any programming
language, and very common in a high-level language like Python.
Good support for this task is needed, because:

    - Almost every program uses paths to access files.  It makes sense
      that a task, that is so often performed, should be as intuitive
      and as easy to perform as possible.

    - It makes Python an even better replacement language for
      over-complicated shell scripts.

Currently, Python has a large number of different functions
scattered over half a dozen modules for handling paths.  This
makes it hard for newbies and experienced developers to to choose
the right method.

    The ``qpath.Path`` class provides the following enhancements over the current common practice:

    - One "unified" object provides all functionality from previous functions.

    - Subclassability - the qpath object can be extended to support paths other than filesystem paths.  The programmer does not need to learn a new API, but can reuse his or her knowledge of qpath to deal with the extended class.

    - With all related functionality in one place, the right approach is easier to learn as one does not have to hunt through many different modules for the right functions.

    - Python is an object oriented language.  Just like files, datetimes and sockets are objects so are paths, they are not merely strings to be passed to functions.  qpath objects is inherently a pythonic idea.

    - qpath takes advantage of properties.  Properties make for more readable code. ::



Design
-------------

    The following points summarize the design:

    - ``qpath`` extends from unicode (on Windows) or string, so all code which expects string pathnames need not be modified and no existing code will break.

    - A ``qpath`` object can be created either by using the classmethod ``qpath.cwd``, by instantiating the class with a string representing a path or by using the default constructor which is equivalent to ``qpath`` (".").

    - ``qpath`` provides common pathname manipulation, pattern expansion, pattern matching and other high-level file operations including copying.  Basically ``qpath`` provides everything path-related except the manipulation of file contents, for which file objects are better suited.

    - Platform incompatibilities are dealt with by not instantiating system specific methods.

    - TODO: Platform specific incompatibilities can be overridden by specifying which platform to use, so one can work with Windows paths while on Linux, and vice versa.


Jason Orendorff path
--------------------------
``qpath`` is based on the popular ``path`` module by Jason Orendorff, with some stuff from ``unipath`` by Mike Orr - as well as a few other packages - thrown in as well.

``qpath`` has a lot more to offer than Orendorff's ``path.py``.

  * Better support for method chaining - returned values are always ``Path`` objects.
  * More robust metods for - among other things - walking directories, reading and writing files, moving and copying files, and handling file creation and modification dates.
  * Fairly extensive unit tests.
  * Support for handling sequences of numbered files (such as renders from 3d production software).
  * Get file creation/modified date as ``str`` or ``datetime``.
  * Otional subclass implementations for handling different file types - for example video or image files, and files from Maya and Nuke.




qpath vs os.path
---------------------

  ===================================  =============================================================================================
  :meth:`~qshot.Path.str`              Property. Returns path as unicode string.
  :meth:`~qshot.Path.str`              Property. Returns path as unicode string.
  :meth:`~qshot.Path.chdir`            Hmmm...
  :meth:`~qshot.Path.mkdir`            Creates a directory, including missing parent folders.
  :meth:`~qshot.Path.mkfile`           Creates a file, including missing parent folders.
  :meth:`~qshot.Path.remove`           Remove a file.
  :meth:`~qshot.Path.rmdir`            Remove a directory, including its subfolders. Too much magic.
  :meth:`~qshot.Path.guessType`        Tries to guess if Path is a file or folder, without checking on disc.
  :meth:`~qshot.Path.older`            Compares last save date of two files. ``True`` if self is older.
  :meth:`~qshot.Path.newer`            Compares last save date of two files. ``True`` if self is newer.
  :meth:`~qshot.Path.same`             Compares two files. Can compare by date, size and/or content.
  :meth:`~qshot.Path.created`          Returns creation time of the file as a TimeFloat object.
  :meth:`~qshot.Path.accessed`         Returns last access time time of the file as a TimeFloat object.
  :meth:`~qshot.Path.modified`         Returns last modified time of the file as a TimeFloat object.
  :meth:`~qshot.Path.set_time`         Sets file's creation, modified and/or accessed dates.
  :meth:`~qshot.Path.shortcut`         Windows: Create a shortcut. Requires PyWin32.
  :meth:`~qshot.Path.zip`              Zip given list of files to zip archive using ``self`` as zip file path.
  :meth:`~qshot.Path.copy`             Copy a file. Same as shutil.copy2, but has different options when target exists.
  :meth:`~qshot.Path.append_random`    List files in a directory and its subdirectories.
  :meth:`~qshot.Path.append_date`      Appends date to file name.
  :meth:`~qshot.Path.suffix`           Return lowercase file extension without dot.
  :meth:`~qshot.Path.replace`          Replace first string with second in path. Returns a new path object.
  :meth:`~qshot.Path.slash`            Returns file size formatted as ``14kb``, ``2mb``, etc.
  :meth:`~qshot.Path.splitnum`         Splits a path by path, file number, extension.
  :meth:`~qshot.Path.open`             Open file for read or write. Creates the file if it doesnt exist.
  :meth:`~qshot.Path.read`             Returns file contents, including pickles.
  ===================================  =============================================================================================

**Decrepated Orendorrf/os methods**

Incomplete list.

    ==================      ===================================================================================
    ``getcwd``              Return the current working directory as a path object.
    ``atime``               Last access time of the file.
    ``getatime``            Last access time of the file.
    ``ctime``               Creation time of the file.
    ``getctime``            Creation time of the file.
    ``getmtime``            Last modification time of a file.
    ``mtime``               Last modification time of a file.
    ``getsize``             Return the size of a file, reported by os.stat()
    ``splitdrive``          Return the size of a file, reported by os.stat()
    ``chmod``               os.chmod
    ``joinpath``            Join two or more path components, adding a separator character if needed.
    ``dirname``
    ``basename``            Returns the final component of a pathname
    ``splitext``            Returns the final component of a pathname
    ==================      ===================================================================================



**Orendorff path:**
  ================================   ====================    =======================================================================================================

  :meth:`~qshot.Path.__add__`                                 Adding a path and a string yields a path.
  :meth:`~qshot.Path.__div__`                                 Join two path components, adding a separator character if needed.
  :meth:`~qshot.Path.abspath`         os.path.abspath         Return the absolute version of a path.
  :meth:`~qshot.Path.access`          os.access               True if current user has access to this path.

  :meth:`~qshot.Path.dirname`
  :meth:`~qshot.Path.drive`                                   Property. The drive specifier, for example 'C:'.
  :meth:`~qshot.Path.exists`                                  Test whether a path exists
  :meth:`~qshot.Path.expand`                                  Clean up a filename by calling expandvars, expanduser, and normpath on it.
  :meth:`~qshot.Path.expanduser`      os.path.expanduser
  :meth:`~qshot.Path.expandvars`
  :meth:`~qshot.Path.ext`                                     Property. The file extension, for example '.py'.
  :meth:`~qshot.Path.get_owner`                               Return the name of the owner of this file or directory.
  :meth:`~qshot.Path.getcwd`                                  Return the current working directory as a path object.
  :meth:`~qshot.Path.glob`                                    Return a list of path objects that match the pattern.
  :meth:`~qshot.Path.isabs`                                   Test whether a path is absolute
  :meth:`~qshot.Path.isdir`
  :meth:`~qshot.Path.isfile`                                  Test whether a path is a regular file
  :meth:`~qshot.Path.islink`                                  Test for symbolic link. On WindowsNT/95 always returns false
  :meth:`~qshot.Path.ismount`                                 Test whether a path is a mount point (defined as root of drive)
  :meth:`~qshot.Path.lstat`                                   Like path.stat(), but do not follow symbolic links.
  :meth:`~qshot.Path.makedirs`
  :meth:`~qshot.Path.name`                                    Property. The name of this file or directory without the full path. `
  :meth:`~qshot.Path.stem`                                    Property. The same as path.name, but with one file extension stripped off.
  :meth:`~qshot.Path.normcase`        os_path.normcase        Makes all characters lowercase and all slashes into backslashes.
  :meth:`~qshot.Path.normpath`
  :meth:`~qshot.Path.owner`                                   Property. Name of the owner of this file or directory.
  :meth:`~qshot.Path.parent`                                  Property. This path's parent directory, as a new path object. `
  :meth:`~qshot.Path.realpath`
  :meth:`~qshot.Path.relpath`                                 Return this path as a relative path, from the current working directory.
  :meth:`~qshot.Path.relpathto`                               Return a relative path from self to dest.
  :meth:`~qshot.Path.removedirs`
  :meth:`~qshot.Path.rename`                                  Renames file. Result is put in working dir.
  :meth:`~qshot.Path.renames`
  :meth:`~qshot.Path.rmdir`
  :meth:`~qshot.Path.size`                                    Property. Size of the file, in bytes.
  :meth:`~qshot.Path.splitall`                                Return a list of the path components in this path.
  :meth:`~qshot.Path.splitdrive`                              Return (p.drive, <the rest of p>).
  :meth:`~qshot.Path.splitext`                                Split the filename extension from this path and return the two parts.
  :meth:`~qshot.Path.splitpath`                               Return (p.parent, p.name).
  :meth:`~qshot.Path.splitunc`
  :meth:`~qshot.Path.startfile`
  :meth:`~qshot.Path.stat`                                    Perform a stat() system call on this path.
  :meth:`~qshot.Path.stripext`                                Remove one file extension from the path.
  :meth:`~qshot.Path.touch`                                   Set the access/modified times of this file to the current time.
  :meth:`~qshot.Path.uncshare`                                Property. The UNC mount point for this path.
  :meth:`~qshot.Path.unlink`
  :meth:`~qshot.Path.utime`                                   Set the access and modified times of this file.
  ================================   ====================    =======================================================================================================

:mod:`~qpath_read_write` (Read/write operations):

  ================================   ==========================================================================
  :meth:`~qshot.Path.lines`          Open this file, read all lines, return them in a list.
  :meth:`~qshot.Path.open`           Open this file.  Return a file object.
  :meth:`~qshot.Path.text`           Open this file, read it in, return the content as a string.
  :meth:`~qshot.Path.write_lines`    Write the given lines of text to this file.
  :meth:`~qshot.Path.write_text`     Write the given text to this file.
  :meth:`~qshot.Path.read_md5`       Calculate the md5 hash for this file.
  ================================   ==========================================================================

:mod:`~qpath_walk_list` (List/walk operations):

  ==============================   ==========================================================================
  :meth:`~qshot.Path.dirs`         List of this directory's subdirectories.
  :meth:`~qshot.Path.files`        List of the files in this directory.
  :meth:`~qshot.Path.listdir`      List of items in this directory.
  :meth:`~qshot.Path.walk`         iterator over files and subdirs, recursively.
  :meth:`~qshot.Path.walkdirs`     iterator over subdirs, recursively.`
  :meth:`~qshot.Path.walkfiles`    iterator over files in D, recursively.
  =============================    ==========================================================================

