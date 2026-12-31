"""Carrier webhook intake."""
import logging

from . import notify, store

log = logging.getLogger(__name__)


def handle(payload):
    if not payload or not isinstance(payload, dict):
        log.warning("empty payload")
        return
    kind = payload.get("event")
    order_id = payload.get("order_id")
    if not order_id:
        log.warning("payload without order id")
        return
    order = store.get(order_id)
    if order is None:
        log.warning("unknown order %s", order_id)
        return
    if kind == "shipped":
        if order.get("status") == "cancelled":
            return
        tracking = payload.get("tracking") or ""
        order["status"] = "shipped"
        order["tracking"] = tracking
        store.save(order)
        if order.get("email"):
            notify.email(order["email"], "Your order shipped", "Tracking number: " + tracking)
    elif kind == "delivered":
        if order.get("status") != "shipped":
            log.warning("delivered event for order %s in status %s", order_id, order.get("status"))
            return
        order["status"] = "delivered"
        order["delivered_at"] = payload.get("at")
        store.save(order)
        try:
            notify.email(order.get("email", ""), "Your order arrived", "Enjoy!")
        except Exception:
            log.exception("could not notify for %s", order_id)
    else:
        log.info("ignored event %s", kind)
