# fits_to_png_converter.py
from astropy.io import fits
import matplotlib.pyplot as plt
from io import BytesIO
import numpy as np
import os

def convert_latest_fits_to_png(fits_dir='WebPage/fits', output_dir='static/image'):
    fits_files = sorted(
        [f for f in os.listdir(fits_dir) if f.endswith('.fits')],
        key=lambda x: os.path.getmtime(os.path.join(fits_dir, x)),
        reverse=True
    )
    if not fits_files:
        return None

    latest_fits = os.path.join(fits_dir, fits_files[0])
    output_png = os.path.join(output_dir, 'latest.png')

    with fits.open(latest_fits) as hdul:
        data = hdul[0].data
        if data is not None:
            # 归一化
            data = np.nan_to_num(data)
            vmin, vmax = np.percentile(data, [5, 99.5])
            plt.imsave(output_png, data, cmap='gray', vmin=vmin, vmax=vmax)

    return 'latest.png'

def get_latest_fits_png_bytes(fits_dir='WebPage/fits'):
    fits_files = sorted(
        [f for f in os.listdir(fits_dir) if f.endswith('.fits')],
        key=lambda x: os.path.getmtime(os.path.join(fits_dir, x)),
        reverse=True
    )
    if not fits_files:
        return None, None

    latest_fits = os.path.join(fits_dir, fits_files[0])
    with fits.open(latest_fits) as hdul:
        data = hdul[0].data
        if data is not None:
            data = np.nan_to_num(data)
            vmin, vmax = np.percentile(data, [5, 99.5])

            buf = BytesIO()
            plt.imsave(buf, data, cmap='gray', format='png', vmin=vmin, vmax=vmax)
            buf.seek(0)
            return buf, os.path.getmtime(latest_fits)

    return None, None

