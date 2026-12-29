# Mia and Leo: two rigged, animated people

- `Mia.blend`, `Leo.blend`: editable Blender files (made with Blender 5.3). Textures are packed.
  - Animations: `Walk`, `Idle`, `Talk`, `Argue` (muted NLA tracks; pick one in the Action editor).
  - Face shape keys: `Smile`, `Angry`, `Blink`, `Talk`, on the skin, eyebrows, eyelashes, teeth and so on.
- `Mia.glb`, `Leo.glb`: the same characters for other 3D apps and the web.
- `build_people.py`: rebuilds everything from the source data.

## Sources and licences

- Bodies, faces, clothes, hair and textures: MakeHuman, released as CC0 (textures via the `ara3d-data` npm package).
- Movement: CMU Graphics Lab Motion Capture Database, via the cgspeed BVH conversion. Free to use, including in
  commercial work, but the motion data itself may not be resold.
  "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
