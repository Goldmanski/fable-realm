"""Read and composite saved coloring works for their owning project."""
import base64
import binascii
from io import BytesIO

from PIL import Image, ImageChops, UnidentifiedImageError

MAX_WORKS = 150
MAX_ENCODED = 48_000_000


def project_colored_works(state):
    """Return scene-associated saved works; never mutate project state."""
    result = {}
    count = size = omitted = 0
    for book in state.get('books', []):
        for page in book.get('pages', []):
            source = page.get('source') or {}
            if source.get('kind') != 'scene':
                continue
            variants = {entry.get('id'): entry for entry in page.get('outline_variants', [])}
            for variant_id, layer in (page.get('color_layers') or {}).items():
                variant = variants.get(variant_id)
                if not variant or not isinstance(layer, dict):
                    continue
                try:
                    image = _composite(variant.get('image'), layer.get('image'))
                except (ValueError, OSError, UnidentifiedImageError, Image.DecompressionBombError):
                    continue
                if count >= MAX_WORKS or size + len(image) > MAX_ENCODED:
                    omitted += 1
                    continue
                key = ':'.join(str(x) for x in (book['id'], page['id'], variant_id))
                result.setdefault(str(source.get('id')), []).append({
                    'id': key, 'label': str(book.get('title') or 'Coloring book')[:100] + ' · ' + str(page.get('title') or 'Page')[:100],
                    'image': image, 'updatedAt': str(layer.get('updated_at') or ''),
                })
                count += 1
                size += len(image)
    return result, omitted


def _decode(value):
    prefix = 'data:image/png;base64,'
    if not isinstance(value, str) or not value.startswith(prefix) or len(value) > 11_200_000:
        raise ValueError('Invalid coloring image')
    try:
        raw = base64.b64decode(value[len(prefix):], validate=True)
    except (ValueError, binascii.Error) as error:
        raise ValueError('Invalid image encoding') from error
    with Image.open(BytesIO(raw)) as opened:
        if opened.format != 'PNG' or opened.width > 10000 or opened.height > 10000:
            raise ValueError('Invalid PNG dimensions')
        return opened.convert('RGBA')


def _composite(outline, layer):
    line = _decode(outline)
    color = _decode(layer)
    if color.width > 1200 or color.height > 1200:
        raise ValueError('Invalid color layer dimensions')
    line = line.resize(color.size, Image.Resampling.LANCZOS)
    white = Image.new('RGBA', color.size, 'white')
    white.alpha_composite(color)
    foreground = Image.new('RGBA', color.size, 'white')
    foreground.alpha_composite(line)
    result = ImageChops.multiply(white.convert('RGB'), foreground.convert('RGB'))
    with BytesIO() as output:
        result.save(output, 'PNG', optimize=True)
        return 'data:image/png;base64,' + base64.b64encode(output.getvalue()).decode('ascii')
