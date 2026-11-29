import json

from ..values import op, get_WS
# HELPERS
from .err_pop import err_pop
# MESSAGES
from ..messages.package_packer import pkg_packer
from ..messages.add_pending import add_pending


def request_sender(rcv, request_type, data):
    old='def request_sender(request_type, data):'
    ws = get_WS()

    if ws is None or not ws.connected:
        err_pop(f'Request Sender Error: no websocket connection')
        return False

    if request_type not in ('cnn', 'dsc', 'msg', 'upd'):
        err_pop(f'Request Sender Error: request type mismatch ({request_type})')
        return False

    gnr = op.get('gnr', {})
    snd = gnr.get("snd_id")
    old='rcv=gnr.get("rcv_id")'

    if not gnr or not snd or not rcv:
        err_pop(f'Request Sender Error: general data missing')
        return False

    if request_type in ("cnn", "dsc"):
        payload = {
            "snd_id": snd,
            "req_type": request_type,
        }
    else:
        transfer_data = pkg_packer(data)

        if request_type == 'msg':
            pen_pkg = {"tm_stm": transfer_data['metadata']['tm_stm'], "data": data}  # <===== NEW

            add_pending(gnr.get("snd_id"), rcv, pen_pkg)  # <===== NEW

        payload = {
            "snd_id": snd,
            "rcv_id": rcv, # <<<<<<<<<<<<<<<<< REQUEST SENDER ISNT USED PROPERLY FOR UPDATE!
            "req_type": request_type,
            "trn_dt": transfer_data
        }

        print(f'[Request Sender:50]\r\n{payload}')

    try:
        ws.send(json.dumps(payload))
    except Exception as e:
        err_pop(f'Request Sender Error: failed to send ({e})')
        return False

    return True
