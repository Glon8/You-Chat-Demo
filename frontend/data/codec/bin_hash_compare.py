from .data_encode import dt_encode
from .bin_hash import bin_hash


def c_bin_hash(checksum, data):
    bin_data = dt_encode(data)

    hashed = bin_hash(bin_data)

    return checksum == hashed
