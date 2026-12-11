"""Pack the main film and optional instrument frames into browser-ready WebP sheets."""
from pathlib import Path
import sys
from PIL import Image, ImageFilter

public = Path(__file__).resolve().parents[1] / 'public'

def pack(source, destination, name, size, columns, rows, groups):
    destination.mkdir(exist_ok=True)
    for group in range(groups):
        pack_sheet(source, destination, name, size, columns, rows, group)

def pack_sheet(source, destination, name, size, columns, rows, group):
    sheet = Image.new('RGB', (columns * size[0], rows * size[1]))
    for cell in range(columns * rows):
        frame = group * columns * rows + cell + 1
        with Image.open(source / f'frame-{frame:04}.png') as original:
            image = original.convert('RGB')
        # Keep fine print legible while reducing fine-grained noise on the studio floor.
        clean = image.filter(ImageFilter.MedianFilter(3))
        image = Image.blend(clean, image, .18)
        if frame == 1:
            poster = image.resize((1440,900) if name is None else (900,600), Image.Resampling.LANCZOS)
            poster.save(destination / (f'{name}.webp' if name else 'poster.webp'), quality=88, method=5)
        image = image.resize(size, Image.Resampling.LANCZOS)
        image = image.filter(ImageFilter.UnsharpMask(radius=.8, percent=70, threshold=4))
        sheet.paste(image, ((cell % columns) * size[0], (cell // columns) * size[1]))
    target = f'{name}-motion.webp' if name else f'sequence-{group:02}.webp'
    sheet.save(destination / target, quality=80, method=4)

if __name__ == '__main__':
    source = Path(sys.argv[1])
    if len(sys.argv) > 2 and sys.argv[2] == 'instruments':
        for name in ('connector', 'archive', 'gauge', 'talk'):
            pack(source / name, public / 'studio', name, (720,480), 4,3,1)
    else:
        pack(source, public / 'workflow', None, (1280,800), 3,2,14)
