from __future__ import annotations

import multiprocessing
import os
from typing import Any

import numpy as np
from PIL import Image

from CCAgT_utils.utils import basename
from CCAgT_utils.utils import create_structure
from CCAgT_utils.utils import find_files
from CCAgT_utils.utils import get_traceback
from CCAgT_utils.utils import slide_from_filename


def image(input_path: str,
          output_path: str,
          h_quantity: int = 4,
          v_quantity: int = 4) -> int:
    im = np.asarray(Image.open(input_path))

    bn, ext = os.path.splitext(basename(input_path, with_extension=True))

    height, width = im.shape[:2]

    tile_h = height // v_quantity
    tile_w = width // h_quantity

    count = 1
    for y in range(0, height, tile_h):
        for x in range(0, width, tile_w):
            part = im[y:y + tile_h, x:x + tile_w]
            Image.fromarray(part).save(os.path.join(output_path, f'{bn}_{count}{ext}'),
                                       quality=100,
                                       subsampling=0)
            count += 1

    return count - 1


@get_traceback
def single_core_image_and_masks(image_filenames: dict[str, str],
                                mask_filenames: dict[str, str],
                                base_dir_output: str,
                                h_quantity: int = 4,
                                v_quantity: int = 4) -> tuple[int, int]:
    image_counter = 0
    mask_counter = 0
    for bn in image_filenames:
        image_counter += image(image_filenames[bn],
                               os.path.join(base_dir_output, 'images/', slide_from_filename(bn)),
                               h_quantity,
                               v_quantity)

        if bn in mask_filenames:
            mask_counter += image(mask_filenames[bn],
                                  os.path.join(base_dir_output, 'masks/', slide_from_filename(bn)),
                                  h_quantity,
                                  v_quantity)

    return (image_counter, mask_counter)


def images_and_masks(dir_images: str, dir_masks: str, dir_output: str,
    h_quantity: int=4, v_quantity: int=4, **kwargs: Any) ->None:
    """TODO: Implement this function"""
    # Find all image files
    image_files = find_files(dir_images)
    
    # Find all mask files
    mask_files = find_files(dir_masks)
    
    # Create output directory structure
    create_structure(dir_output)
    create_structure(os.path.join(dir_output, 'images'))
    create_structure(os.path.join(dir_output, 'masks'))
    
    # Create dictionaries mapping basenames to file paths
    image_filenames = {}
    for image_file in image_files:
        bn = basename(image_file, with_extension=False)
        image_filenames[bn] = image_file
    
    mask_filenames = {}
    for mask_file in mask_files:
        bn = basename(mask_file, with_extension=False)
        mask_filenames[bn] = mask_file
    
    # Process images and masks
    single_core_image_and_masks(image_filenames, mask_filenames, dir_output, h_quantity, v_quantity)
