import unicodedata


def fold(value: str | None) -> str:
    """Shared normalization for SQLite comparisons and import duplicate checks."""
    return ' '.join(''.join(char for char in unicodedata.normalize('NFKD', value or '')
                            if not unicodedata.combining(char)).casefold().split())
