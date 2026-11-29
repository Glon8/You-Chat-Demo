import json
import threading
import time

from ..values import get_WS, cnt, get_ERR, set_ERR
# MESSAGES
from ..messages.update import update
from ..messages.add_pending import add_pending
# HELPERS
from ..helpers.err_pop import err_pop
from ..helpers.file_update import file_update
from ..helpers.get_dir import get_dir
# CODEC
from ..codec.data_decode import dt_decode


_KILL = threading.Event()
_OPEN_THREAD = None


example = '''
inner_package/trn_dt = {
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


def lnk_lst():
    # get a global value
    global _KILL
    # while _KILL is not true
    while not _KILL.is_set():
        # if no websocket > return
        if not get_WS():
            return

        try:
            # listen for incoming package
            package = get_WS().recv()
            # parse the package from JSON
            unload = json.loads(package)
            # create shorthand
            ul = unload

            req_type = ul.get('req_type')  # <===== NEW
            in_pkg = ul.get('trn_dt')  # <===== NEW
            meta = in_pkg.get('metadata', {})  # <===== NEW
            chunks = in_pkg.get('chunks', [])  # <===== NEW
            data = dt_decode(chunks[0].get('data'))  # <===== NEW verification required...
            pen_pkg = {"tm_stm": meta.get('tm_stm'), "data": data}  # <===== NEW

            # get package sender
            snd = ul.get("snd_id")
            # check is it a message call
            old = '''if ul.get("req_type") == 'msg':'''
            if req_type == 'msg':
                # if a request type is a message, pass to pending
                old='''add_pending(ul.get("snd_id"), ul.get("rcv_id"), ul.get('trn_dt'))'''
                add_pending(snd, ul.get("rcv_id"), pen_pkg)
            # check is it an update call
            elif req_type == 'upd':
                old = '''elif ul.get("req_type") == 'upd':'''
                # extract data
                old = '''dt = ul.get('trn_dt')'''
                # extract timestamp
                old='''ls_tm_stm = (dt.get('data') or {}).get('ls_tm_stm')'''
                print(f'[Link Listener:89]\r\n{data}')
                err_pop('break')
                ls_tm_stm = (data or {}).get('ls_tm_stm')
                # if there is a timestamp, send update in return
                if ls_tm_stm:
                    update(snd, ls_tm_stm)
                # extract sync_data
                old='''sync_data = (dt.get('data') or {}).get('dt_snc')'''
                sync_data = (data or {}).get('dt_snc')
                # if sync_data IS a list and ISNT empty > pass all the received messages to pending
                if isinstance(sync_data, list) and sync_data:
                    for msg in sync_data:
                        add_pending(msg.get("snd_id"), msg.get("rcv_id"), msg.get('trn_dt'))
            # check if a sender is in contacts, update its "last_seen" tag to now
            if snd in cnt:
                cnt[snd]['last_seen'] = time.time()
                # overwrite contacts - save
                file_update(get_dir(), 'contacts.json', cnt)
        except Exception as e:
            # inform
            if not get_ERR():
                set_ERR("[Current WebSocket not accessible]")

            err_pop("Link listener has been crashed")
            break


def listen():
    # get a global values
    global _KILL
    global _OPEN_THREAD
    # if there IS a websocket and there is NO open thread OR NO 'alive' threat
    if get_WS() and (_OPEN_THREAD is None or not _OPEN_THREAD.is_alive()):
        # set _KILL to false
        _KILL.clear()
        _OPEN_THREAD = threading.Thread(target=lnk_lst, daemon=True)
        # init the thread
        _OPEN_THREAD.start()


def dont_listen():
    # get a global values
    global _KILL
    global _OPEN_THREAD
    # if there IS open thread that IS 'alive'
    if _OPEN_THREAD is not None and _OPEN_THREAD.is_alive():
        # switch _KILL to true
        _KILL.set()
