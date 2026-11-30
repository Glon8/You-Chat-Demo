import time

from ..codec.data_encode import dt_encode
from ..codec.bin_hash import bin_hash


def pkg_packer(data):
    bin_data = dt_encode(data)

    checksum = bin_hash(bin_data)

    package = {
        "metadata": {
            # timestamp: message created
            "tm_stm": time.time(),
            # total chunks
            "t_chunk": 1,
            # hashed checksum
            "checksum": checksum
        },
        "chunks": []
    }

    chunk = {
        # chunks index
        "i_chunk": 1,
        # chunks binary data
        "data": bin_data.decode('ascii')
    }

    package['chunks'].append(chunk)

    return package
