"""
Timetable Generation Routes
Manages AI-powered timetable generation
"""
from flask import Blueprint
from app.controllers.admin import timetable_generation_controller

timetable_generation_bp = Blueprint(
    'timetable_generation',
    __name__,
    url_prefix='/timetable-generation'
)


@timetable_generation_bp.route('/requests', methods=['GET'])
def get_generation_requests():
    """Get all generation requests"""
    return timetable_generation_controller.get_all_generation_requests()


@timetable_generation_bp.route('/requests/<int:request_id>', methods=['GET'])
def get_generation_request(request_id):
    """Get generation request by ID with logs"""
    return timetable_generation_controller.get_generation_request_by_id(request_id)


@timetable_generation_bp.route('/professor/<int:professor_id>/requests', methods=['GET'])
def get_professor_generation_requests(professor_id):
    """Get generation requests for a specific professor"""
    return timetable_generation_controller.get_generation_request_by_professor_id(professor_id)


@timetable_generation_bp.route('/requests', methods=['POST'])
def create_generation_request():
    """Create and start new timetable generation"""
    return timetable_generation_controller.create_generation_request()


@timetable_generation_bp.route('/requests/<int:request_id>/cancel', methods=['POST'])
def cancel_generation(request_id):
    """Cancel a running generation"""
    return timetable_generation_controller.cancel_generation(request_id)


@timetable_generation_bp.route('/<string:generation_id>', methods=['DELETE'])
def delete_generation_request(generation_id):
    """Delete a generation request and all related data"""
    return timetable_generation_controller.delete_generation_request(generation_id)


@timetable_generation_bp.route('/<string:generation_id>/schedules', methods=['GET'])
def get_generated_schedules(generation_id):
    """Get all schedules for a generation"""
    return timetable_generation_controller.get_generated_schedules(generation_id)


@timetable_generation_bp.route('/schedules/professor/<int:professor_id>', methods=['GET'])
def get_professor_schedules(professor_id):
    """Get all schedules for a specific professor"""
    return timetable_generation_controller.get_schedules_by_professor(professor_id)


@timetable_generation_bp.route('/schedules/student/<int:student_id>', methods=['GET'])
def get_student_schedules(student_id):
    """Get all schedules for a specific student"""
    return timetable_generation_controller.get_schedules_by_student(student_id)


@timetable_generation_bp.route('/<string:generation_id>/conflicts', methods=['GET'])
def get_generation_conflicts(generation_id):
    """Get all conflicts for a generation"""
    return timetable_generation_controller.get_generation_conflicts(generation_id)


@timetable_generation_bp.route('/<string:generation_id>/statistics', methods=['GET'])
def get_generation_statistics(generation_id):
    """Get statistics for a generation"""
    return timetable_generation_controller.get_timetable_statistics(generation_id)


@timetable_generation_bp.route('/<string:generation_id>/publish', methods=['POST'])
def publish_timetable(generation_id):
    """Publish timetable to all users"""
    return timetable_generation_controller.publish_timetable(generation_id)


@timetable_generation_bp.route('/schedules/<int:schedule_id>', methods=['PUT'])
def update_schedule(schedule_id):
    """Manually update a schedule"""
    return timetable_generation_controller.update_schedule(schedule_id)


@timetable_generation_bp.route('/schedules/<int:schedule_id>', methods=['DELETE'])
def delete_schedule(schedule_id):
    """Delete a schedule"""
    return timetable_generation_controller.delete_schedule(schedule_id)


@timetable_generation_bp.route('/conflicts/<int:conflict_id>/resolve', methods=['POST'])
def resolve_conflict(conflict_id):
    """Manually resolve a conflict"""
    return timetable_generation_controller.resolve_conflict(conflict_id)


@timetable_generation_bp.route('/<string:generation_id>/conflicts/auto-resolve', methods=['POST'])
def auto_resolve_conflicts(generation_id):
    """Auto-resolve all conflicts for a generation"""
    return timetable_generation_controller.auto_resolve_all_conflicts(generation_id)
