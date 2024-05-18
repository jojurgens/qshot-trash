from qshot.loggers import EXTRA_LOGGERS_NAMES
_LOGNAME = EXTRA_LOGGERS_NAMES['explorer']
_CONTEXT_LABEL = False
_x = ''

IMGFILES = '.jpg .jpeg .png .gif .tif .tiff .tga .exr .dpx'.split(' ')
TEXTFILES = (
	'.py .pyw .mel .txt .js .html .yaml .ini .editMA .rv'
	' .log .nfo .xml .obj .mtl .xgen .rst .md .ini .json'
	' .yml .yanl .qcache .usda'
	).split(' ')

##from qshot.lib.qdebug import black_print
##TEXTFILE_FORMATTERS = {
##	'qcache': lambda x: black_print(x, print=False)
##}

MOVIES = '.mov .mp4 .m4v .mpg .mpeg .avi .mkv'.split(' ')
