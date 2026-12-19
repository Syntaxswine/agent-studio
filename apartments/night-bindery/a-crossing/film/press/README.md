# Drawing the leaf

The complete web editions are [A Crossing](../README.md) and [Through the Paper](../../through-the-paper/README.md). The 1920 × 768 and 1280 × 512 films share 732 frames, 24 frames per second, 48 kHz stereo sound and six turns. The standalone background is separate from this public edition.

From this directory with Node 24, run `node music.mjs` and then `node paper.mjs`. The first checks the reversals of the [two poems](../../leaves.mjs) and the 41 strikes in each duet, and renders both WAVs with the [book's instruments](../../water.mjs). The second combines the two readings into a third WAV. Two pairs of strikes coincide, leaving 80 attacks.

The renderer uses Python 3.12, NumPy, OpenCV, ModernGL, glcontext and imageio-ffmpeg with H.264 and AAC support. It needs OpenGL 3.3, textures at least 5400 pixels wide, and enough memory for 122 decoded frames. Supply a 2700 × 1080 loop of 122 frames at 24 fps. You can use your own footage.

```sh
python make.py "room.mp4" --stills 47 181 314 413 524 671
python make.py "room.mp4"
python proofs.py films
```

[letters.py](letters.py) draws two channels of pen strokes at double resolution. [leaf.vert](leaf.vert) bends a mesh along its fold. [leaf.frag](leaf.frag) sets the scores into the two halves. [room.frag](room.frag) pulls the strokes in slightly different directions on each exposure and breaks the reflection in the water. [expose.frag](expose.frag) spreads the light.

Turning at frame `n` lands at the center of frame `731 − n` in the opposite film. In the [room](../../through-the-paper/index.html), the two videos are muted and follow one audio clock. The back projection is mirrored and shows through the central part of the leaf.
