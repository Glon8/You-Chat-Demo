import time

from ..codec.data_encode import dt_encode
from ..codec.bin_hash import bin_hash

example = '''
package = {
    "metadata": {
        "tm_stm",       < timestamp: message created
        "t_chunk",      < total chunks
        "checksum"      < hashed checksum
    },
    "chunks": [
        {
            "i_chunk",  < chunks index
            "data"      < chunks binary data
        },
        ...
    ]
}

optional data:

data = {
    'ls_tm_stm',        < timestamp: last seen
    'dt_snc'            < data to synchronise
}

OR

data = string
'''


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
