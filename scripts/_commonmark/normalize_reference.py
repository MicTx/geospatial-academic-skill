"""Normalize link labels using the runtime Unicode data."""


def normalize_reference(string):
    return ' '.join(string[1:-1].split()).casefold()
