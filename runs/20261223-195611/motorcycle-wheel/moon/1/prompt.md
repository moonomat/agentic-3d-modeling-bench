Using the moon CLI, build a parametric 3D model of the object described in input/.

scan.glb is a 3D scan of the real object, in metres. It contains wear, noise and gaps. Rebuild the object as a clean model. Do not use the scan's triangles in the result, not even simplified.

Model all visible parts with their shapes, dimensions, positions and openings. Build the model from dimensions and operations that can be changed later. Only surfaces that can be seen from outside count. Leave out logos and lettering.

Give the parts realistic materials, with the colour and surface finish of the real object. Where the scan shows no colour, choose what is typical for such an object. If you use textures, generate them procedurally with your own code. Do not import image files, and do not take textures from the scan.

Save the final model as result.glb in the working folder, written by the moon CLI: in metres at real size, with Y up. Keep the position and orientation of scan.glb.
