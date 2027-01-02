from modular_jepa.data.chexpert import dataset


if __name__ == "__main__":
    # Test code to play around with the CheXpert dataset
    png_train_table = dataset.table("png_train:s6cj")
    png_train_df = png_train_table.to_pandas_dataframe()
    print(png_train_df.columns)

    chexpert_labels_tbl = dataset.table("CheXpert Labels")
    chexpert_labels_df = chexpert_labels_tbl.to_pandas_dataframe()
    print(chexpert_labels_df.columns)

    # Now how should I organize the dataset...
    # Need to figure out how to associate the text reports with the text
