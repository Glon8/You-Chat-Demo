import json

from ..values import op, get_WS
# HELPERS
from .err_pop import err_pop
# MESSAGES
from ..messages.package_packer import pkg_packer
from ..messages.add_pending import add_pending


def request_sender(rcv, request_type, data):
    ws = get_WS()

    if ws is None or not ws.connected:
        err_pop(f'Request Sender Error: no websocket connection')
        return False

    if request_type not in ('cnn', 'dsc', 'msg', 'upd'):
        err_pop(f'Request Sender Error: request type mismatch ({request_type})')
        return False

    gnr = op.get('gnr', {})
    snd = gnr.get("snd_id")

    if not gnr or not snd or not rcv:
        err_pop(f'Request Sender Error: general data missing')
        return False

    if request_type in ("cnn", "dsc"):
        payload = {
            "snd_id": snd,
            "req_type": request_type,
        }
    else:
        chunk_size = 4096  # < 4KB - 1byte = 8bits = 1 ascii char

        transfer_data = pkg_packer(data, chunk_size)  # < doesn't know which data type it gets!

        if request_type == 'msg':
            pen_pkg = {"tm_stm": transfer_data['tm_stm'], "data": data}

            add_pending(gnr.get("snd_id"), rcv, pen_pkg)

        payload = {
            "snd_id": snd,
            "rcv_id": rcv,
            "req_type": request_type,
            "trn_dt": transfer_data
        }

    try:
        str_payload = json.dumps(payload)

        if request_type in ("cnn", "dsc") or len(str_payload) <= 4096:
            ws.send(str_payload)
        else:
            err_pop('sending in a few chunks')
    except Exception as e:
        err_pop(f'Request Sender Error: failed to send ({e})')
        return False

    return True
