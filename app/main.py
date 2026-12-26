import socket
from flask import Blueprint, request, jsonify, render_template, redirect, url_for
from .. import db
from .models import Order

bp = Blueprint("main", __name__)
_tables_ready = False

def ensure_tables():
    global _tables_ready
    if not _tables_ready:
        db.create_all()
        _tables_ready = True

@bp.route("/health")
def health():
    return jsonify({"status": "healthy", "container": socket.gethostname()}), 200

# --- WEB UI CRUD ROUTES ---

# READ & CREATE
@bp.route("/", methods=["GET", "POST"])
@bp.route("/orders", methods=["GET", "POST"])
def web_orders():
    ensure_tables()
    if request.method == "POST":
        item = request.form.get("item", "").strip()
        quantity = int(request.form.get("quantity", 1))
        if item and quantity > 0:
            db.session.add(Order(item=item, quantity=quantity))
            db.session.commit()
        return redirect(url_for("main.web_orders"))

    orders = Order.query.order_by(Order.id.desc()).all()
    return render_template("index.html", orders=orders, host=socket.gethostname())

# UPDATE
@bp.route("/orders/<int:order_id>/update", methods=["POST"])
def web_update_order(order_id):
    ensure_tables()
    order = db.get_or_404(Order, order_id)
    item = request.form.get("item", "").strip()
    quantity = int(request.form.get("quantity", order.quantity))
    if item and quantity > 0:
        order.item = item
        order.quantity = quantity
        db.session.commit()
    return redirect(url_for("main.web_orders"))

# DELETE
@bp.route("/orders/<int:order_id>/delete", methods=["POST"])
def web_delete_order(order_id):
    ensure_tables()
    order = db.get_or_404(Order, order_id)
    db.session.delete(order)
    db.session.commit()
    return redirect(url_for("main.web_orders"))

# --- JSON REST API CRUD ROUTES ---

@bp.route("/api/orders", methods=["GET", "POST"])
def api_orders():
    ensure_tables()
    if request.method == "POST":
        data = request.get_json(force=True)
        new_order = Order(item=data["item"], quantity=int(data["quantity"]))
        db.session.add(new_order)
        db.session.commit()
        return jsonify(new_order.to_dict()), 201

    orders = Order.query.order_by(Order.id.desc()).all()
    return jsonify({
        "served_by": socket.gethostname(),
        "orders": [o.to_dict() for o in orders]
    })

@bp.route("/api/orders/<int:order_id>", methods=["PUT", "DELETE"])
def api_order_detail(order_id):
    ensure_tables()
    order = db.get_or_404(Order, order_id)
    if request.method == "PUT":
        data = request.get_json(force=True)
        order.item = data.get("item", order.item)
        order.quantity = int(data.get("quantity", order.quantity))
        db.session.commit()
        return jsonify(order.to_dict()), 200

    db.session.delete(order)
    db.session.commit()
    return jsonify({"deleted": order_id}), 200
