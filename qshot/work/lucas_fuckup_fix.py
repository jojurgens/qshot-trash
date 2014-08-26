from qshot import Path
from qshot.lib.image import convert

def fix_giga_textures(rootdir, overwrite=False):
	piss = Path(rootdir)
	for f in piss.walk(['*.exr', '*.tif','*.tiff']):
		dest = f.replace('/texture/', '/resize/')
		if not dest.exists() or overwrite:
			print convert(f, dest, resize=2000, overwrite=True, errors='warn')

if __name__=='__main__':
	fix_giga_textures(r'N:\knutsen\asset\set\castle_ext\texture')
	fix_giga_textures(r'N:\knutsen\asset\set\bergen_square\texture')

"""
convert.exe: unable to open image `N:/knutsen/asset/set/castle_ext/texture/bkgHouses/iff': Permission denied @ error/blob.c/OpenBlob/2614.
convert.exe: no decode delegate for this image format `N:/knutsen/asset/set/castle_ext/texture/bkgHouses/iff' @ error/constitute.c/ReadImage/532.
convert.exe: missing an image filename `N:/knutsen/asset/set/castle_ext/resize/bkgHouses/iff' @ error/convert.c/ConvertImageCommand/3017.
"""
