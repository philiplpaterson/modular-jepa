import argparse

from modular_jepa.data import chexpert


def main() -> None:
    parser = argparse.ArgumentParser(description="Check CheXpert Plus access on Redivis")
    parser.add_argument("--sample", action="store_true", help="read up to 100 metadata rows")
    parser.add_argument("--image", choices=chexpert.PNG, help="decode one image from this split")
    args = parser.parse_args()

    print("Tables:", chexpert.list_tables())
    for name in (chexpert.REPORTS, *chexpert.PNG.values()):
        print(name, chexpert.get_schema(name))

    if args.sample:
        sample = chexpert.sample_metadata()
        print("Metadata sample shape:", sample.shape)
    if args.image:
        with chexpert.open_image(args.image) as image:
            print("Image size and mode:", image.size, image.mode)


if __name__ == "__main__":
    main()
