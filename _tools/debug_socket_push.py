from soundrts import config
config.mods = "aoe2"
from soundrts.lib.resource import res
res.set_mods("aoe2")
res.load_rules_and_ai()
from soundrts.batteries import asyncore
from soundrts.servermain import Server
from soundrts.version import compatibility_version
import socket, time

server = Server(["no_metaserver"], is_standalone=True, host="127.0.0.1", port=0)
server.login = "reproserver"
addr = server.socket.getsockname()[:2]
s = socket.create_connection(addr, 5)
s.setblocking(False)
# send login without reading greeting first
s.sendall(("login %s debug\n" % compatibility_version()).encode())
deadline = time.time()+2
buf=b""
while time.time()<deadline:
    asyncore.poll(0.01)
    try: d=s.recv(65536)
    except (BlockingIOError, OSError): d=b""
    if d: buf+=d
    if b"ok!" in buf: break
print("login buf", buf[:100])
print("clients", [(c.login, c.state.__class__.__name__) for c in server.clients])
if server.clients:
    server.clients[0].push("all_orders 1 host/ guest/\n")
    asyncore.poll(0.01)
    try: print("client got", s.recv(65536))
    except Exception as e: print("recv err", repr(e))
s.close(); server.close()
