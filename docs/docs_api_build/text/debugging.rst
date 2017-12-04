Debugging
===================

Logging
---------------

Qshot has a logging system that is derrived from the standard Python
logging library, which adds a few useful features. It is integrated with
**LogView** - a PyQt gui that shows all log messages, and provides a code
browser in which one can see the place in the code that each log statement
originates from.

.. image:: ../images/logview.png

Whereas Qshot uses logging extensively, the other Qvisten systems primarily
use boring old printing. Parts of ``qscripts`` - mainly the startup scripts
- are being converted to use Qshot logging, and this ought to be
implemented elsewhere as well.

Logging over Tcp-Ip
...................

When using Qshot logging, all log messages are broadcast so that they can
be displayed in the LogView. Once ``qshot.loggers`` has been imported
anywhere in your code, all subsequent log messages from all scripts - not
only Qshot/Qscripts - are broadcast.



Extra log levels
................

Qshot provides two extra log levels, ``NAG`` and ``NAG2``, is addition to
the standard levels, such as ``DEBUG`` and ``INFO``.

Usage
.....

::

   from qshot.loggers import register_logger, get_logname
   LOG = register_logger(get_logname(__file__))
   
   LOG.nag('naggy')
   LOG.debug('debuggy')
   LOG.debug('info-y')



Handling Errors
---------------

**Rollbar** is an online error tracking tool that Qvisten currently has a
subscription to. We can use this to log errors and messages from any
program. Support for other error trackers may be added in the future.

.. image:: ../images/Rollbar.jpg

All errors that occur in Qshot (when not running inside Maya, Nuke or
similar) are logged automatically. For other systems, we need to decide
which functions to track errors on.

Usage
.....

Normally, enabling error tracking on a function in Maya is as simple as this. ::

    from qscripts import catch_errors, report_errors
    
    @catch_errors
    def make_mistake1():
        this_function_doesnt_exist()
    
    @report_errors
    def make_mistake2():
        this_will_fail()

When the code above is run, and Python dies on the call to the none-existant 
function ``this_function_doesnt_exist()``, an error report is created in Rollbar: 

.. image:: ../images/Rollbar_error.png

Note that clicking the **args** and **locals** links will show the corresponding 
values for each frame in the stack.

Using a decorator is the simplest way to accomplish this. The two decorators act 
slightly differently:

 * ``report_errors`` will send the report to Rollbar, then raise the exception, so that the script execution fails. 
 * ``catch_errors`` reports the error and prints the exception traceback, then simply returns ``None``. Depending on what the calling code expects, the script may continue running.

When running in a dev environment (*qshot-dev, qscripts-dev** and
**qscripts-hotfix*, for example) ``catch_errors`` *will* raise all
exceptions. This can be disabled by setting
``qscripts.config.DEBUG_SETTINGS`` to ``False``, but this is not
recommended.

Imports
.......

In Maya, Rollbar logging is setup by ``global_usersetup.py``, and added to
the main ``qscripts`` namespace, so for any script running inside Maya, just 
import what you need from ``qscripts``: ::

    from qscripts import catch_errors, report_errors

For use in standalone scripts, you must import from qshot. ::

   from qshot.lib.error_reporting import catch_errors, report_errors

To create a new instance of the Rollbar error logger: ::

   from qshot.lib.error_reporting import ErrorLogger
   REPORTER = ErrorLogger('qshot')
   # or...
   REPORTER = ErrorLogger('qscripts')

Manual reporting
.................

To manually send error info to Rollbar, create an instance of the ``ErrorLogger`` 
class, or use the one that already exists in ``qscripts`` ::
  
  from qscripts import REPORTER
  def do_things(x):
      my_int = 456
      raise_hell()

  try:
     do_things(123)
  except:
     REPORTER.report_exception()

An error report with a complete traceback shows up in Rollbar within a few
seconds. By clicking on the Each entry in the stack contains the local
variables and the arguments, so click the *locals* and *args* links to view
them.


Sending messages to Rollbar
......................................

Note that you can also send info messages to Rollbar, which may be useful to -
for example - track how much a certain tool is used. ::

  import os, socket
  from qscripts import REPORTER
  def stuff():
    # ...
    REPORTER.send_message('%s did stuff on %s' % (os.getenv('USERNAME','USER'), socket.gethostname()))

The message shows up immediately in Rollbar:

.. image:: ../images/Rollbar_message.png


Error Context
......................................

For more control, use the ``CatchErrorContext`` `context manager <https://pymotw.com/2/contextlib/>`_.
This allows us to specify what the return value should be when a function fails, 
what error message to show, and whether to display a gui dialog or just print the error. ::

   from qscripts import CatchErrorContext

   with CatchErrorContext(message = 'oh darn', 
                          return_value = 123,
                          dialog = True):
      result = foobar()

If the call to ``foobar()`` fails in the above example, the following happens:

 * An error report is sent to Rollbar
 * The exception traceback is printed
 * The given message is displayed in a dialog
 * The given ``return_value`` is returned, so that ``result`` is set to *123*


qshot.lib.error_reporting
--------------------------


.. automodule:: qshot.lib.error_reporting
    :members:
    :undoc-members:
    :show-inheritance:
