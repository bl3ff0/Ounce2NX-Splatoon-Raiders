# Donkey Kong Bananza: speed-ups

Nine options draw the scene with less work for the console. They are on by
default. Each has its own row in the settings app (the **Game** tab), and
with all of them off the game is drawn as before.

| Option | What it does | Picture |
|---|---|---|
| **Automatic detail** (`fast_half`) * | Full detail where there is time for it. In heavy scenes surfaces are worked out for half the pixels; edges stay sharp. | slightly softer surfaces in heavy scenes |
| **Faster shader code** (`fast_code`) | The game's shaders with their instructions in a better order for the GPU. The options marked * need it. | the same |
| **Lighter smoke** (`fast_smoke`) * | Smoke and dust at half detail while the scene is. | slightly softer smoke |
| **Merged plant draws** (`fast_merge`) * | Runs of the same plant go to the GPU as one draw. | the same |
| **Skip hidden objects** (`fast_hidden`) | Objects that stand behind something else are not drawn. The depth of the last frame tells which. | the same |
| **Simpler plants** (`fast_plants`) | Small plants are drawn with a third of the points. | the same outline |
| **Lighter shaders** (`fast_shaders`) * | Less work for each pixel of plants and terrain. | nearly the same |
| **Start the next frame sooner** (`fast_ahead`) | The game starts its next frame once the GPU has drawn the scene, not once the whole picture is done. Needs an **Upscaling** method, also at 1280x720. | the same |
| **Fewer GPU stops** (`fast_lists`) | The GPU gets its work in larger parts, waits only where it has to, and skips clears nobody sees. | the same |

Measured on one console in handheld mode, at 1280x720 and its normal clocks, with
a nearly identical build: about 16-21 fps without them, about 21-29 with all of
them. How much they help depends on the place. They do not hold 30 everywhere.

## Install

Use the desktop app of this version in place of the official one. The speed-ups
are inside; there is nothing else to download, choose or build by hand.

1. Download the app for your system from [Releases](../../../releases) and
   start it. It keeps your games, keys and settings from the official app.
2. Open Donkey Kong Bananza in **Games** and follow its steps as usual. The
   shader step makes the faster shaders too:

| Your install | What the app does |
|---|---|
| No title yet | The normal steps. The title has the speed-ups in it. |
| Shader pack from 0.1.7.1 already built | The shader step runs once more, but keeps the shaders it has and makes only the faster ones. About 9 minutes on a fast PC, longer on a slow one. |
| Title with the game's files, built with 0.1.7.1 | After the shader step, **Build update** makes a small title that installs over it. It needs the title's `.nsp.base` and `.nsp.json` files, not the `.nsp`. |
| Title of the runtime only, game files on the SD card | After the shader step, build and install the small title again, and copy the game's files again. Only what changed is copied. |

Saves and settings stay. The movies and menu pictures of 0.1.7.1 stay valid.

The faster shaders (`shaders.fast.pack`, about 240 MB) are made on your computer
from your own copy of the game, like the shader pack. Do not share them.
