import os
import re
import warnings
from pathlib import Path

from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError

MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_IMAGE_PIXELS = 40_000_000  # 40 million pixels

ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}
ALLOWED_IMAGE_FORMATS = {'JPEG', 'PNG', 'WEBP'}
ALLOWED_IMAGE_CONTENT_TYPES = {'image/jpeg', 'image/png', 'image/webp'}

ALLOWED_PDF_EXTENSIONS = {'pdf'}
ALLOWED_PDF_CONTENT_TYPES = {'application/pdf'}

_PDF_HEADER_RE = re.compile(rb'^%PDF-[12]\.[0-9]')
_DISALLOWED_SNIFF_PREFIXES = (
    b'<svg',
    b'<?xml',
    b'<!doctype',
    b'<html',
    b'<script',
    b'MZ',
    b'\x7fELF',
    b'#!',
)


def _is_existing_saved_file(uploaded_file):
    """Return True for already-saved FieldFile instances that were not newly uploaded."""
    return (
        not hasattr(uploaded_file, 'content_type')
        and bool(getattr(uploaded_file, '_committed', False))
    )


def _validate_filename(uploaded_file, allowed_extensions, label):
    raw_name = getattr(uploaded_file, 'name', '') or ''
    if not raw_name or '\x00' in raw_name:
        raise ValidationError(f'Invalid {label} filename.')
    if '..' in Path(raw_name.replace('\\', '/')).parts:
        raise ValidationError(f'Invalid {label} filename.')
    if raw_name != os.path.basename(raw_name.replace('\\', '/')) and not _is_existing_saved_file(uploaded_file):
        # Allow normal DRF/Django relative paths only for already-committed files.
        raise ValidationError(f'Invalid {label} filename.')
    extension = Path(raw_name).suffix.lower().lstrip('.')
    if extension not in allowed_extensions:
        allowed_display = ', '.join(sorted(ext.upper() for ext in allowed_extensions))
        raise ValidationError(f'{label} must have one of these extensions: {allowed_display}.')


def _validate_size(uploaded_file, label):
    size = getattr(uploaded_file, 'size', None)
    if size is None or size <= 0:
        raise ValidationError(f'{label} file is empty or invalid.')
    if size > MAX_UPLOAD_SIZE_BYTES:
        raise ValidationError(f'{label} must be smaller than 5 MB.')


def _has_disallowed_prefix(sample):
    stripped = sample.lstrip().lower()
    for prefix in _DISALLOWED_SNIFF_PREFIXES:
        if stripped.startswith(prefix.lower()):
            return True
    return False


def validate_uploaded_image(uploaded_file, label='Image'):
    """Validate extension, size, MIME type, and actual image content (JPG/PNG/WebP)."""
    if not uploaded_file or _is_existing_saved_file(uploaded_file):
        return uploaded_file

    _validate_filename(uploaded_file, ALLOWED_IMAGE_EXTENSIONS, label)
    _validate_size(uploaded_file, label)

    content_type = (getattr(uploaded_file, 'content_type', '') or '').split(';', 1)[0].strip().lower()
    if content_type and content_type not in ALLOWED_IMAGE_CONTENT_TYPES:
        raise ValidationError(f'{label} must be a JPG, PNG, or WebP image.')

    try:
        uploaded_file.seek(0)
        head = uploaded_file.read(64)
        if _has_disallowed_prefix(head):
            raise ValidationError(f'{label} content is not a valid image file.')
        uploaded_file.seek(0)
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(uploaded_file) as img:
                img_format = (img.format or '').upper()
                if img_format not in ALLOWED_IMAGE_FORMATS:
                    raise ValidationError(f'{label} must be a valid JPG, PNG, or WebP image.')
                if img.width <= 0 or img.height <= 0 or (img.width * img.height) > MAX_IMAGE_PIXELS:
                    raise ValidationError(
                        f'{label} exceeds the maximum allowed resolution of {MAX_IMAGE_PIXELS:,} pixels.'
                    )
                img.verify()
    except ValidationError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ValidationError(
            f'{label} exceeds the maximum allowed resolution of {MAX_IMAGE_PIXELS:,} pixels.'
        ) from exc
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as exc:
        raise ValidationError(f'{label} file is corrupted or not a valid image.') from exc
    finally:
        if hasattr(uploaded_file, 'seek'):
            uploaded_file.seek(0)

    return uploaded_file


def validate_uploaded_pdf(uploaded_file, label='Resume PDF'):
    """Validate extension, size, MIME type, PDF header, and basic PDF structure."""
    if not uploaded_file or _is_existing_saved_file(uploaded_file):
        return uploaded_file

    _validate_filename(uploaded_file, ALLOWED_PDF_EXTENSIONS, label)
    _validate_size(uploaded_file, label)

    content_type = (getattr(uploaded_file, 'content_type', '') or '').split(';', 1)[0].strip().lower()
    if content_type and content_type not in ALLOWED_PDF_CONTENT_TYPES:
        raise ValidationError(f'{label} must have content type application/pdf.')

    try:
        uploaded_file.seek(0)
        content = uploaded_file.read(MAX_UPLOAD_SIZE_BYTES + 1)
    finally:
        if hasattr(uploaded_file, 'seek'):
            uploaded_file.seek(0)

    if len(content) > MAX_UPLOAD_SIZE_BYTES:
        raise ValidationError(f'{label} must be smaller than 5 MB.')
    if _has_disallowed_prefix(content[:64]):
        raise ValidationError(f'{label} content is not a valid PDF file.')
    if not _PDF_HEADER_RE.match(content[:16]):
        raise ValidationError(f'{label} must be a valid PDF file.')

    tail = content[-1024:]
    if b'%%EOF' not in tail or (b'obj' not in content and b'endobj' not in content):
        raise ValidationError(f'{label} appears malformed or incomplete.')

    return uploaded_file
