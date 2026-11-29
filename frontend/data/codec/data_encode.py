import json
import base64


def dt_encode(plain):
    str_data = json.dumps(plain)
    bin_data = str_data.encode('utf-8')
    bin64_data = base64.b64encode(bin_data)

    return bin64_data
