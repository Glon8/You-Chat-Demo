import hashlib


def bin_hash(bin_data):
    b_hash = hashlib.sha3_256(bin_data)
    str_hash = b_hash.hexdigest()

    return str_hash
