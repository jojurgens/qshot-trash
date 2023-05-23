from __future__ import print_function

import sys
from qshot.qsix import raw_input
sys.path.insert(1, r'C:\qvisten_pipeline\qshot\qshot-master')
from qshot import Path
from qshot.api import find
import qshot.projectpaths.version_path as vp

# CHANGE THIS LINE TO USE THE CORRECT OUTPUT FOLDER
ROOTFOLDER = r'N:\heltsuper\feat'+r'ure\editorial\shots-publish'

if __name__=='__main__':
    # Get project name from command line argument
    projectname = sys.argv[1]

    # Loop through different stages of the pipeline
    for step in ('layout', 'anim', 'block', 'comp'):

        # Find all versions that match the specified criteria
        versions = find('Version', [['step','is',step],
                                    ['projectname', 'is', projectname],
                                    ['status','is_not', ('purge', 'purged')]])

        # Create a dictionary to store the latest version for each shot
        movs = {}
        for v in versions:
            # Get the path to the corresponding movie file
            mov = vp.movie_path(v, 'dnxhd')
            movs.setdefault(v.shotname, [])
            movs[v.shotname].append([v, mov])

        # Print the number of versions/movs for this stage
        print('%s: Checking %i versions/movs' % (step.upper(), len(movs)))

        # Loop through each shot and copy the latest version's movie file to the appropriate destination
        for shotname in sorted(movs.keys()):
            # Get the latest version and its movie file
            version, mov = (movs[shotname][-1][0],
                            Path(movs[shotname][-1][1]))

            # Check if the movie file exists
            if not mov.exists():
                # Set the destination path for the movie file
                dest = Path(ROOTFOLDER + \
                            r'\{version[seqname]}\{step}\{shotname}_{step}.mov'
                            .format(**locals()))

                # Check if we need to use the block mov instead of the anim mov
                use_block = False
                if step=='block':
                    # If no anim mov exists, use the block mov instead
                    dest = Path(dest.replace('block', 'anim'))
                    print('No anim mov exists for %s - using block (%s)' % (version.shotname, mov.name))

                # Copy the movie file to the destination if it doesn't exist or if it's
                # newer than the existing mov file
                if not dest.exists() or mov.newer(dest):
                    print('Copy %s > %s' % (mov.name, dest))
                    if step=='block':
                        print('   No anim mov exists for %s - using block (%s)' % (version.shotname, mov.name))

                    # Do copy
                    mov.copy(dest, verbosity=0, overwrite_older=True)

        raw_input('Done. You can close this window now')

# Same thing in Lisp

"""
(defun find-movs-by-shotname (projectname step)
  (let ((versions (find-versions-by-projectname-step-status
                   projectname step '("purge" "purged"))))
    (let ((movs (make-hash-table)))
      (dolist (v versions)
        (let ((mov (vp:movie-path v "dnxhd")))
          (push (list v mov) (gethash (version-shotname v) movs)))))
      movs))

(defun copy-movs-to-destination (movs step)
  (let ((directory-template
         #P"N:/heltsuper/feature/editorial/shots-publish/~A/~A/~A_~A.mov"))
    (loop for shotname being the hash-keys of movs
          do (let* ((version-mov-pair (car (last (gethash shotname movs))))
                   (version (first version-mov-pair))
                   (mov (pathname (second version-mov-pair)))
                   (dest (format nil directory-template
                                 (version-seqname version) step shotname step)))
               (when (not (pathname-exists-p mov))
                 (when (not (member "q40" shotname))
                   (when (not (member "q41" shotname))
                     (print (format nil "Missing ~A" mov)))))
               (when (pathname-exists-p mov)
                 (let ((use-block (eql step :block)))
                   (when use-block
                     (when (not (pathname-exists-p dest))
                       (setf dest (pathname (string-upcase (namestring dest)))
                             step "anim")
                       (print (format nil "No anim mov exists for ~A - using block (~A)"
                                      (version-shotname version) (namestring mov)))))
                   (when (not (pathname-exists-p dest))
                     (print (format nil "Copy ~A > ~A" (namestring mov) (namestring dest)))
                     (when use-block
                       (print (format nil "No anim mov exists for ~A - using block (~A)"
                                      (version-shotname version) (namestring mov))))
                     (copy-file mov dest :overwrite t))))))))

(let ((projectname (or (second *posix-argv*) "projectname")))
  (loop for step in '(layout anim block comp)
        do (let ((movs (find-movs-by-shotname projectname step)))
             (print (format nil "~A: Checking ~A versions/movs" (string-upcase (symbol-name step))
                            (hash-table-count movs))))
             (copy-movs-to-destination movs step))))

"""