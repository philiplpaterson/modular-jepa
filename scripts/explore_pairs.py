"""Audit CheXpert Plus image/report associations on Redivis."""

import argparse
from pathlib import Path
from pprint import pprint

from modular_jepa.data import chexpert
from modular_jepa.data.pairs import explore_validation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true", help="aggregate both splits on Redivis")
    if parser.parse_args().summary:
        sql = Path(__file__).with_name("pair-audit.sql").read_text()
        counts = chexpert.dataset.query(sql).to_pandas_dataframe(progress=False)
        print(counts.set_index("split").T)
    else:
        _, stats = explore_validation()
        pprint(stats, sort_dicts=False)


if __name__ == "__main__":
    main()
