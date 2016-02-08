import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
from qshot.api import find

TEMPLATE = """
<table id='id_of_table'
       class="table table-striped table-hover table-bordered table-condensed">
    <tr>
    {% for x in config %}
        <th id="{{ x.code }}"  width={{ x.width }} >{{ x.code }}</th>
        {% endfor %}
    </tr>

    {% for entry in data %}
        <tr>
            <td width={{ config[0].width }} height={{ config[0].width }}>
                <img src="file:///{{ entry.thumbnail }}" width=64> </td>
        {% for x in config[1:] %}
            <td width={{ x.width }}><p style="font-size:12px">{{ entry[x.code] }}</p></td>
        {% endfor %}
    </tr>
{% endfor %}
</table>
"""


HEADER = """
<html>
    <head>
    <title>Bang Diddle Diddle</title>

    <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.6/css/bootstrap.min.css" integrity="sha384-1q8mTJOASx8j1Au+a5WDVnPi2lkFfwwEAa8hDDdjZlpLegxhjVME1fgjWPGmkzs7" crossorigin="anonymous">
    <!--<link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.6/css/bootstrap-theme.min.css" integrity="sha384-fLW2N01lMqjakBkx3l/M9EahuwpSfeNvV63J5ezn3uZzapT0u7EYsXMjQV+0En5r" crossorigin="anonymous">-->
    <script src="http://ajax.googleapis.com/ajax/libs/jquery/1.7.1/jquery.min.js">
    <script src="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.6/js/bootstrap.min.js" integrity="sha384-0mSbJDEHialfmuBBQP6A4Qrprq5OVfW37PRR3j5ELqxss1yVqOtnepnHVP9aJ7xS" crossorigin="anonymous"></script>
    <!-- <script src="//ajax.googleapis.com/ajax/libs/jquery/1.7.1/jquery.min.js"></script> -->

<script>
    <!--http://jsfiddle.net/vc17995o/1 -->
    $(document).on("click", "[data-column]", function () {
      var button = $(this),
          header = $(button.data("column")),
          table = header.closest("table"),
          index = header.index() + 1, // convert to CSS's 1-based indexing
          selector = "tbody tr td:nth-child(" + index + ")",
          column = table.find(selector).add(header);

      column.toggleClass("hidden");
    });
</script>

    </head>
<body>
<p></p>
<span class="hidden-print"> Show/Hide:</span>
<button data-column="#thumbnail" class="btn btn-secondary hidden-print">Thumbnails</button>
<button data-column="#description" class="btn btn-secondary hidden-print">Description</button>
<p></p>
%s
</body>
</html>"""
try:
	import jinja2
except:
	import sys
	sys.path.append(r'S:\pipeline\external\python\site-packages')
from jinja2 import Template

def print_assets(entities):
	config = [{'code': 'thumbnail',   'width': 40},
		      {'code': 'code',        'width': 150},
		      {'code': 'type',        'width': 120},
		      {'code': 'description', 'width': 260},
		      {'code': 'comments',    'width': ''}]
	data = []
	for ent in entities:
		entry = {}
		for column in config:
			k = column['code']
			v = ent.get(k)
			if v in (None, -1):
				v = ''
			entry[k] = v
		entry['description'] = entry['description'].replace('\n','<br>')
		entry['comments'] = entry['comments'].replace('\n','<br>')
		try:
			# 3.0
			if ent.thumbnail:
				entry['thumbnail'] = ent.thumbnail_path()
			else:
				entry['thumbnail'] = ''
		except:
			if ent['thumbnail']:
				entry['thumbnail'] = ent['thumbnail']['thumbnail_path']
			else:
				entry['thumbnail'] = ''

		data.append(entry)
	template = Template(TEMPLATE)
	text = template.render(data=data, config=config)

	from qshot import Path
	f = Path(r'c:\qvisten_pipeline\qshot\qshot\apps\print_list\assets.html')
	f.write(HEADER % text)
	f.startfile()
	return f, HEADER % text

if __name__=='__main__':
	ENTITIES = find('Asset', projectname='elias')
	print_assets(ENTITIES)