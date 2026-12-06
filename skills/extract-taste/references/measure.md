# Measure

## Pixels to CSS

Divide by the image's scale: a 2880 px capture of a 1440 px page is 2×. Font size ≈ cap height ÷ 0.7 for most sans faces (÷ 0.66 for wide ones); line height = baseline to baseline. When the digest warns that the first screen is canvas, video, or WebGL, measure those parts as images.

## Fonts

Name the face, from the digest or the letterforms. Not free to use: the closest open-licence face, noted under Swaps. Never link or copy the source's font files.

## Without Chrome

Still do the job, and say which values were read by eye.

- **Image or video:** look at it directly; get its pixel size (`identify`, `ffprobe`, or `sips -g pixelWidth -g pixelHeight` on macOS); crop and enlarge with `ffmpeg -i in.png -vf "crop=w:h:x:y,scale=iw*4:ih*4:flags=neighbor" out.png` when ffmpeg exists. Mark eyed values `≈` in the header.
- **URL:** fetch the HTML and its stylesheets and read fonts, colours, radii, and timings from the CSS; ask for a screenshot to see the composition.
- **Check:** read the file against [canvas#what-check-enforces](canvas.md#what-check-enforces) yourself, and say that `check` did not run.
