PARTS = {}


def part(id):
    def deco(fn): PARTS[id] = fn; return fn
    return deco
