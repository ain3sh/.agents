"""Stand-in for the order service. Owned by another team."""
orders = {}
refunds = []
claims = []


def get(order_id):
    order = orders.get(order_id)
    return dict(order) if order else None


def save(order):
    orders[order["id"]] = dict(order)


def refund(order_id, amount):
    refunds.append((order_id, amount))


def open_claim(order_id, kind):
    claims.append((order_id, kind))
