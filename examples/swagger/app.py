"""
   Based on ``rest_api_demo`` by **Michal Karzynski**. MIT license.

   https://github.com/postrational/rest_api_demo ::

    cd C:\Python27\envs
    conda create --name qshot_rest  python=2.7
    activate qshot_rest
    pip install -r C:\qvisten_pipeline\qshot-dev\examples\swagger\requirements.txt
    python C:\qvisten_pipeline\qshot-dev\examples\swagger\app.py

"""

# MIT License
#
# License for the REST API boilerplate code:
# https://github.com/postrational/rest_api_demo/
#
# Copyright (c) 2016 Michal Karzynski http://michal.karzynski.pl
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import os, sys
import logging.config
from flask import Flask, Blueprint
import settings

root = sys.path.append(__file__.split('examples')[0])
if root not in sys.path:
    sys.path.append(root)
    # Qshot barfs if MySqlDb and PyQt are missing. Deal with later, and just
    # use default Python for now
    sys.path.append(r'C:\Python27\Lib\site-packages') # Windows only, I don't care
    os.environ['FLASK_HACK'] = 'True' # jadda jadda jadda

from api.endpoints.entities import ns as ns_entities
from api.endpoints.config import ns_config
from api.restplus import api

app = Flask(__name__)
logging_conf_path = os.path.normpath(os.path.join(os.path.dirname(__file__), 'logging.conf'))
logging.config.fileConfig(logging_conf_path)
log = logging.getLogger(__name__)


def main():
    app.config['SERVER_NAME'] = settings.FLASK_SERVER_NAME
    app.config['SQLALCHEMY_DATABASE_URI'] = settings.SQLALCHEMY_DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = settings.SQLALCHEMY_TRACK_MODIFICATIONS
    app.config['SWAGGER_UI_DOC_EXPANSION'] = settings.RESTPLUS_SWAGGER_UI_DOC_EXPANSION
    app.config['RESTPLUS_VALIDATE'] = settings.RESTPLUS_VALIDATE
    app.config['RESTPLUS_MASK_SWAGGER'] = settings.RESTPLUS_MASK_SWAGGER
    app.config['ERROR_404_HELP'] = settings.RESTPLUS_ERROR_404_HELP

    blueprint = Blueprint('api', __name__, url_prefix='/api')
    api.init_app(blueprint)
    api.add_namespace(ns_entities)
    api.add_namespace(ns_config)
    app.register_blueprint(blueprint)

    log.info('>>>>> Starting development server at http://{}/api/ <<<<<'.format(app.config['SERVER_NAME']))
    app.run(debug=False) # debug must be set to False for Wing debuggin to work


if __name__ == "__main__":
    main()
