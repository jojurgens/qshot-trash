'''
Generates a pretty html page with an ExtJS grid displaying data.

Just pass a list for headers and a list of rows, each containing a list of column contents.

**Requires the HTML module.** http://www.decalage.info/python/html

Example: ::

   import HTML

   headers = ['a','b','c']
   rows = [
	   ['a1','b1','c1'],
	   ['a2','b2','c2'],
	   ['a3','b3','c3']
   ]
   makePage(__file__.replace('.py', '.htm'), header_row, text)
'''

import os
import qshot.lib.HTML as HTML


def head(ID='edl_table', title='EDL', width=1000, height=900, thumbnails=True,
         column_width=100):
	resize_for_thumbnails = thumbnails and \
	                      'GRID.colModel.setColumnWidth(1, 300);'+\
	                      'GRID.colModel.setColumnWidth(3, 300)' or ''

	extjs = u'''
	<script type="text/javascript" src="http://extjs-public.googlecode.com/svn/tags/extjs-3.1.1/release/adapter/ext/ext-base.js"></script>
	<script type="text/javascript" src="http://extjs-public.googlecode.com/svn/tags/extjs-3.1.1/release/ext-all.js"></script>
	<script type="text/javascript" src="http://extjs-public.googlecode.com/svn/tags/extjs-3.1.1/release/examples/ux/TableGrid.js"></script>
	<link rel="stylesheet"        href="http://extjs-public.googlecode.com/svn/tags/extjs-3.1.1/release/resources/css/ext-all.css" />


	<style type="text/css">
	    /* Override standard grid styles (add colour to vertical grid lines) */
	    .vline-on .x-grid3-col {
	        border-left:  1px solid #EEEEEE;
	        border-right: 1px solid #D2D2D2;
	    }

	    /* Also remove padding from table data (to compensate for added grid lines) */
	    .vline-on .x-grid3-row td, .x-grid3-summary-row td {
	        padding-left: 0px !important;
	        padding-right: 0px !important;
	    }
	</style>
	<script>
	    Ext.onReady(function(){
	        Ext.get("%(ID)s")
	        GRID = new Ext.ux.grid.TableGrid("%(ID)s", {
	            title: '%(title)s',
	            height: %(height)s,
	            //width: %(width)s,
	            style: 'margin:20px',
	            autoHeight: false,
	            autoWidth: true,
	            stripeRows: true
	        });
	''' % locals()

	if column_width:
		extjs += '''
	        var cols = GRID.colModel.config
	        for (var i=0; i<cols.length; i++){
	            GRID.colModel.setColumnWidth(i, %s)
	        }
		''' % column_width
		"""
	        //GRID.r-->ender();
	        //var cols = GRID.colModel.config
	        //for (var i=0; i<cols.length; i++){
	        //    GRID.colModel.setColumnWidth(i, GRID.colModel.getColumnWidth(i)+20)
	        //}
	        //%(resize_for_thumbnails)s
		"""
	extjs += '''
	    });

	</script>
	'''
	extjs2 = u'''
	<style type="text/css">
	table.pretty {
	  margin: 1em 1em 1em 2em;
	  background: whitesmoke;
	  border-collapse: collapse;
	  font-size: 10;
	  font-family: arial, verdana, trebuchet, tahoma;
	}
	table.pretty th, table.pretty td {
	  border: 1px silver solid;
	  padding: 0.2em;

	}
	table.pretty th {
	  background: gainsboro;
	  text-align: left;
	}
	table.pretty caption {
	  margin-left: inherit;
	  margin-right: inherit;
	}
	</style>
	''' % locals()
	return u'''
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
<title>%(title)s</title>
%(extjs)s
<body style="font-size:10px; font-family: ubuntu; verdana, trebuchet, tahoma; lucida;">''' % locals()

def write_table(ID, header_row, rows):
	table = HTML.table(rows, header_row=header_row,
					   attribs={
	                       'class':'pretty',
	                       'id': ID}
					   )
	return table

def makePage(output_file, header_row, rows, ID='PyExt', title='PyExt',
             width=1100, height=900, start=True, thumbnails=True, startfile=True):
	text = head(ID, title, width, height, thumbnails=thumbnails)
	text += '\n\n' + \
	     write_table(ID, header_row, rows) +\
	     '\n\n</body>\n</html>'

	transp = 'file:///S:/scripts/jjScripts_beta/qbrain/gui/resources/icons/1pix.gif'
	text = text.replace('<TH>Live Action first/last</TH>',
	                    '<TH align=center>Live Action first/last'+\
	                    '<br><img src="%s" width=300px height=1px></TH>' % transp )
	text = text.replace('<TH>Length</TH>',
	                    '<br><TH>Length<br><img src="%s" width=60px height=1px></TH>' % transp )

	f = open(output_file, 'w')
	f.write(text)
	f.close()

	if startfile:
		import webbrowser
		url = 'file://' + str(output_file).replace('\\','/').replace('//','/')
		webbrowser.open(url, new=0, autoraise=True)
	return output_file


def _demo():
#	cols.append(write_table_col(q,s,S))
	from random import randint
	import uuid
	ID = 'py_ext'

	def rand():
		# returns a random string or number
		if randint(0,1):
			return str(uuid.uuid4())
		else:
			return randint(0, 999999999999999999999999999999)

	# generate random data
	header_row = list('abcdfgh')
	rows = [row for row in [ [rand() for value in range(7) ] for times in range(50)]  ]

	text = head(ID, 'PyExt', 1100, 900) + '\n\n' + write_table(ID, header_row, rows) +'\n\n</body>\n</html>'

	makePage(os.path.splitext(__file__.replace)[0]+'.htm', header_row, rows)

def _demo2():
	headers = ['a','b','c']
	rows = [
	    ['a1','b1','c1'],
	    ['a2','b2','c2'],
	    ['a3','b3','c3']
	]
	makePage(os.path.splitext(__file__.replace)[0]+'.htm', header_row, text)

if __name__=='__main__':
	_demo()