import time

from ..codec.data_encode import dt_encode
from ..codec.bin_hash import bin_hash


example = '''
CHUNKING MESSAGE TRANSFER PROTOCOL:
inner_package/trn_dt = [
    {  # metadata
        "tm_stm",       < timestamp: message created
        "dt_type",      < data type
        "t_chunk",      < total chunks
        "i_chunk",      < chunks index
        "checksum",     < hashed checksum
        "pkg_id",       < package id <= hash(tm_stm + checksum)
        "chk_lst"       < check list
    },
    {  # chunk 1
        "pkg_id",       < package id <= hash(tm_stm + checksum)
        "dt_type",      < data type
        "i_chunk",      < chunks index
        "data"          < chunks binary data
    },
    ...
]

OR

SINGLE MESSAGE TRANSFER PROTOCOL:
inner_package/trn_dt = {
            "tm_stm",      < timestamp: message created
            "dt_type",     < data type
            "data"         < chunks binary data
}

optional data:

data = {
    'ls_tm_stm',        < timestamp: last seen
    'dt_snc'            < data to synchronise
}

OR

data = string
'''


def pkg_packer(data, chunk_size):
    pkg_wrapper_est = 512  # < 512KB - 1byte = 8bits = 1 ascii char
    sing_wrapper_est = 256  # < 256KB - 1byte = 8bits = 1 ascii char

    bin_data = dt_encode(data)

    encoded_data = bin_data.decode('ascii')

    if len(encoded_data) + pkg_wrapper_est + sing_wrapper_est <= chunk_size:  # 4KB - 1byte = 8bits = 1 ascii char
        return {
            # timestamp: message created
            "tm_stm": time.time(),
            # data type
            "dt_type": 't',
            # chunks binary data
            "data": encoded_data
        }

    checksum = bin_hash(bin_data)
    tm_stm = time.time()
    pkg_id = bin_hash(str(tm_stm) + checksum)

    package = [
        {   # metadata
            # timestamp: message created
            "tm_stm": tm_stm,
            # data type
            "dt_type": 't',
            # total chunks
            "t_chunk": 1 + len(encoded_data)/chunk_size,
            # chunks index
            "i_chunk": 0,
            # hashed checksum
            "checksum": checksum,
            # package id
            "pkg_id": pkg_id,
            # check list  <<<<<<<<<<<<< currently unavailable
            "chk_lst": []
        }
    ]

    for ind in range(0, len(encoded_data), chunk_size):
        chunk = {   # chunk
            # package id
            "pkg_id": pkg_id,
            # data type  <<<<<<<<<<<<< currently unavailable
            "dt_type": 't',
            # chunks index
            "i_chunk": len(package),
            # chunks binary data
            "data": encoded_data[ind:ind + chunk_size]
        }

        package.append(chunk)

    return package
