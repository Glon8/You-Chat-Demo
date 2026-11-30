def type_chunk(package):
    metadata_keys = {
        "tm_stm",
        "dt_type",
        "t_chunk",
        "i_chunk",
        "checksum",
        "pkg_id",
        "chk_lst"
    }

    chunk_keys = {
        "pkg_id",
        "dt_type",
        "i_chunk",
        "data"
    }

    keys = set(package.keys())

    if len(keys) == 6 or len(keys) == 4 and metadata_keys.issubset(keys) or chunk_keys.issubset(keys):
        return True

    return False
