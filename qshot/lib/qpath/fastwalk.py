"""
https://gist.github.com/benhoyt/4044946

Speed up os.walk() significantly by using file attributes that
FindFirst/Next give us instead of doing an extra stat(). Can also do the same
thing with opendir/readdir on Linux.

This is doubly useful when the user (caller of os.walk) is doing *another*
stat() to get say the file sizes.

On my tests (Windows 64-bit) our walk() is about 5x as fast as os.walk() for
large directory trees, and 9x as fast if you're doing the file size thing.
Note that these timings are "once it's in the cache", not first-time timings.

Other advantages to using FindFirst/Next:

* You can write a version of listdir() which yield results rather than getting
  all filenames at once -- better for "streaming" large directories.

* You can use its built-in wildcard matching (globbing), which is presumably
  faster than getting all filenames and calling fnmatch on the result. (This one
  you couldn't do with opendir/readdir.)

This isn't just me who noticed these were issues. See also:

http://stackoverflow.com/questions/2485719/very-quickly-getting-total-size-of-folder
http://stackoverflow.com/questions/4403598/list-files-in-a-folder-as-a-stream-to-begin-process-immediately
http://bugs.python.org/issue15200 -- Titled "Faster os.walk", but actually unrelated



Windows Explorer almost certainly uses FindFirstFile/FindNextFile to both
traverse the directory structure and collect size information (through
lpFindFileData) in one pass, making what is essentially a single system call
per file.

Python is unfortunately not your friend in this case. Thus,

os.walk first calls os.listdir (which internally calls FindFirstFile/FindNextFile)

any additional system calls made from this point onward can only make you
slower than Windows Explorer

os.walk then calls isdir for each file returned by os.listdir (which
internally calls GetFileAttributesEx -- or, prior to Win2k, a
GetFileAttributes+FindFirstFile combo) to redetermine whether to recurse or not

os.walk and os.listdir will perform additional memory allocation, string and
array operations etc. to fill out their return value

you then call getsize for each file returned by os.walk (which again calls
GetFileAttributesEx)

That is 3x more system calls per file than Windows Explorer, plus memory
allocation and manipulation overhead.

You can either use Anurag's solution, or try to call
FindFirstFile/FindNextFile directly and recursively (which should be
comparable to the performance of a cygwin or other win32 port du -s
some_directory.)

Refer to os.py for the implementation of os.walk, posixmodule.c for the
implementation of listdir and win32_stat (invoked by both isdir and getsize.)

Note that Python's os.walk is suboptimal on all platforms (Windows and
*nices), up to and including Python3.1. On both Windows and *nices os.walk
could achieve traversal in a single pass without calling isdir since both
FindFirst/FindNext (Windows) and opendir/readdir (*nix) already return file
type via lpFindFileData->dwFileAttributes (Windows) and dirent::d_type
(*nix).

UPDATE note that, counterintuitively perhaps, on most modern configurations
(e.g. Win7 and NTFS, and even some SMB implementations) GetFileAttributesEx
is twice as slow as FindFirstFile of a single file (possibly even slower than
iterating over a directory with FindNextFile.)


"""
from __future__ import print_function, absolute_import, division

#from qshot import Path
#from qshot.lib.qpath.fastwalk import fastwalk
#gitdirs = []
#for rootdir, subdirs, files in fastwalk(Path(__file__).parent):
#	if rootdir.endswith('.git'):
#		gitdirs.append(rootdir)
#print '\n'.join(gitdirs)


# DIRSIZE
# http://stackoverflow.com/questions/2485719/very-quickly-getting-total-size-of-folder
#
# import win32com.client as com
#
# folderPath = r"D:\Software\Downloads"
# fso = com.Dispatch("Scripting.FileSystemObject")
# folder = fso.GetFolder(folderPath)
# MB=1024*1024.0
# print  "%.2f MB"%(folder.Size/MB)

import ctypes
import os
import stat
import time

if os.name == 'nt':
    from ctypes import wintypes

    INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value
    ERROR_FILE_NOT_FOUND = 2
    ERROR_NO_MORE_FILES = 18
    FILE_ATTRIBUTE_DIRECTORY = 16
    FILE_ATTRIBUTE_READONLY = 1
    SECONDS_BETWEEN_EPOCHS = 11644473600  # seconds between 1601-01-01 and 1970-01-01

    kernel32 = ctypes.windll.kernel32

    _FindFirstFile = kernel32.FindFirstFileW
    _FindFirstFile.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(wintypes.WIN32_FIND_DATAW)]
    _FindFirstFile.restype = wintypes.HANDLE

    _FindNextFile = kernel32.FindNextFileW
    _FindNextFile.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.WIN32_FIND_DATAW)]
    _FindNextFile.restype = wintypes.BOOL

    _FindClose = kernel32.FindClose
    _FindClose.argtypes = [wintypes.HANDLE]
    _FindClose.restype = wintypes.BOOL

    def _attributes_to_mode(attributes):
        """Convert Win32 dwFileAttributes to st_mode. Taken from CPython's
        Modules/posixmodule.c.
        """
        mode = 0
        if attributes & FILE_ATTRIBUTE_DIRECTORY:
            mode |= stat.S_IFDIR | 0111
        else:
            mode |= stat.S_IFREG
        if attributes & FILE_ATTRIBUTE_READONLY:
            mode |= 0444
        else:
            mode |= 0666
        return mode

    def _filetime_to_time(filetime):
        total = filetime.dwHighDateTime << 32 | filetime.dwLowDateTime
        return total / 10000000.0 - SECONDS_BETWEEN_EPOCHS

    def _find_data_to_stat(data):
        st_mode = _attributes_to_mode(data.dwFileAttributes)
        st_ino = 0
        st_dev = 0
        st_nlink = 0
        st_uid = 0
        st_gid = 0
        st_size = data.nFileSizeHigh << 32 | data.nFileSizeLow
        st_atime = _filetime_to_time(data.ftLastAccessTime)
        st_mtime = _filetime_to_time(data.ftLastWriteTime)
        st_ctime = _filetime_to_time(data.ftCreationTime)
        st = os.stat_result((st_mode, st_ino, st_dev, st_nlink, st_uid, st_gid,
                             st_size, st_atime, st_mtime, st_ctime))
        return st

    def listdir_stat(dirname='.', glob=None):
        dirname = os.path.abspath(dirname)
        filename = os.path.join(dirname, glob or '*')

        data = wintypes.WIN32_FIND_DATAW()
        data_p = ctypes.byref(data)
        handle = _FindFirstFile(filename, data_p)
        if handle == INVALID_HANDLE_VALUE:
            error = ctypes.GetLastError()
            if error == ERROR_FILE_NOT_FOUND:
                return
            raise ctypes.WinError()

        try:
            while True:
                if data.cFileName not in ('.', '..'):
                    st = _find_data_to_stat(data)
                    yield (data.cFileName, st)
                success = _FindNextFile(handle, data_p)
                if not success:
                    error = ctypes.GetLastError()
                    if error == ERROR_NO_MORE_FILES:
                        break
                    raise ctypes.WinError()
        finally:
            if not _FindClose(handle):
                raise ctypes.WinError()


# Linux/posix -- this is only half-tested and doesn't work at the moment, but
# leaving here for future use
else:
    import ctypes
    import ctypes.util

    class DIR(ctypes.Structure):
        pass
    DIR_p = ctypes.POINTER(DIR)

    class dirent(ctypes.Structure):
        _fields_ = (
            ('d_ino', ctypes.c_long),
            ('d_off', ctypes.c_long),
            ('d_reclen', ctypes.c_ushort),
            ('d_type', ctypes.c_byte),
            ('d_name', ctypes.c_char * 256)
        )
    dirent_p = ctypes.POINTER(dirent)

    _libc = ctypes.CDLL(ctypes.util.find_library('c'))
    _opendir = _libc.opendir
    _opendir.argtypes = [ctypes.c_char_p]
    _opendir.restype = DIR_p

    _readdir = _libc.readdir
    _readdir.argtypes = [DIR_p]
    _readdir.restype = dirent_p

    _closedir = _libc.closedir
    _closedir.argtypes = [DIR_p]
    _closedir.restype = ctypes.c_int

    DT_DIR = 4

    def _type_to_stat(d_type):
        if d_type == DT_DIR:
            st_mode = stat.S_IFDIR | 0111
        else:
            st_mode = stat.S_IFREG
        st = os.stat_result((st_mode, None, None, None, None, None,
                             None, None, None, None))
        return st

    def listdir_stat(dirname='.', glob=None):
        dir_p = _opendir(dirname)
        try:
            while True:
                p = _readdir(dir_p)
                if not p:
                    break
                name = p.contents.d_name
                if name not in ('.', '..'):
                    st = _type_to_stat(p.contents.d_type)
                    yield (name, st)
        finally:
            _closedir(dir_p)


def fastwalk(top, subdirs=True):
    try:
        names_stats = list(listdir_stat(top))
    except OSError:
        return

    dirs, nondirs = [], []
    for name, st in names_stats:
        if stat.S_ISDIR(st.st_mode):
            dirs.append((name, st))
        else:
            nondirs.append((name, st))

    yield top, dirs, nondirs

    if subdirs:
        for name, st in dirs:
            new_path = os.path.join(top, name)
            for x in fastwalk(new_path):
                yield x


def walk_images(rootdir):
    try:
        from . import FILETYPES_IMAGE, FILETYPES_MOVIE
    except: # bloody absolute imports
        from qpath import FILETYPES_IMAGE, FILETYPES_MOVIE
    filetypes = FILETYPES_IMAGE + FILETYPES_MOVIE
    for root, dirs, files in fastwalk(rootdir):
        whatwewant = [root+'\\'+f for f,st in files if f.split('.')[-1].lower() in filetypes]
        if whatwewant:
            yield whatwewant

if __name__=='__main__':
    time0 = time.clock()
    imseqs = []
    for imgs in walk_images(r'S:\q349.8\xsheets\xsheet_q349.8.dgn'):
        imseqs.append(imgs)
    print('found %i in %s sec' % (len(imseqs), time.clock() - time0))


if __name__ == '__main__':
    import datetime
    import sys

    size = 0
    time0 = time.clock()
    for root, dirs, files in fastwalk('.'):
        for file, st in files:
            #size += st.st_size
            pass
    elapsed1 = time.clock() - time0
    print('fastwalk %s %s' % (elapsed1, size))

    time0 = time.clock()
    size = 0
    for root, dirs, files in os.walk('.'):
        for file in files:
            #size += os.path.getsize(os.path.join(root, file))
            pass
    elapsed2 = time.clock() - time0
    print('os.walk: %s %s' % (elapsed2, size))

    print('ours was %s times faster' % (elapsed2 / elapsed1))

    print('-'*80)

    time0 = time.clock()
    for root, dirs, files in fastwalk('.'):
        print(root, dirs, files)
        for file, st in files:
            size += st.st_size
            pass
    elapsed1 = time.clock() - time0
    print('fastwalk: time/size', elapsed1, size)

    time0 = time.clock()
    size = 0
    for root, dirs, files in os.walk('.'):
        for file in files:
            size += os.path.getsize(os.path.join(root, file))
            pass
    elapsed2 = time.clock() - time0
    print('os.walk:  time/size %s %s' % (elapsed2, size))
    print('ours was %s times faster' % (elapsed2 / elapsed1))

##dir_p = isdir_stat('walktest')
##p = _readdir(dir_p)
##st = _type_to_stat(p.contents.d_type)
##_closedir(dir_p)
##stat.S_ISDIR(st.st_mode)
##
##
#####os.mkdir('walktest')
####for i in range(1000):
####    os.mkdir('walktest/aaa-%i'%i)
##import time
##time0 = time.clock()
##for i in range(1000):
##    assert os.path.isdir('walktest/aaa-%i'%i)
##print 'os', time.clock() - time0
##
##import time
##time0 = time.clock()
##for i in range(1000):
##    assert os.path.isdir('walktest/aaa-%i'%i)
##print 'os', time.clock() - time0