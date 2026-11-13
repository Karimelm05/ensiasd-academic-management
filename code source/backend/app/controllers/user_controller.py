from flask import jsonify
from app.models import User


def _format_user(user):
    return {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'type': user.type
    }


def get_all_users():
    try:
        users = User.query.all()
        users_data = [_format_user(user) for user in users]
        return jsonify(users_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_user_by_id(user_id):
    try:
        user = User.query.get(user_id)
        if user:
            return jsonify(_format_user(user)), 200
        return jsonify({'message': 'User not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500
