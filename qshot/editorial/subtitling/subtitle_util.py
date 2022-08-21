from __future__ import print_function
import sys
import argparse
from . import srt_parse
from .intervals import Interval
from .subtitling import Timecode
from .subtitle_prettify import prettify_subtitles

def preprocess_subtitles(args, subtitles):
    # Finalize parsing (and print help)
    if args.crop:
        a = Timecode.by_srt_timecode(subtitles.framerate, args.crop[0])
        b = Timecode.by_srt_timecode(subtitles.framerate, args.crop[1])
        subtitles = subtitles.crop(Interval(a, b))
        subtitles.move(Timecode(a.framerate, -a.timecode))
    return subtitles

def open_subtitles(args):
    fn = args.input_filename[0]
    text = open(fn, "rb").read()
    subtitles = srt_parse.srt_parse(text, args.framerate)
    return subtitles

def verify_print(err, sf):
    if sf:
        s = "%5d " % (sf.idx)
    s += err
    print(s)

def contains_whitespace(s):
    return any([x in '\t\n\x0b\x0c\r' for x in s])

def verify_subtitles(args):
    subtitles = open_subtitles(args)
    tp = None
    vp = verify_print
    for sf in subtitles:
        if (sf.interval().length() < 0):
            vp("negative length frame", sf)
        if (sf.interval().length() == 0):
            vp("zero length frame", sf)
        if tp != None:
            #print("% 6.2f sec pause" % (float(sf.timecode_in - tp)))
            dt = float(sf.timecode_in - tp)
            if (dt < 0):
                vp("overlapping frames", sf)
        tp = sf.timecode_out
        for n, line in enumerate(sf.text):
            if line.startswith(' '):
                vp("leading space. line #%d" % (n) , sf)
            if line.endswith(' '):
                vp("trailing space. line #%d" % (n), sf)
            if contains_whitespace(line):
                vp("illegal whitespace. line #%d" % (n), sf)


def print_subtitles(args):
    subtitles = open_subtitles(args)
    subtitles = preprocess_subtitles(args, subtitles)
    if args.pretty:
        x = prettify_subtitles(subtitles)
        print('\n'.join(x))
    elif args.srt:
        srt = subtitles.dump_srt()
        print(srt)
    elif args.debug:
        print('\n'.join([str(x) for x in subtitles.frames]))
    else:
        tp = None
        if len(subtitles) == 0:
            print("No subtitle frames")
        else:
            print("Starts at %s" % (subtitles[0].timecode_in.srt_timecode()))
        for sf in subtitles:
            if tp != None:
                print("% 6.2f sec pause" % (float(sf.timecode_in - tp)))
            dur = float(sf.interval().length()) 
            dur_txt = "% 6.2f sec" % (float(dur))
            for text_line in sf.text:
                print("%-20s %s" % (dur_txt, text_line))
                dur_txt = ""
            tp = sf.timecode_out
        print("Ends at %s" % (tp.srt_timecode()))

if __name__=="__main__":
    # Parse commandline
    parser = argparse.ArgumentParser("Subtitle utility")
    subparsers = parser.add_subparsers(
        title="Commands",
        help='Command'
        )
    parser.add_argument("input_filename",
        metavar='filename.srt', nargs=1,
        help="Input subtitle file")
    parser.add_argument("--framerate", type=int, default=25)
    parser.add_argument("--crop", nargs=2, type=str, default=None)
    # Subparsers   
    parser_verify = subparsers.add_parser('verify', help='Verify subtitles')
    parser_verify.set_defaults(func=verify_subtitles)
    parser_print = subparsers.add_parser('print', help='Print subtitles')
    parser_print.set_defaults(func=print_subtitles)
    parser_print.add_argument("--srt", action="store_true")
    parser_print.add_argument("--pretty", action="store_true")
    parser_print.add_argument("--debug", action="store_true")

    args = parser.parse_args()
    args.func(args)
    
