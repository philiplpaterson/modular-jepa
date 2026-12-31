# modular-jepa
Modular JEPA project

## CheXpert Plus access

Use Python 3.14 and uv. Run `uv run main.py` to list tables and inspect the
report and PNG schemas for AIMI CheXpert Plus v1.0. On first access, follow
the SDK's browser sign-in prompt. For unattended runs, supply
`REDIVIS_API_TOKEN` through your environment.

Only run the following in an environment approved for reading the data.
The check prints dimensions and mode without displaying reports or images.

```sh
uv run main.py --sample --image valid
```

`--sample` reads up to 100 rows. Use `--image train` for a training image.
Redivis 0.23 loads the split's file index for a path lookup, so start with
the smaller validation split. Only one image is decoded. No archives are needed.

```python
import chexpert

rows = chexpert.sample_metadata(10)
with chexpert.open_image("valid") as image:
    print(image.size)
```

Pass an exact PNG index `file_name` as the second argument to open a specific
image. The sample and default image are independent. Report paths have not
been matched to PNG filenames yet.

Run offline tests with `uv run python -m unittest discover -s tests`.
Prefix that command with `REDIVIS_LIVE=1` to also read one metadata row and
one validation image. Keep credentials, clinical data and derivatives out of Git.
