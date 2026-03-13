"""Multi-format data loading for scientific datasets.

Supports CSV, HDF5, Parquet, and NumPy formats with automatic
format detection from file extensions.
"""

import os
from typing import Optional

import numpy as np
import pandas as pd


SUPPORTED_EXTENSIONS = {
    ".csv": "csv",
    ".h5": "hdf5",
    ".hdf5": "hdf5",
    ".parquet": "parquet",
    ".npy": "numpy",
    ".npz": "numpy",
}


def detect_format(filepath: str) -> str:
    """Detect the data format from the file extension.

    Parameters
    ----------
    filepath : str
        Path to the data file.

    Returns
    -------
    str
        Format identifier: 'csv', 'hdf5', 'parquet', or 'numpy'.

    Raises
    ------
    ValueError
        If the extension is not recognized.
    """
    _, ext = os.path.splitext(filepath.lower())
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file extension '{ext}'. "
            f"Supported: {list(SUPPORTED_EXTENSIONS.keys())}"
        )
    return SUPPORTED_EXTENSIONS[ext]


def load_data(
    filepath: str,
    fmt: Optional[str] = None,
    **kwargs,
) -> pd.DataFrame:
    """Load a dataset from file into a Pandas DataFrame.

    Parameters
    ----------
    filepath : str
        Path to the data file.
    fmt : str, optional
        Format override. If None, auto-detected from extension.
    **kwargs
        Additional keyword arguments passed to the reader.

    Returns
    -------
    pd.DataFrame

    Raises
    ------
    FileNotFoundError
        If the file does not exist.
    ValueError
        If the format is unsupported.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    if fmt is None:
        fmt = detect_format(filepath)

    if fmt == "csv":
        return pd.read_csv(filepath, **kwargs)

    if fmt == "hdf5":
        return pd.read_hdf(filepath, **kwargs)

    if fmt == "parquet":
        return pd.read_parquet(filepath, **kwargs)

    if fmt == "numpy":
        data = np.load(filepath, allow_pickle=False)
        if isinstance(data, np.ndarray):
            return pd.DataFrame(data)
        # .npz file — use the first array
        key = list(data.keys())[0]
        return pd.DataFrame(data[key])

    raise ValueError(f"Unsupported format: {fmt}")
