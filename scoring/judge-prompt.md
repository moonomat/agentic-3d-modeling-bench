The working folder holds images of renders. reference.png shows an object from seven cameras. {files} each show a 3D model made to reproduce this object, labelled {labels}, rendered from the same cameras with the same light and at the same scale, with each view in the same place and named. Look at the images as often and as closely as you need.

Score each model against the reference from 0 to 4 on each criterion:

- completeness: all parts of the object are there
- shape_and_layout: the shapes, proportions and positions of the parts
- materials_and_finish: colours and surface finish
- clean_geometry: well-formed geometry without holes, overlaps, stray pieces or other artefacts

0 means nothing like the reference, 1 poor, 2 fair, 3 good, 4 hard to tell apart from it. Score each model on its own against the reference. Judge only what the images show. Ignore logos, lettering and fine markings: the models were not asked to reproduce them. Give each model a one-line reason that names the main differences.

Reply with JSON only, in this form, with one entry per model:

{"results": [{"label": "A", "completeness": 0, "shape_and_layout": 0, "materials_and_finish": 0, "clean_geometry": 0, "reason": "..."}]}
