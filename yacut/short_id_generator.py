import string
import random

SHORT_ID_MAX_LENGTH = 6
ID_CHARS = string.ascii_letters + string.digits


def get_unique_short_id(length=SHORT_ID_MAX_LENGTH):
    return ''.join(random.choices(ID_CHARS, k=length))
