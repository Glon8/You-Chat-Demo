import base64
import json


def dt_decode(encoded):
    bin_data = base64.b64decode(encoded)
    str_data = bin_data.decode("utf-8")
    data = json.loads(str_data)

    return data
