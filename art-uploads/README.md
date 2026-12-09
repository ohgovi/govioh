# Art upload folder

There is one folder per art page: `moods`, `abstract`, `people`, `miscellaneous`, and `ai` (which holds five section folders: `ai/cubes`, `ai/vehicles`, `ai/abstract`, `ai/experiments`, `ai/design`).
Every image anywhere inside a category folder becomes a piece, so you can upload single images **or whole folders**.

## Ways to add art (open the category folder on GitHub, then **Add file > Upload files**)

1. **Just images.** Drop `sunset.jpg` in. The file name becomes the title.
2. **One folder per piece.** Drag in a folder such as `sunset-over-the-river/` containing the image and, if you like, a text file (any name ending in `.txt`):

   ```
   Sunset over the river

   Caption text. Optional.
   ```

   Line 1 is the title, everything after it is the caption. With no text file, the folder name is the title.
3. **A whole folder of images.** Drag in a folder of images and each one becomes a piece (named after its file).

An image can also have its own text file with the same name (`sunset.jpg` + `sunset.txt`).
Dates are never shown. Pieces added most recently appear first in each category.

After you commit, the **Build site** workflow adds the pieces to their list, gives each its own page and includes them in Anything (about two minutes).
Art > **Show all** shows every piece from every category in a new random order each time it opens.

To remove a piece, delete its image (and its folder or text file). The `placeholder-01` … `placeholder-10` files are the placeholders.

Notes for uploading on GitHub in a browser: up to 100 files per upload, and each file under 25 MB. Folders and files whose names start with a dot are skipped. Resizing images to about 2000 pixels on the long side keeps pages quick.

Formats: JPG, PNG, WEBP, GIF, SVG, AVIF.
