# Art upload folder

There is one folder per art page: `moods`, `abstract`, `people`, `miscellaneous`.

To add a piece:

1. Open the right folder on GitHub → **Add file → Upload files**.
2. Upload the image, e.g. `sunset.jpg`.
3. Add a text file with the **same name**, e.g. `sunset.txt`:

   ```
   Sunset over the river
   30 November 2026

   Caption text. Optional.
   ```

   Line 1 is the title. Line 2 is an optional date. Everything after it is the caption.
   No text file? The file name becomes the title.
4. Commit. The **Build site** workflow adds the piece to its list, to its own single page and to Anything (about two minutes).

Newest pieces show first (by the date line, or by upload date).
To remove a piece, delete both its image and its text file. The `placeholder-01` … `placeholder-10` files are the placeholders.

Formats: JPG, PNG, WEBP, GIF, SVG, AVIF.
