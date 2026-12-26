# MLX-Serve Batch Delete

A Python script that adds batch delete to the Library in [MLX-Serve](https://github.com/ddalcu/mlx-serve)'s web page.

The original page deletes one saved chat, image, video, or sound at a time.

This project is not affiliated with MLX-Serve.

**Status:** tested with MLX-Serve 26.12.6 on macOS 27.2, with the page open in Chromium on Windows 11.

## Features

- Delete every item that the current search, type, and server filters show.
- Select several items, or all that are shown, and delete them together.
- See how many items will be deleted, and of which types, before confirming.

## Requirements

- Python 3.9 or newer, with no extra packages. The Python in Apple's Command Line Tools works.
- MLX-Serve

## Usage

On the Mac that runs MLX-Serve:

```sh
python3 serve_page.py
```

Then open `http://127.0.0.1:11236` on the Mac. The script has to keep running, and it accepts connections only from the
Mac itself. To open the page on another computer, use an SSH tunnel:

```sh
ssh -L 11236:127.0.0.1:11236 your-mac
```

| Option | Default | Use |
|---|---|---|
| `--server` | `http://127.0.0.1:11234` | MLX-Serve's address |
| `--port` | `11236` | The port to listen on |

### Deleting several items

1. Go to **Library**. To narrow the list, search or choose a type or server.
2. Choose **Delete all** to delete everything shown, or check some items and choose **Delete selected**.
3. Check the number of items, then confirm.

Deleting can't be undone. **Export JSON** saves a backup of the whole Library first.

### With MLX-Serve Reference Images

[MLX-Serve Reference Images](https://github.com/Phunkyio/mlx-serve-reference-images) changes the same page in the same
way. To get both features, run its `serve_page.py`, then point this one at it:

```sh
python3 serve_page.py --server http://127.0.0.1:11235
```

## How it works

`serve_page.py` passes every request on to MLX-Serve and keeps no record of them. It changes only the web page, using
`page_patch.py`:

1. Add a checkbox to each item, and a row with **Select all**, **Delete selected**, and **Delete all**.
2. Drop an item from the selection when a search or filter hides it.
3. Delete the items in one database transaction, so either all of them are deleted or none are.

MLX-Serve itself is not changed. The script looks for exact pieces of the page's code. If one is missing or appears more
than once, it serves the original page.

## Tests

```sh
python -m unittest discover tests
```

The tests use a stand-in for MLX-Serve.

## Limits

- The changes match the page's minified code, so an MLX-Serve update can break them.
- The browser keeps a separate Library for each address, so items saved at MLX-Serve's own address don't show here.
- The added controls are in English only.

## License

[MIT](LICENSE)
