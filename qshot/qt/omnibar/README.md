Omnibar
============

This is a simple QLineEdit that has an enhanced completer.  The look is similar to Sublime Text and cn be customized to fit just about any need by defining a Loader.

The Loader is a QThread that has a model assigned and will populate the model with items the completer will use.  Included are a simple FileLoader and a PerforceLoader.  The widget also supports a custom list of commands that may be explicitly defined in the constructor.

Requires

* [path](https://github.com/jaraco/path.py)