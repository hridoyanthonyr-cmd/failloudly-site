"""Pack Blender's frame PNGs into three-by-two WebP sheets for the scroll scene."""
from pathlib import Path
import sys
from PIL import Image, ImageFilter

source = Path(sys.argv[1])
output = Path(__file__).resolve().parents[1] / 'public' / 'workflow'
output.mkdir(exist_ok=True)
width, height = 880, 550
for group in range(14):
    sheet = Image.new('RGB', (3*width, 2*height))
    for cell in range(6):
        frame = group*6 + cell + 1
        with Image.open(source / f'frame-{frame:04}.png') as original:
            # Reduce low-sample grain before resizing and compressing the film.
            image = original.convert('RGB').filter(ImageFilter.MedianFilter(3))
            image = image.resize((width, height), Image.Resampling.LANCZOS)
        if frame == 1:
            image.save(output / 'poster.webp', quality=83, method=5)
        sheet.paste(image, ((cell%3)*width, (cell//3)*height))
    sheet.save(output / f'sequence-{group:02}.webp', quality=72, method=4)
