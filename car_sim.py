import hashlib
import sys

NODES = [3, 9, 17, 25]
M = 5
REGION = {3: "D-A", 9: "D-A", 17: "D-B", 25: "D-B"}
ROOT = "Gốc"


def chord_key(cid):
    return int(hashlib.sha1(cid.encode()).hexdigest(), 16) % (2 ** M)


def successor(key):
    return next((n for n in NODES if n >= key), NODES[0])


def next_node(n):
    return NODES[(NODES.index(n) + 1) % len(NODES)]


class Network:
    def __init__(self):
        self.local = {n: {} for n in NODES}
        self.forward = {n: {} for n in NODES}
        self.home_table = {n: {} for n in NODES}
        self.dht = {n: {} for n in NODES}
        self.tree = {d: {} for d in (ROOT, "D-A", "D-B")}
        self.home, self.where, self.seq = {}, {}, 0

    def _address(self, node):
        self.seq += 1
        return f"10.0.{node}.{self.seq}"

    def _publish(self, cid, node):
        addr = self._address(node)
        self.local[node][cid] = addr
        self.home_table[self.home[cid]][cid] = (node, addr)
        self.dht[successor(chord_key(cid))][cid] = (node, addr)
        self.tree[REGION[node]][cid] = node
        self.tree[ROOT][cid] = REGION[node]
        self.where[cid] = node
        return addr

    def add(self, cid, node):
        if cid in self.where or node not in NODES:
            raise ValueError("ID đã tồn tại hoặc nút không hợp lệ")
        self.home[cid] = node
        return self._publish(cid, node)

    def move(self, cid, new):
        old = self.where[cid]
        if new not in NODES or new == old:
            raise ValueError("Nút đích không hợp lệ")
        del self.local[old][cid]
        self.forward[old][cid] = new
        self.forward[new].pop(cid, None)
        if REGION[old] != REGION[new]:
            del self.tree[REGION[old]][cid]
        return self._publish(cid, new)


    def broadcast(self, cid, src):
        path = [n for n in NODES if n != src]
        return path, self.local[self.where[cid]][cid]

    def multicast(self, cid, src, group=(9, 17)):
        path = [n for n in group if n != src]
        if not any(cid in self.local[n] for n in path):
            path += [n for n in NODES if n != src and n not in path]
        return path, self.local[self.where[cid]][cid]

    def forwarding(self, cid, src):
        cur = self.home[cid]
        path = [cur]
        while cid not in self.local[cur]:
            cur = self.forward[cur][cid]
            path.append(cur)
        return path, self.local[cur][cid]

    def home_based(self, cid, src):
        h = self.home[cid]
        node, addr = self.home_table[h][cid]
        return [h, node], addr

    def chord(self, cid, src):
        owner, cur, path = successor(chord_key(cid)), src, []
        while cur != owner:
            cur = next_node(cur)
            path.append(cur)
        node, addr = self.dht[owner][cid]
        return path + [node], addr

    def hierarchical(self, cid, src):
        d = REGION[src]
        if cid in self.tree[d]:
            node = self.tree[d][cid]
            path = [d, node]
        else:
            target = self.tree[ROOT][cid]
            node = self.tree[target][cid]
            path = [d, ROOT, target, node]
        return path, self.local[node][cid]

    def find(self, method, cid, src):
        if cid in self.local[src]:
            return [], self.local[src][cid], 0
        path, addr = METHODS[method](self, cid, src)
        path = [x for i, x in enumerate(path) if i == 0 or x != path[i - 1]]
        return path, addr, len(set(path) - {src})


METHODS = {
    "Broadcast": Network.broadcast, "Multicast{9,17}": Network.multicast,
    "Forwarding": Network.forwarding, "Home-based": Network.home_based,
    "Chord": Network.chord, "Hierarchical": Network.hierarchical,
}


def label(x):
    return f"N{x}" if isinstance(x, int) else x


def show_search(net, cid, src):
    print(f"\n  Tìm {cid} từ N{src}:")
    for name in METHODS:
        path, addr, count = net.find(name, cid, src)
        arrow = ", " if name.startswith(("Broad", "Multi")) else " → "
        route = arrow.join(map(label, path)) or "tại chỗ"
        print(f"    {name:<16} [{route}] => {addr} | số nút liên hệ: {count}")


def init():
    net = Network()
    for cid, node in (("XE01", 3), ("XE02", 9), ("XE03", 17), ("XE04", 25)):
        net.add(cid, node)
    return net


def demo():
    net, cid = init(), "XE01"
    print(f"Khóa Chord của {cid}: {chord_key(cid)}, do N{successor(chord_key(cid))} quản lý")
    totals = {m: [] for m in METHODS}
    for node in (None, 9, 17, 25):
        if node:
            print(f"\n=== {cid} di chuyển N{net.where[cid]} → N{node}; địa chỉ mới {net.move(cid, node)}")
        else:
            print(f"\n=== {cid} đang ở N3; địa chỉ {net.local[3][cid]}")
        show_search(net, cid, 9)
        if node:
            for m in METHODS:
                totals[m] += [net.find(m, cid, s)[2] for s in NODES]
    print("\nSố nút liên hệ sau 3 lần di chuyển (hỏi từ cả 4 nút): trung bình / lớn nhất")
    for m, v in totals.items():
        print(f"  {m:<16} {sum(v) / len(v):.2f} / {max(v)}")


def menu():
    net = init()
    while True:
        try:
            cmd = input("\nlist | add ID NÚT | move ID NÚT | find ID NÚT_HỎI | quit > ").split()
            if not cmd:
                continue
            if cmd[0] == "quit":
                return
            if cmd[0] == "list":
                for c, n in net.where.items():
                    print(f"  {c}: N{n}, {net.local[n][c]}, nút gốc N{net.home[c]}")
            elif cmd[0] in ("add", "move"):
                print("  Địa chỉ:", getattr(net, cmd[0])(cmd[1], int(cmd[2])))
            elif cmd[0] == "find":
                show_search(net, cmd[1], int(cmd[2]))
            else:
                print("  Lệnh không hợp lệ")
        except EOFError:
            return
        except (ValueError, KeyError, IndexError) as e:
            print("  Lỗi:", e)


if __name__ == "__main__":
    menu() if "--menu" in sys.argv else demo()
