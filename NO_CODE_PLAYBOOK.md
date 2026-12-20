# Turn one drawing into a game sprite

Open the browser app in your download. The free demo works by itself. Standard and Studio also include the full editor. You can disconnect from the internet.

## A 64 by 64 inventory icon

1. Choose **Forest Potion**. Leave Pixel size at 6x. The 384 by 384 drawing becomes a 64 by 64 sprite.
2. Slide the gold handle left to see more of the result. Switch **Split view** off for the entire sprite.
3. Try **Game Boy** for four greens or **Cozy Pastel** for a softer look. Turn dithering on to mix neighboring dots across a gradient. Lower the strength if small highlights break up.
4. Turn on **Dark outline** to add a one-pixel rim in the darkest palette color. Leave transparent space around the art so the rim fits.
5. Choose **Export 1x PNG** for the original sprite grid. **Export 4x PNG** gives you a 256 by 256 preview with crisp edges. The checkerboard and divider stay in the editor.

## Bring your own art

Drop a PNG, JPG or WebP anywhere on the editor or choose **Open image**. A transparent PNG works best for a cutout. The tool does not remove a photo background. The small checkerboard button changes the preview backdrop only.

For large photos, start with Pixel size near 24x. The output dimensions round up to whole pixels. Nearest neighbor samples individual points. Turn it off to blend fine detail before matching colors. Sprite conversion snaps alpha to clear or solid at the midpoint. Use a PNG with straight, clean edges.

Images may be up to 25 MB, 50 megapixels and 16,384 pixels per side. In the single editor the long edge is scaled down to 2,048 pixels if needed. Keep your originals. Save your work before closing or refreshing the page.

## Optional recipe batch

The browser needs no installation. To draw all three example recipes outside the browser, use Python 3.9 or later. Double-click the Windows launcher or run `sh RUN_DEMO_MAC.command` on macOS. The launchers write to `_demo_out` and replace files of the same names there.

The batch tool draws the included geometric recipes. Use the browser for photos and image files. Each recipe specifies a shape, a palette stem, four zero-based swatch positions (ink, accent, shade, light) and an integer scale from 1 through 8. Edit a copy of a recipe to try a different combination.

```sh
python cli/pixelsprite_batch.py --mode demo --input examples --palettes palettes --padding 2 --out _demo_out
```

Use a single recipe path instead of the folder for one sprite. The palette report lists each validated color set and its source files. Paired files must agree. The atlas manifest gives the top-left pixel and size of every frame. PNG preserves transparency. BMP and PPM show clear pixels as black.
