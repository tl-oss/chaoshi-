from flask import jsonify


def success_response(data=None, message='success', code=200):
    return jsonify({
        'code': code,
        'message': message,
        'data': data
    }), code


def error_response(message='error', code=400, data=None):
    return jsonify({
        'code': code,
        'message': message,
        'data': data
    }), code


def paginate_response(query, page=1, per_page=10, schema=None):
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    items = pagination.items
    if schema:
        items = schema.dump(items)

    return {
        'items': items,
        'total': pagination.total,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'pages': pagination.pages,
        'has_next': pagination.has_next,
        'has_prev': pagination.has_prev
    }
