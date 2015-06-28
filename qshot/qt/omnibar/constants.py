#Software, and to permit persons to whom the Software is furnished to do so,
#subject to the following conditions:

#The above copyright notice and this permission notice shall be included in all
#copies or substantial portions of the Software.

#THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS
#FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
#COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
#IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
#WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

"""constants"""

try:
    from qshot.qt import QtCore
except ImportError:
    from PySide import QtCore

FILTER_ROLE = QtCore.Qt.UserRole
LONG_NAME_ROLE = FILTER_ROLE + 1
COMMAND_ROLE   = FILTER_ROLE + 2
DATA_ROLE      = FILTER_ROLE + 3


STYLE = """
body { font-family: Verdana; }
body:hover { background: #333; }
h3 { font-size: 14px; margin: 0; padding: 0; }
span { font-weight: bold; color: #2b97ed }
"""
MAIN_STYLE = """
QLineEdit { background: #313437;
            color: #d2d2d2;
            border: none; font-family: Verdana;
            font-size: 12px;
            padding: 4px;
            padding-left: 25px;
            }
"""
