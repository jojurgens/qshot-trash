"""
Fix that GODDAMN annoying message - "libpng warning: iCCP: known incorrect
sRGB profile" - being printed all the time by Qt. This happens when there's
something none-standard with the header of a png file. Which may happen if -
oh let's just try to take one random example... you've saved a png from
Photoshop. PHOTOSHOP! Of course the image displays just fine, and OF COURSE
Photoshop is just the most used image editing software on the planet - so why
can't just those self righteous Open Source assholes shut up about it -
NOBODY CARES THAT THE HEADER ISNT ACCORDING TO SOME STUPID SPEC
"""
import time
tm = time.time()
if __name__=='__main__':
	from  init import add_to_syspath
	add_to_syspath()

import os
import qshot
from qshot import Path

def main():
	tm = time.time()
	files = Path(qshot.ROOT_PACKAGE).walk(pattern='*.png', dirs=False)
	for f in files:
		tokens = f.splitall()
		if any([x in tokens for x in ('docs','docs_api','splashscreens','flexmonster','solan_flask') ]):
			continue
		print f
		os.system(r'"C:\qvisten_pipeline\programfiles\graphics\ImageMagick-6.7.6-OpenEXR-1.6.1\mogrify.exe" %s' % f)
if __name__ == '__main__':
	main()

