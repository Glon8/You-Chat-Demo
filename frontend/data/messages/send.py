from ..values import op, cnt
# HELPERS
from ..helpers.err_pop import err_pop
from ..helpers.request_sender import request_sender


def snd():
    gnr = op.get("gnr")
    rcv = gnr.get("rcv_id")

    if not rcv:
        err_pop("No receiver has been selected")
        return

    if rcv not in cnt:
        err_pop("Unknown number check your contacts")
        return

    dt = input("message > ")

    _SENT = request_sender(rcv, "msg", dt)

    if not _SENT:
        # inform
        err_pop("Message has been STORED and NOT SENT")
