# Blog upload folder

Each `.txt` file in this folder becomes one entry on the Words page.

How a file looks:

```
My title in sentence case
30 November 2026

First paragraph. Leave an empty line between paragraphs.

Second paragraph.
```

- Line 1: the title.
- Line 2 (optional): the date, e.g. `30 November 2026` or `2026-11-30`. Leave it out and the upload date is used.
- Everything after that is the text. An empty line starts a new paragraph.
- The file name becomes the web address, e.g. `my-first-post.txt` becomes `words/my-first-post.html`.

To publish: upload the file here and commit. GitHub builds the entry page and adds it to the index within a minute or two.
To edit or delete an entry: edit or delete its text file. The newest date is shown first.

Entries added at the same time are listed in file-name order. A number at the start of a file name (like `03-the-smog.txt`) sets that order and is not shown in the web address.
