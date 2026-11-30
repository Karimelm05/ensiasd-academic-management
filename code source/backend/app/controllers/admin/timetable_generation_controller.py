"""
Timetable Generation Controller
Manages AI-powered timetable generation requests and operations
"""
from flask import request, jsonify
from app import db
from app.models import (
    TimetableGenerationRequest,
    TimetableGenerationDetailLog,
    Schedule,
    ScheduleConflict,
    AcademicSession,
    Major,
    Notification,
    Professor,
    Student,
    Classroom,
)
from app.services.advanced_timetable_generator import AdvancedTimetableGenerator
from datetime import datetime, date, timedelta
import uuid
import json
import threading
import logging

logger = logging.getLogger(__name__)


def get_all_generation_requests():
    """Get all timetable generation requests"""
    try:
        requests_query = db.session.query(TimetableGenerationRequest).order_by(
            TimetableGenerationRequest.created_at.desc()
        ).all()
        
        result = []
        for req in requests_query:
            # Parse selected_majors JSON and get major names
            major_names = []
            try:
                if req.selected_majors:
                    major_ids = json.loads(req.selected_majors)
                    if isinstance(major_ids, list):
                        for major_id in major_ids:
                            major = db.session.query(Major).get(int(major_id))
                            if major:
                                major_names.append(major.name)
                    elif major_ids == 'all':
                        major_names = ['All Majors']
            except (json.JSONDecodeError, ValueError):
                major_names = ['Unknown']
            
            # Get logs for this request
            logs = db.session.query(TimetableGenerationDetailLog).filter_by(
                generation_request_id=req.id
            ).order_by(TimetableGenerationDetailLog.created_at).all()
            
            logs_data = [{
                'id': log.id,
                'step_name': log.step_name,
                'step_status': log.step_status,
                'message': log.message,
                'details': json.loads(log.details) if log.details else None,
                'created_at': log.created_at.isoformat() if log.created_at else None
            } for log in logs]
            
            result.append({
                'id': req.id,
                'generation_id': req.generation_id,
                'academic_session_id': req.academic_session_id,
                'academic_session_name': req.academic_session.name if req.academic_session else None,
                'selected_majors': major_names,
                'selected_majors_raw': req.selected_majors,
                'generation_mode': req.generation_mode,
                'algorithm_choice': req.algorithm_choice,
                'priority_mode': req.priority_mode,
                'status': req.status,
                'total_schedules_created': req.total_schedules_created,
                'conflicts_resolved': req.conflicts_resolved,
                'unresolved_conflicts': req.unresolved_conflicts,
                'success_rate': req.success_rate,
                'generation_time_seconds': req.generation_time_seconds,
                'error_message': req.error_message,
                'initiated_by': req.initiated_by.user.name if req.initiated_by else None,
                'started_at': req.started_at.isoformat() if req.started_at else None,
                'completed_at': req.completed_at.isoformat() if req.completed_at else None,
                'created_at': req.created_at.isoformat() if req.created_at else None,
                'logs': logs_data
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_generation_request_by_id(request_id):
    """Get generation request by ID with detailed logs"""
    try:
        gen_request = db.session.query(TimetableGenerationRequest).get(request_id)
        
        if not gen_request:
            return jsonify({'error': 'Generation request not found'}), 404
        
        # Get logs
        logs = db.session.query(TimetableGenerationDetailLog).filter_by(
            generation_request_id=request_id
        ).order_by(TimetableGenerationDetailLog.created_at).all()
        
        logs_data = [{
            'id': log.id,
            'step_name': log.step_name,
            'step_status': log.step_status,
            'message': log.message,
            'details': json.loads(log.details) if log.details else None,
            'created_at': log.created_at.isoformat() if log.created_at else None
        } for log in logs]
        
        return jsonify({
            'id': gen_request.id,
            'generation_id': gen_request.generation_id,
            'academic_session_id': gen_request.academic_session_id,
            'academic_session_name': gen_request.academic_session.name if gen_request.academic_session else None,
            'selected_majors': gen_request.selected_majors,
            'generation_mode': gen_request.generation_mode,
            'algorithm_choice': gen_request.algorithm_choice,
            'priority_mode': gen_request.priority_mode,
            'status': gen_request.status,
            'total_schedules_created': gen_request.total_schedules_created,
            'conflicts_resolved': gen_request.conflicts_resolved,
            'unresolved_conflicts': gen_request.unresolved_conflicts,
            'success_rate': gen_request.success_rate,
            'generation_time_seconds': gen_request.generation_time_seconds,
            'error_message': gen_request.error_message,
            'logs': logs_data,
            'started_at': gen_request.started_at.isoformat() if gen_request.started_at else None,
            'completed_at': gen_request.completed_at.isoformat() if gen_request.completed_at else None,
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def create_generation_request():
    """Create a new timetable generation request and start generation"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['academic_session_id', 'generation_mode', 'priority_mode']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Generate unique ID
        generation_id = str(uuid.uuid4())
        
        # Handle major_id field (convert to selected_majors for compatibility)
        if 'major_id' in data and data['major_id']:
            selected_majors = json.dumps([data['major_id']])
        else:
            selected_majors = json.dumps(data.get('selected_majors', 'all'))
        
        # Create request record
        gen_request = TimetableGenerationRequest(
            generation_id=generation_id,
            academic_session_id=data['academic_session_id'],
            selected_majors=selected_majors,
            generation_mode=data['generation_mode'],
            algorithm_choice=data.get('algorithm_choice', 'or_tools'),
            priority_mode=data['priority_mode'],
            status='queued',
            initiated_by_admin_id=data.get('initiated_by_admin_id')
        )
        
        db.session.add(gen_request)
        db.session.commit()
        
        # Start generation in background thread with app context
        from flask import current_app
        app = current_app._get_current_object()
        
        thread = threading.Thread(
            target=run_generation,
            args=(gen_request.id, app)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'message': 'Timetable generation started',
            'generation_id': generation_id,
            'request_id': gen_request.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def run_generation(request_id, app):
    """Background task to run generation"""
    # Push application context for database operations
    with app.app_context():
        try:
            generator = AdvancedTimetableGenerator(request_id)
            result = generator.generate()
            logger.info("Generation completed: %s", result)
        except Exception as e:
            logger.error("Generation failed: %s", str(e), exc_info=True)
            db.session.rollback()
            try:
                gen_req = db.session.query(TimetableGenerationRequest).get(request_id)
                if gen_req:
                    gen_req.status = 'failed'
                    gen_req.error_message = str(e)
                    gen_req.completed_at = datetime.now()
                    db.session.commit()
            except Exception as commit_err:
                db.session.rollback()
                logger.error("Failed to record generation failure in database: %s", str(commit_err))


def get_generated_schedules(generation_id):
    """Get all schedules for a generation"""
    try:
        schedules = db.session.query(Schedule).filter_by(
            generation_id=generation_id
        ).all()
        
        result = []
        for schedule in schedules:
            pme = schedule.professor_module_element
            professor = pme.professor if pme else None
            module_element = pme.module_element if pme else None
            module = module_element.module if module_element else None
            
            # Calculate group name from major (through module)
            group_name = "All"
            if module and module.major:
                group_name = module.major.name
            
            # Determine professor name - check for placeholder or real professor
            professor_name = "TBD (À affecter)"
            if professor and professor.user:
                professor_name = professor.user.name
            elif hasattr(pme, '_is_placeholder') and pme._is_placeholder:
                professor_name = "TBD (À affecter)"
            
            # Handle time fields - check both new fields and legacy 'time' field
            start_time_str = None
            end_time_str = None
            
            if schedule.start_time:
                start_time_str = schedule.start_time.strftime('%H:%M')
            if schedule.end_time:
                end_time_str = schedule.end_time.strftime('%H:%M')
            
            # Fallback to parsing legacy 'time' field if new fields are empty
            if not start_time_str and schedule.time:
                parts = schedule.time.split('-')
                if len(parts) == 2:
                    start_time_str = parts[0].strip()
                    end_time_str = parts[1].strip()
            
            result.append({
                'id': schedule.id,
                'date': schedule.date.isoformat() if schedule.date else None,
                'start_time': start_time_str,
                'end_time': end_time_str,
                'session_type': schedule.session_type,
                'professor_id': professor.id if professor else None,
                'professor_name': professor_name,
                'module_id': module.id if module else None,
                'module_name': module.name if module else None,
                'module_code': module.code if module else None,
                'classroom_id': schedule.room_id,
                'classroom_name': schedule.room.name if schedule.room else None,
                'group_name': group_name,
                'status': schedule.status,
                'confidence_score': schedule.confidence_score,
                'is_generated_by_ai': schedule.is_generated_by_ai,
                'manual_override': schedule.manual_override,
                'lock_status': schedule.lock_status,
                'needs_professor': professor is None or not professor.user
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_generation_conflicts(generation_id):
    """Get all conflicts for a generation with detailed information"""
    try:
        # Get all schedules for this generation
        schedules = db.session.query(Schedule).filter_by(
            generation_id=generation_id
        ).all()
        
        schedule_ids = [s.id for s in schedules]
        
        # Get conflicts where resolution_status is 'pending'
        conflicts = db.session.query(ScheduleConflict).filter(
            ScheduleConflict.schedule_id.in_(schedule_ids),
            ScheduleConflict.resolution_status == 'pending'
        ).all()
        
        result = []
        for conflict in conflicts:
            schedule = conflict.schedule
            conflicting = conflict.conflicting_schedule
            
            # Get detailed info for both schedules
            schedule_info = None
            if schedule:
                pme = schedule.professor_module_element
                module_elem = pme.module_element if pme else None
                module = module_elem.module if module_elem else None
                professor = pme.professor if pme else None
                
                schedule_info = {
                    'id': schedule.id,
                    'date': schedule.date.isoformat() if schedule.date else None,
                    'time': schedule.time,
                    'start_time': schedule.start_time.strftime('%H:%M') if schedule.start_time else None,
                    'end_time': schedule.end_time.strftime('%H:%M') if schedule.end_time else None,
                    'session_type': pme.type if pme else None,
                    'module_name': module.name if module else 'Unknown',
                    'module_code': module.code if module else 'N/A',
                    'professor_name': professor.user.name if professor and professor.user else 'TBD',
                    'room_name': schedule.room.name if schedule.room else 'N/A',
                    'room_id': schedule.room_id
                }
            
            conflicting_info = None
            if conflicting:
                pme2 = conflicting.professor_module_element
                module_elem2 = pme2.module_element if pme2 else None
                module2 = module_elem2.module if module_elem2 else None
                professor2 = pme2.professor if pme2 else None
                
                conflicting_info = {
                    'id': conflicting.id,
                    'date': conflicting.date.isoformat() if conflicting.date else None,
                    'time': conflicting.time,
                    'start_time': conflicting.start_time.strftime('%H:%M') if conflicting.start_time else None,
                    'end_time': conflicting.end_time.strftime('%H:%M') if conflicting.end_time else None,
                    'session_type': pme2.type if pme2 else None,
                    'module_name': module2.name if module2 else 'Unknown',
                    'module_code': module2.code if module2 else 'N/A',
                    'professor_name': professor2.user.name if professor2 and professor2.user else 'TBD',
                    'room_name': conflicting.room.name if conflicting.room else 'N/A',
                    'room_id': conflicting.room_id
                }
            
            result.append({
                'id': conflict.id,
                'conflict_type': conflict.conflict_type,
                'severity': conflict.severity,
                'description': conflict.description,
                'resolution_status': conflict.resolution_status,
                'schedule': schedule_info,
                'conflicting_schedule': conflicting_info,
                'resolved_at': conflict.resolved_at.isoformat() if conflict.resolved_at else None,
                'suggested_resolutions': get_conflict_resolution_suggestions(conflict, schedule, conflicting)
            })
        
        return jsonify({
            'total': len(result),
            'conflicts': result
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_conflict_resolution_suggestions(conflict, schedule1, schedule2):
    """Generate AI-powered resolution suggestions"""
    suggestions = []
    
    if conflict.conflict_type == 'classroom_double_booking':
        # Suggest alternative rooms
        available_rooms = db.session.query(Classroom).filter(
            Classroom.id != schedule1.room_id
        ).limit(3).all()
        
        for room in available_rooms:
            suggestions.append({
                'type': 'change_room',
                'schedule_id': schedule1.id,
                'new_room_id': room.id,
                'new_room_name': room.name,
                'description': f"Move to {room.name} (Capacity: {room.capacity})"
            })
    
    elif conflict.conflict_type == 'professor_double_booking':
        # Suggest time shifts
        suggestions.extend([
            {
                'type': 'shift_time',
                'schedule_id': schedule1.id,
                'shift_hours': 2,
                'description': "Shift session 2 hours later"
            },
            {
                'type': 'shift_time',
                'schedule_id': schedule2.id,
                'shift_hours': 2,
                'description': "Shift conflicting session 2 hours later"
            },
            {
                'type': 'change_day',
                'schedule_id': schedule1.id,
                'description': "Move to next available day"
            }
        ])
    
    # Always offer manual resolution
    suggestions.append({
        'type': 'manual',
        'description': "Resolve manually in schedule editor"
    })
    
    return suggestions


def resolve_conflict(conflict_id):
    """Resolve a specific conflict using selected strategy or manual input"""
    try:
        raw_body = request.get_data(cache=True)
        data = request.get_json(silent=True)
        if not raw_body.strip() or data is None:
            return jsonify({'error': 'Request body is required'}), 400
        
        conflict = db.session.query(ScheduleConflict).get(conflict_id)
        if not conflict:
            return jsonify({'error': 'Conflict not found'}), 404
        
        strategy = data.get('strategy')
        params = data.get('params', {})
        
        if strategy and strategy != 'manual':
            schedule = conflict.schedule
            if not schedule:
                return jsonify({'error': 'Schedule not found'}), 404
            
            if strategy == 'change_room':
                new_room_id = params.get('new_room_id')
                if not new_room_id:
                    return jsonify({'error': 'new_room_id is required for change_room strategy'}), 400
                schedule.room_id = new_room_id
                conflict.resolution_status = 'auto_resolved'
                conflict.resolution_notes = f"Room changed to ID {new_room_id}"
                
            elif strategy == 'shift_time':
                shift_hours = params.get('shift_hours', 2)
                schedule.start_time = (datetime.combine(date.today(), schedule.start_time) + 
                                      timedelta(hours=shift_hours)).time()
                schedule.end_time = (datetime.combine(date.today(), schedule.end_time) + 
                                    timedelta(hours=shift_hours)).time()
                schedule.time = f"{schedule.start_time.strftime('%H:%M')} - {schedule.end_time.strftime('%H:%M')}"
                conflict.resolution_status = 'auto_resolved'
                conflict.resolution_notes = f"Time shifted by {shift_hours} hours"
                
            elif strategy == 'change_day':
                schedule.date = schedule.date + timedelta(days=1)
                conflict.resolution_status = 'auto_resolved'
                conflict.resolution_notes = "Moved to next day"
                
            elif strategy == 'delete_schedule':
                _release_partner_conflicts(schedule.id)
                db.session.delete(schedule)
                conflict.resolution_status = 'auto_resolved'
                conflict.resolution_notes = "Schedule deleted"
            else:
                return jsonify({'error': f"Unknown strategy: '{strategy}'"}), 400
            
            conflict.resolved_at = datetime.now()
            
        else:
            # Manual resolution fallback
            resolution_status = data.get('resolution_status', 'manually_resolved')
            if resolution_status not in ['manually_resolved', 'ignored']:
                return jsonify({
                    'error': f"Invalid resolution_status '{resolution_status}'. Allowed values are 'manually_resolved' or 'ignored'."
                }), 400
            
            conflict.resolution_status = resolution_status
            conflict.resolution_notes = data.get('resolution_notes')
            conflict.resolved_by_admin_id = data.get('resolved_by_admin_id')
            conflict.resolved_at = datetime.now()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Conflict resolved successfully',
            'conflict_id': conflict_id,
            'strategy': strategy
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def auto_resolve_all_conflicts(generation_id):
    """Automatically resolve all conflicts using AI strategies"""
    try:
        schedules = db.session.query(Schedule).filter_by(
            generation_id=generation_id
        ).all()
        
        schedule_ids = [s.id for s in schedules]
        
        conflicts = db.session.query(ScheduleConflict).filter(
            ScheduleConflict.schedule_id.in_(schedule_ids),
            ScheduleConflict.resolution_status == 'pending'
        ).all()
        
        resolved_count = 0
        failed_count = 0
        
        for conflict in conflicts:
            try:
                schedule = conflict.schedule
                
                if conflict.conflict_type == 'classroom_double_booking':
                    # Find alternative room
                    available_rooms = db.session.query(Classroom).filter(
                        Classroom.id != schedule.room_id
                    ).first()
                    
                    if available_rooms:
                        schedule.room_id = available_rooms.id
                        conflict.resolution_status = 'auto_resolved'
                        conflict.resolution_notes = f"Auto-assigned to {available_rooms.name}"
                        conflict.resolved_at = datetime.now()
                        resolved_count += 1
                    else:
                        failed_count += 1
                        
                elif conflict.conflict_type == 'professor_double_booking':
                    # Shift time by 2 hours
                    schedule.start_time = (datetime.combine(date.today(), schedule.start_time) + 
                                          timedelta(hours=2)).time()
                    schedule.end_time = (datetime.combine(date.today(), schedule.end_time) + 
                                        timedelta(hours=2)).time()
                    schedule.time = f"{schedule.start_time.strftime('%H:%M')} - {schedule.end_time.strftime('%H:%M')}"
                    conflict.resolution_status = 'auto_resolved'
                    conflict.resolution_notes = "Auto-shifted 2 hours later"
                    conflict.resolved_at = datetime.now()
                    resolved_count += 1
                    
            except Exception as e:
                logger.warning("Failed to resolve conflict %s: %s", conflict.id, str(e))
                failed_count += 1
                continue
        
        db.session.commit()
        
        return jsonify({
            'message': 'Auto-resolution completed',
            'resolved': resolved_count,
            'failed': failed_count,
            'total': len(conflicts)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def publish_timetable(generation_id):
    """Publish generated timetable to all users"""
    try:
        # Get generation request
        gen_request = db.session.query(TimetableGenerationRequest).filter_by(
            generation_id=generation_id
        ).first()
        
        if not gen_request:
            return jsonify({'error': 'Generation request not found'}), 404
        
        if gen_request.status != 'completed':
            return jsonify({'error': 'Generation not completed yet'}), 400
        
        # Update all schedules to published
        schedules = db.session.query(Schedule).filter_by(
            generation_id=generation_id
        ).all()
        
        for schedule in schedules:
            schedule.status = 'published'
        
        # Create notifications for professors
        professors = db.session.query(Professor).all()
        for professor in professors:
            notification = Notification(
                user_id=professor.user_id,
                title='New Timetable Published',
                message=f'A new timetable has been published for {gen_request.academic_session.name}',
                type='timetable_update',
                is_read=False
            )
            db.session.add(notification)
        
        # Create notifications for students
        students = db.session.query(Student).all()
        for student in students:
            notification = Notification(
                user_id=student.user_id,
                title='New Timetable Published',
                message=f'Your class schedule for {gen_request.academic_session.name} is now available',
                type='timetable_update',
                is_read=False
            )
            db.session.add(notification)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Timetable published successfully',
            'schedules_published': len(schedules),
            'notifications_sent': len(professors) + len(students)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def update_schedule(schedule_id):
    """Manually update a schedule (admin override)"""
    try:
        schedule = db.session.query(Schedule).get(schedule_id)
        
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'date' in data:
            schedule.date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        if 'start_time' in data:
            schedule.start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        if 'end_time' in data:
            schedule.end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        if 'room_id' in data:
            schedule.room_id = data['room_id']
        if 'lock_status' in data:
            schedule.lock_status = data['lock_status']
        
        # Mark as manually overridden
        schedule.manual_override = True
        schedule.updated_by_admin_id = data.get('updated_by_admin_id')
        
        db.session.commit()
        
        return jsonify({'message': 'Schedule updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def _release_partner_conflicts(schedule_id: int) -> None:
    """Close and unlink conflicts pointing at a schedule that is about to be deleted."""
    partners = db.session.query(ScheduleConflict).filter_by(conflicting_schedule_id=schedule_id)
    partners.filter_by(resolution_status='pending').update({
        'resolution_status': 'auto_resolved',
        'resolution_notes': 'Conflicting schedule deleted',
        'resolved_at': datetime.now(),
    })
    partners.update({'conflicting_schedule_id': None})


def delete_schedule(schedule_id):
    """Delete a schedule"""
    try:
        schedule = db.session.query(Schedule).get(schedule_id)
        
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        _release_partner_conflicts(schedule.id)
        db.session.delete(schedule)
        db.session.commit()
        
        return jsonify({'message': 'Schedule deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_timetable_statistics(generation_id):
    """Get statistics for a generated timetable"""
    try:
        gen_request = db.session.query(TimetableGenerationRequest).filter_by(
            generation_id=generation_id
        ).first()
        
        if not gen_request:
            return jsonify({'error': 'Generation request not found'}), 404
        
        # Get schedules
        schedules = db.session.query(Schedule).filter_by(
            generation_id=generation_id
        ).all()
        
        # Count by session type
        cours_count = len([s for s in schedules if s.session_type == 'cours'])
        td_count = len([s for s in schedules if s.session_type == 'td'])
        tp_count = len([s for s in schedules if s.session_type == 'tp'])
        
        # Get conflicts
        schedule_ids = [s.id for s in schedules]
        conflicts = db.session.query(ScheduleConflict).filter(
            ScheduleConflict.schedule_id.in_(schedule_ids)
        ).all()
        
        resolved_conflicts = len([c for c in conflicts if c.resolution_status in ['auto_resolved', 'manually_resolved']])
        
        return jsonify({
            'generation_id': generation_id,
            'status': gen_request.status,
            'total_schedules': len(schedules),
            'cours_sessions': cours_count,
            'td_sessions': td_count,
            'tp_sessions': tp_count,
            'total_conflicts': len(conflicts),
            'resolved_conflicts': resolved_conflicts,
            'unresolved_conflicts': len(conflicts) - resolved_conflicts,
            'success_rate': gen_request.success_rate,
            'generation_time': gen_request.generation_time_seconds,
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def cancel_generation(request_id):
    """Cancel a running generation"""
    try:
        gen_request = db.session.query(TimetableGenerationRequest).get(request_id)
        
        if not gen_request:
            return jsonify({'error': 'Generation request not found'}), 404
        
        if gen_request.status == 'completed':
            return jsonify({'error': 'Cannot cancel completed generation'}), 400
        
        gen_request.status = 'cancelled'
        db.session.commit()
        
        return jsonify({'message': 'Generation cancelled successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_generation_request(generation_id):
    """Delete a generation request and all related data"""
    try:
        # Find the generation request
        gen_request = db.session.query(TimetableGenerationRequest).filter_by(
            generation_id=generation_id
        ).first()
        
        if not gen_request:
            return jsonify({'error': 'Generation request not found'}), 404
        
        # Delete related logs
        db.session.query(TimetableGenerationDetailLog).filter_by(
            generation_request_id=gen_request.id
        ).delete()
        
        # Get all schedules for this generation
        schedules = db.session.query(Schedule).filter_by(
            generation_id=generation_id
        ).all()
        
        schedule_ids = [s.id for s in schedules]
        
        # Delete related conflicts
        if schedule_ids:
            db.session.query(ScheduleConflict).filter(
                ScheduleConflict.schedule_id.in_(schedule_ids)
            ).delete(synchronize_session=False)
        
        # Delete schedules
        db.session.query(Schedule).filter_by(
            generation_id=generation_id
        ).delete()
        
        # Delete the generation request
        db.session.delete(gen_request)
        db.session.commit()
        
        return jsonify({'message': 'Generation request deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_generation_request_by_professor_id(professor_id):
    """Get all generation requests relevant to a specific professor"""
    try:
        professor = db.session.query(Professor).get(professor_id)
        
        if not professor:
            return jsonify({'error': 'Professor not found'}), 404
        
        # Get all schedules where this professor is assigned
        from app.models import ProfessorModuleElement
        professor_assignments = db.session.query(ProfessorModuleElement).filter_by(
            professor_id=professor_id
        ).all()
        
        pme_ids = [pme.id for pme in professor_assignments]
        
        # Get schedules for these assignments
        schedules = db.session.query(Schedule).filter(
            Schedule.professor_module_element_id.in_(pme_ids)
        ).all() if pme_ids else []
        
        # Get unique generation_ids
        generation_ids = list(set([s.generation_id for s in schedules if s.generation_id]))
        
        # Get generation requests for these generations
        gen_requests = db.session.query(TimetableGenerationRequest).filter(
            TimetableGenerationRequest.generation_id.in_(generation_ids)
        ).order_by(TimetableGenerationRequest.created_at.desc()).all() if generation_ids else []
        
        result = []
        for req in gen_requests:
            # Get schedules count for this professor in this generation
            professor_schedules = [s for s in schedules if s.generation_id == req.generation_id]
            
            # Parse selected_majors JSON
            major_names = []
            try:
                if req.selected_majors:
                    major_ids = json.loads(req.selected_majors)
                    if isinstance(major_ids, list):
                        for major_id in major_ids:
                            major = db.session.query(Major).get(int(major_id))
                            if major:
                                major_names.append(major.name)
                    elif major_ids == 'all':
                        major_names = ['All Majors']
            except (json.JSONDecodeError, ValueError):
                major_names = ['Unknown']
            
            result.append({
                'id': req.id,
                'generation_id': req.generation_id,
                'academic_session_id': req.academic_session_id,
                'academic_session_name': req.academic_session.name if req.academic_session else None,
                'selected_majors': major_names,
                'generation_mode': req.generation_mode,
                'algorithm_choice': req.algorithm_choice,
                'priority_mode': req.priority_mode,
                'status': req.status,
                'professor_schedules_count': len(professor_schedules),
                'total_schedules_created': req.total_schedules_created,
                'conflicts_resolved': req.conflicts_resolved,
                'unresolved_conflicts': req.unresolved_conflicts,
                'success_rate': req.success_rate,
                'generation_time_seconds': req.generation_time_seconds,
                'started_at': req.started_at.isoformat() if req.started_at else None,
                'completed_at': req.completed_at.isoformat() if req.completed_at else None,
                'created_at': req.created_at.isoformat() if req.created_at else None,
            })
        
        return jsonify({
            'professor_id': professor_id,
            'professor_name': professor.user.name if professor.user else 'Unknown',
            'total_generations': len(result),
            'generations': result
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_schedules_by_professor(professor_id):
    """Get all schedules for a specific professor"""
    try:
        professor = db.session.query(Professor).get(professor_id)
        
        if not professor:
            return jsonify({'error': 'Professor not found'}), 404
        
        # Get all professor module element assignments
        from app.models import ProfessorModuleElement
        professor_assignments = db.session.query(ProfessorModuleElement).filter_by(
            professor_id=professor_id
        ).all()
        
        pme_ids = [pme.id for pme in professor_assignments]
        
        # Get all schedules for these assignments, filtered to only published/confirmed
        schedules = db.session.query(Schedule).filter(
            Schedule.professor_module_element_id.in_(pme_ids),
            Schedule.status.in_(['published', 'confirmed'])
        ).order_by(Schedule.date, Schedule.start_time).all() if pme_ids else []
        
        # Deduplicate to get only unique weekly recurring patterns
        # Group by: day_of_week + start_time + module + session_type
        seen_patterns = set()
        result = []
        
        for schedule in schedules:
            pme = schedule.professor_module_element
            module_element = pme.module_element if pme else None
            module = module_element.module if module_element else None
            
            # Calculate group name from major
            group_name = "All"
            if module and module.major:
                group_name = module.major.name
            
            # Handle time fields
            start_time_str = None
            end_time_str = None
            
            if schedule.start_time:
                start_time_str = schedule.start_time.strftime('%H:%M')
            if schedule.end_time:
                end_time_str = schedule.end_time.strftime('%H:%M')
            
            # Fallback to parsing legacy 'time' field
            if not start_time_str and schedule.time:
                parts = schedule.time.split('-')
                if len(parts) == 2:
                    start_time_str = parts[0].strip()
                    end_time_str = parts[1].strip()
            
            # Create unique pattern key (recurring weekly schedule)
            if schedule.date and start_time_str:
                day_of_week = schedule.date.strftime('%A')  # Monday, Tuesday, etc.
                pattern_key = (
                    day_of_week,
                    start_time_str,
                    module.id if module else None,
                    schedule.session_type
                )
                
                # Skip if we've already seen this pattern
                if pattern_key in seen_patterns:
                    continue
                    
                seen_patterns.add(pattern_key)
            
            result.append({
                'id': schedule.id,
                'date': schedule.date.isoformat() if schedule.date else None,
                'start_time': start_time_str,
                'end_time': end_time_str,
                'session_type': schedule.session_type,
                'module_id': module.id if module else None,
                'module_name': module.name if module else None,
                'module_code': module.code if module else None,
                'classroom_id': schedule.room_id,
                'classroom_name': schedule.room.name if schedule.room else None,
                'group_name': group_name,
                'status': schedule.status,
                'generation_id': schedule.generation_id,
                'professor_id': professor.id,
                'professor_name': professor.user.name if professor.user else None,
            })
        
        return jsonify({
            'professor_id': professor_id,
            'professor_name': professor.user.name if professor.user else 'Unknown',
            'total_sessions': len(result),
            'schedules': result
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_schedules_by_student(student_id):
    """Get all schedules for a specific student based on their major"""
    try:
        student = db.session.query(Student).get(student_id)
        
        if not student:
            return jsonify({'error': 'Student not found'}), 404
        
        if not student.major_id:
            return jsonify({
                'student_id': student_id,
                'student_name': student.user.name if student.user else 'Unknown',
                'major_name': None,
                'total_sessions': 0,
                'schedules': []
            }), 200
        
        # Get all schedules for the student's major (published/confirmed only)
        # First get all ProfessorModuleElements for modules in this major
        from app.models import Module, ModuleElement, ProfessorModuleElement
        
        # Get all module IDs for this major
        major_modules = db.session.query(Module.id).filter_by(major_id=student.major_id).all()
        module_ids = [m[0] for m in major_modules]
        
        if not module_ids:
            return jsonify({
                'student_id': student_id,
                'student_name': student.user.name if student.user else 'Unknown',
                'major_name': student.major.name if student.major else None,
                'total_sessions': 0,
                'schedules': []
            }), 200
        
        # Get all ModuleElements for these modules
        module_element_ids = db.session.query(ModuleElement.id).filter(
            ModuleElement.module_id.in_(module_ids)
        ).all()
        me_ids = [me[0] for me in module_element_ids]
        
        if not me_ids:
            return jsonify({
                'student_id': student_id,
                'student_name': student.user.name if student.user else 'Unknown',
                'major_name': student.major.name if student.major else None,
                'total_sessions': 0,
                'schedules': []
            }), 200
        
        # Get all ProfessorModuleElements for these module elements
        pme_ids_query = db.session.query(ProfessorModuleElement.id).filter(
            ProfessorModuleElement.module_element_id.in_(me_ids)
        ).all()
        pme_ids = [pme[0] for pme in pme_ids_query]
        
        # Now get schedules for these PMEs
        schedules = db.session.query(Schedule).filter(
            Schedule.professor_module_element_id.in_(pme_ids),
            Schedule.status.in_(['published', 'confirmed'])
        ).order_by(Schedule.date, Schedule.start_time).all()
        
        # Deduplicate to get only unique weekly recurring patterns
        # Group by: day_of_week + start_time + module + session_type
        seen_patterns = set()
        result = []
        
        for schedule in schedules:
            pme = schedule.professor_module_element
            module_element = pme.module_element if pme else None
            module = module_element.module if module_element else None
            professor = pme.professor if pme else None
            
            # Handle time fields
            start_time_str = None
            end_time_str = None
            
            if schedule.start_time:
                start_time_str = schedule.start_time.strftime('%H:%M')
            if schedule.end_time:
                end_time_str = schedule.end_time.strftime('%H:%M')
            
            # Fallback to parsing legacy 'time' field
            if not start_time_str and schedule.time:
                parts = schedule.time.split('-')
                if len(parts) == 2:
                    start_time_str = parts[0].strip()
                    end_time_str = parts[1].strip()
            
            # Create unique pattern key (recurring weekly schedule)
            if schedule.date and start_time_str:
                day_of_week = schedule.date.strftime('%A')  # Monday, Tuesday, etc.
                pattern_key = (
                    day_of_week,
                    start_time_str,
                    module.id if module else None,
                    schedule.session_type,
                    professor.id if professor else None
                )
                
                # Skip if we've already seen this pattern
                if pattern_key in seen_patterns:
                    continue
                    
                seen_patterns.add(pattern_key)
            
            result.append({
                'id': schedule.id,
                'date': schedule.date.isoformat() if schedule.date else None,
                'start_time': start_time_str,
                'end_time': end_time_str,
                'session_type': schedule.session_type,
                'module_id': module.id if module else None,
                'module_name': module.name if module else None,
                'module_code': module.code if module else None,
                'classroom_id': schedule.room_id,
                'classroom_name': schedule.room.name if schedule.room else None,
                'professor_id': professor.id if professor else None,
                'professor_name': professor.user.name if professor and professor.user else None,
                'group_name': student.major.name if student.major else 'All',
                'status': schedule.status,
                'generation_id': schedule.generation_id,
            })
        
        return jsonify({
            'student_id': student_id,
            'student_name': student.user.name if student.user else 'Unknown',
            'major_name': student.major.name if student.major else None,
            'total_sessions': len(result),
            'schedules': result
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
