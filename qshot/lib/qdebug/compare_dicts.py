from qshot.qsix import basestring
from fnmatch import fnmatch as _fnmatch

# FixMe: I think maybe this is only printing keys missing in b, or it says 'second' on no matter which dict has missing keys

def compare_dicts(
    a, # tyoe: dict
    b, # type: dict
    prefix='',
    raise_on_error=False,
    ignore_missing_1=False,
    ignore_missing_2=False,
    errors=None # type: list | None
):
    # type: (...) -> list
    """
    Compare two dictionaries and report mismatches between them.

    Example:
        >>> compare_dicts(
                {'a': 1, 'b': {'foo': 'bar'}},
                {'a': 2, 'b': {'foo': 'barf'}},
                prefix='dict'
            )

        - Mismatch:   dict.a:
        -   Expected: 1
        -   Got:      2

        - Mismatch:   dict.b.foo:
        -   Expected: bar
        -   Got:      barf
    """
    if errors is None:
        errors = []

    def report_error(key, expect, result, errors=None, raise_on_errors=True):
        """Report a mismatch error, either appending to a list or raising an exception."""
        print(
            '\n* Mismatch:   %s:'
            '\n*   Expected: %s'
            '\n*   Got:      %s' % (key, expect, result)
        )
        if raise_on_errors:
            raise AssertionError(key)
        else:
            if errors is not None:
                errors.append([key, expect, result])

    def compare_values(a, b):
        """Compare two values; handle string comparison separately."""
        if isinstance(a, basestring):
            return compare_str(a, b)
        return a == b

    def do_compare(a, b, errors, prefix, raise_on_error, ignore_missing_1, ignore_missing_2):
        """Recursively compare dictionaries and handle nested structures."""
        for k in sorted(a.keys()):
            if k not in b:
                # If key is missing in 'b' and not ignored, report error
                if not ignore_missing_1:
                    print("Missing expected key '%s' in second dict (1)" % k)
                    report_error(prefix + '.' + k, a[k], None, errors, raise_on_error)
            elif isinstance(a[k], dict):
                # Recursively compare nested dictionaries
                compare_dicts(
                    a=a[k],
                    b=b[k],
                    prefix=prefix + '.' + k,
                    errors=errors,
                    raise_on_error=raise_on_error,
                    ignore_missing_1=ignore_missing_1,
                    ignore_missing_2=ignore_missing_2,
                )
            else:
                if not compare_values(a[k], b[k]):
                    # Report value mismatch
                    report_error(prefix + '.' + k, a[k], b[k], errors, raise_on_error)

        # Check for keys in 'b' not in 'a' if ignoring is not enabled
        for k in sorted(b.keys()):
            if k not in a and not ignore_missing_2:
                report_error(prefix + '.' + k, None, b[k], errors, raise_on_error)

    do_compare(a, b, errors, prefix, raise_on_error, ignore_missing_1, ignore_missing_2)
    return errors


def compare_str(token, full_text, case_insensitive=True):
    # type: (str, str, bool) -> bool
    """
    Perform string comparison with support for wildcard, logical OR (|), and path normalization.

    - Wildcards (*): Match any sequence of characters in `full_text`.
    - Logical OR (|): Compare multiple tokens separated by `|`.
    - Path normalization (!): Compare `token` with `full_text` without regard for forward/backward slashes.

    Args:
        token (str): The string pattern to match.
        full_text (str): The string to compare against.
        case_insensitive (bool): Whether to ignore case during comparison. Default is True.

    Returns:
        bool: True if `token` matches `full_text` based on the described rules, False otherwise.
    """
    # Normalize case if case_insensitive is set
    if case_insensitive:
        token = token.lower()
        full_text = full_text.lower()

    if '!' in token:  # Handle path normalization
        token = token.replace('!', '/')
        full_text = full_text.replace('\\', '/').replace('//', '/')

    if '|' in token:  # Handle "or" logic in string
        return any(
            compare_str(x, full_text, case_insensitive=case_insensitive)
            for x in token.split('|')
        )
    elif '*' in token:  # Handle wildcard match
        return _fnmatch(full_text, token)

    return token == full_text


def test_compare_dicts():
    # Test case: simple mismatch
    errors = compare_dicts(
        {'a': 1, 'b': {'foo': 'bar'}}, {'a': 2, 'b': {'foo': 'barf'}}, prefix='dict'
    )
    assert errors == [['dict.a', 1, 2], ['dict.b.foo', 'bar', 'barf']]

    # Test case: nested structure mismatch
    errors = compare_dicts(
        {'a': {'b': {'c': 3}}}, {'a': {'b': {'c': 4}}}, prefix='nested'
    )
    assert errors == [['nested.a.b.c', 3, 4]]

    # Test case: missing key in 'b'
    errors = compare_dicts({'a': {'b': 2}}, {'a': {}}, prefix='missing_key')
    assert errors == [['missing_key.a.b', 2, None]]

    # Test case: missing key in 'a', ignored
    errors = compare_dicts(
        {'a': {}}, {'a': {'b': 2}}, prefix='ignore_missing_key', ignore_missing_2=True
    )
    assert errors == []

    # Test case: both dictionaries are identical
    errors = compare_dicts({'a': {'b': 2}}, {'a': {'b': 2}}, prefix='identical')
    assert errors == []

    # Test case: deeply nested structure mismatch
    errors = compare_dicts(
        {'a': {'b': {'c': {'d': {'e': 5}}}}},
        {'a': {'b': {'c': {'d': {'e': 6}}}}},
        prefix='deep',
    )
    assert errors == [['deep.a.b.c.d.e', 5, 6]]

    # Test case: deeply nested with missing key in 'b'
    errors = compare_dicts(
        {'a': {'b': {'c': {'d': {'e': 7, 'f': 8}}}}},
        {'a': {'b': {'c': {'d': {'e': 7}}}}},
        prefix='deep_missing_key',
    )
    assert errors == [['deep_missing_key.a.b.c.d.f', 8, None]]

    # Test case: deeply nested with missing key in 'a'
    errors = compare_dicts(
        {'a': {'b': {'c': {'d': {}}}}},
        {'a': {'b': {'c': {'d': {'e': 9}}}}},
        prefix='deep_missing_key_in_a',
    )
    assert errors == [['deep_missing_key_in_a.a.b.c.d.e', None, 9]]

    # Test case: deeply nested identical dictionaries
    errors = compare_dicts(
        {'a': {'b': {'c': {'d': {'e': 10, 'f': {'g': 11}}}}}},
        {'a': {'b': {'c': {'d': {'e': 10, 'f': {'g': 11}}}}}},
        prefix='deep_identical',
    )
    assert errors == []

    # Test case: deeply nested with wildcard string comparison
    errors = compare_dicts(
        {'a': {'b': {'c': 'hello*'}}},
        {'a': {'b': {'c': 'hello world'}}},
        prefix='wildcard_match',
    )
    assert errors == []

    # Test case: deeply nested with wildcard mismatch
    errors = compare_dicts(
        {'a': {'b': {'c': 'hello*'}}},
        {'a': {'b': {'c': 'world'}}},
        prefix='wildcard_mismatch',
    )
    assert errors == [['wildcard_mismatch.a.b.c', 'hello*', 'world']]

    # Test case: missing keys with ignore_missing flags
    errors = compare_dicts(
        {'a': 1, 'b': 2},
        {'b': 2, 'c': 3},
        prefix='missing_keys',
        ignore_missing_1=True,
        ignore_missing_2=True,
    )
    assert errors == []

    errors = compare_dicts(
        {'a': 1, 'b': 2},
        {'b': 2, 'c': 3},
        prefix='missing_keys_no_ignore',
        ignore_missing_1=False,
        ignore_missing_2=False,
    )
    assert errors == [['missing_keys_no_ignore.a', 1, None], ['missing_keys_no_ignore.c', None, 3]]

    # Test case: missing keys in nested dictionaries
    errors = compare_dicts(
        {'a': {'b': 2}, 'd': {'e': 5}},
        {'a': {'c': 3}, 'd': {}},
        prefix='nested_missing_keys',
        ignore_missing_1=False,
        ignore_missing_2=False,
    )
    assert errors == [
        ['nested_missing_keys.a.b', 2, None],
        ['nested_missing_keys.a.c', None, 3],
        ['nested_missing_keys.d.e', 5, None],
    ]


def test_compare_str():
    # Test simple equality
    assert compare_str('hello', 'hello') == True
    assert compare_str('hello', 'world') == False

    # Test case-insensitive matching
    assert compare_str('Hello', 'hello') == True
    assert compare_str('HELLO', 'hello') == True
    assert compare_str('Hello', 'world') == False

    # Test wildcard matching
    assert compare_str('hello*', 'hello world') == True
    assert compare_str('hello*', 'hello') == True
    assert compare_str('*world', 'hello world') == True
    assert compare_str('*llo*', 'hello world') == True
    assert compare_str('he*o', 'hello') == True
    assert compare_str('h*world', 'hello world') == True
    assert compare_str('foo*bar', 'foobar') == True
    assert compare_str('foo*bar', 'foobazbar') == True
    assert compare_str('foo*bar', 'foobarbaz') == False

    # Test wildcard not matching
    assert compare_str('foo*', 'bar') == False
    assert compare_str('*foo', 'bar') == False

    # Test path normalization with '!'
    assert compare_str('!test', 'some/test') == False
    assert compare_str('some!test', 'some/test') == True
    assert compare_str('some!test', 'some\\test') == True
    assert compare_str('dir!file', 'dir\\file') == True
    assert compare_str('dir!file', 'otherdir/file') == False

    # Test logical OR (|) with different cases
    assert compare_str('foo|bar', 'foo') == True
    assert compare_str('foo|bar', 'bar') == True
    assert compare_str('foo|bar', 'baz') == False
    assert compare_str('hello|world', 'hello world') == False
    assert compare_str('hello|world', 'hello') == True
    assert compare_str('hello world|foo|poo', 'hello world') == True
    assert compare_str('foo|*bar', 'somethingbar') == True

    # Test logical OR with case-insensitive matching
    assert compare_str('HELLO|WORLD', 'hello') == True
    assert compare_str('HELLO|WORLD', 'WORLD') == True

    # Test complex combinations
    assert compare_str('foo|bar*baz', 'foobarbaz') == False
    assert compare_str('foob*|*baz', 'foobarbaz') == True
    assert compare_str('foo|*bar*', 'barbaz') == True
    assert compare_str('foo|*bar*', 'bazbarbaz') == True
    assert compare_str('baz*!file', 'baz/bar/file') == True

    # Test with case-insensitive turned off
    assert compare_str('HELLO', 'hello', case_insensitive=False) == False
    assert compare_str('hello', 'HELLO', case_insensitive=False) == False


if __name__=='__main__':
    test_compare_dicts()
    test_compare_str()