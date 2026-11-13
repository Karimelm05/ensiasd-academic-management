from flask import Blueprint, jsonify

main = Blueprint('main', __name__)


@main.route('/')
def index():
    return jsonify({"message": "Welcome to the Scheduler API!"})


@main.route('/health')
def health_check():
    return jsonify({"status": "UP"}), 200
