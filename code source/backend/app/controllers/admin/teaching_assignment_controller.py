from flask import request, jsonify
from app.utils.request_helpers import parse_request_json
from app import db
from app.models import (
    ProfessorModuleElement,
    Professor,
    ModuleElement,
    ProfessorType,
    Module,
    Element,
)


def get_all_teaching_assignments():
    """Get all teaching assignments with detailed information"""
    try:
        assignments = (
            db.session.query(
                ProfessorModuleElement,
                Professor,
                ModuleElement,
                Module,
                Element,
                ProfessorType,
            )
            .join(
                Professor,
                ProfessorModuleElement.professor_id == Professor.id,
            )
            .join(
                ModuleElement,
                ProfessorModuleElement.module_element_id == ModuleElement.id,
            )
            .join(
                Module,
                ModuleElement.module_id == Module.id,
            )
            .outerjoin(
                Element,
                ModuleElement.element_id == Element.id,
            )
            .join(
                ProfessorType,
                Professor.professor_type_id == ProfessorType.id,
            )
            .all()
        )

        result = []
        for (
            assignment,
            professor,
            module_element,
            module,
            element,
            prof_type,
        ) in assignments:
            # Safe weights/costs to avoid None multiplication errors
            cours_w = prof_type.cours_hours_weight or 1.0
            td_w = prof_type.td_hours_weight or 1.0
            tp_w = prof_type.tp_hours_weight or 1.0
            hourly_cost = prof_type.hourly_cost or 0.0

            # Calculate hours for this assignment
            if assignment.type == 'cours':
                hours = module_element.cours_hours or 0
                weighted_hours = hours * cours_w
            elif assignment.type == 'td':
                hours = module_element.td_hours or 0
                weighted_hours = hours * td_w
            elif assignment.type == 'tp':
                hours = module_element.tp_hours or 0
                weighted_hours = hours * tp_w
            else:
                hours = 0
                weighted_hours = 0

            element_name = element.name if element else 'Direct Module'
            module_element_name = f"{module.name} - {element_name}"
            result.append(
                {
                    'id': assignment.id,
                    'module_element_id': module_element.id,
                    'module_element_name': module_element_name,
                    'professor_id': professor.id,
                    'professor_name': professor.user.name,
                    'professor_type': prof_type.name,
                    'subject_type': assignment.type,
                    'hours': hours,
                    'weighted_hours': weighted_hours,
                    'cost': (
                        weighted_hours * hourly_cost
                        if prof_type.is_vacataire
                        else 0
                    ),
                }
            )

        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def create_teaching_assignment():
    """
    Create a new teaching assignment with validation
    Validates professor type constraints and teaching load limits
    """
    try:
        data = parse_request_json()

        # Required fields with defaults
        module_element_id = data.get('module_element_id')
        professor_id = data.get('professor_id')
        subject_type = data.get('type', 'cours')  # default to 'cours'

        # If professor_id missing, use first professor
        if not professor_id:
            first_prof = Professor.query.first()
            if first_prof:
                data['professor_id'] = first_prof.id
                professor_id = first_prof.id
            else:
                return jsonify({'error': 'No professor exists; create one first'}), 400
        
        # If module_element_id missing, use first module_element
        if not module_element_id:
            first_me = ModuleElement.query.first()
            if first_me:
                data['module_element_id'] = first_me.id
                module_element_id = first_me.id
            else:
                return jsonify({'error': 'No module element exists; create one first'}), 400

        if subject_type not in ['cours', 'td', 'tp']:
            return (
                jsonify({'error': 'type must be cours, td, or tp'}),
                400,
            )

        # Fetch professor and module element
        professor = Professor.query.get(professor_id)
        if not professor:
            return jsonify({'error': 'Professor not found'}), 404

        module_element = ModuleElement.query.get(module_element_id)
        if not module_element:
            return jsonify({'error': 'Module element not found'}), 404

        # Check if professor has a professor type
        if not professor.professor_type:
            return (
                jsonify(
                    {
                        'error': (
                            'Professor does not have a professor type '
                            'assigned'
                        )
                    }
                ),
                400,
            )

        professor_type = professor.professor_type
        # safe defaults in case DB has NULLs
        prof_type_cours_w = professor_type.cours_hours_weight or 1.0
        prof_type_td_w = professor_type.td_hours_weight or 1.0
        prof_type_tp_w = professor_type.tp_hours_weight or 1.0
        prof_type_hourly_cost = professor_type.hourly_cost or 0.0
        prof_type_max_hours = professor_type.max_hours or 0

        # Check if assignment already exists
        existing = ProfessorModuleElement.query.filter_by(
            module_element_id=module_element_id,
            professor_id=professor_id,
            type=subject_type,
        ).first()

        if existing:
            return (
                jsonify(
                    {
                        'error': (
                            'This assignment already exists for this '
                            'professor and subject type'
                        )
                    }
                ),
                400,
            )

        # Get hours for this assignment
        if subject_type == 'cours':
            assignment_hours = module_element.cours_hours or 0
            weight = prof_type_cours_w
        elif subject_type == 'td':
            assignment_hours = module_element.td_hours or 0
            weight = prof_type_td_w
        else:  # tp
            assignment_hours = module_element.tp_hours or 0
            weight = prof_type_tp_w

        if assignment_hours == 0:
            return (
                jsonify(
                    {
                        'error': (
                            f'Module element has no {subject_type} '
                            'hours defined'
                        )
                    }
                ),
                400,
            )

        new_weighted_hours = assignment_hours * weight

        # Calculate current workload
        current_workload = calculate_professor_workload(professor_id)

        # Check if adding this assignment would exceed the limit
        total_weighted_hours = (
            current_workload['total_weighted_hours'] + new_weighted_hours
        )

        if total_weighted_hours > prof_type_max_hours:
            return (
                jsonify(
                    {
                        'error': (
                            'Cannot assign - would exceed professor type '
                            'hour limit'
                        ),
                        'professor_type': professor_type.name,
                        'max_hours': prof_type_max_hours,
                        'current_weighted_hours': current_workload[
                            'total_weighted_hours'
                        ],
                        'assignment_weighted_hours': new_weighted_hours,
                        'would_be_total': total_weighted_hours,
                        'current_assignments': current_workload['assignments'],
                    }
                ),
                400,
            )

        # Create the assignment
        new_assignment = ProfessorModuleElement(
            module_element_id=module_element_id,
            professor_id=professor_id,
            type=subject_type,
        )

        db.session.add(new_assignment)

        # Update professor's total_hours_assigned
        professor.total_hours_assigned = total_weighted_hours

        db.session.commit()

        # Calculate cost if vacataire
        cost = (
            new_weighted_hours * prof_type_hourly_cost
            if professor_type.is_vacataire
            else 0
        )

        return (
            jsonify(
                {
                    'message': 'Teaching assignment created successfully',
                    'assignment': {
                        'id': new_assignment.id,
                        'module_element_id': module_element_id,
                        'professor_id': professor_id,
                        'subject_type': subject_type,
                        'hours': assignment_hours,
                        'weighted_hours': new_weighted_hours,
                        'cost': cost,
                    },
                    'professor_workload': {
                        'total_weighted_hours': total_weighted_hours,
                        'max_hours': prof_type_max_hours,
                        'remaining_hours': prof_type_max_hours
                        - total_weighted_hours,
                    },
                }
            ),
            201,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_teaching_assignment_by_id(assignment_id):
    """Get a specific teaching assignment by ID"""
    try:
        assignment = ProfessorModuleElement.query.get(assignment_id)
        if not assignment:
            return jsonify({'error': 'Teaching assignment not found'}), 404

        professor = assignment.professor
        module_element = assignment.module_element
        prof_type = professor.professor_type

        # Safe prof type values
        cours_w = prof_type.cours_hours_weight or 1.0
        td_w = prof_type.td_hours_weight or 1.0
        tp_w = prof_type.tp_hours_weight or 1.0
        hourly_cost = prof_type.hourly_cost or 0.0

        # Calculate hours
        if assignment.type == 'cours':
            hours = module_element.cours_hours or 0
            weighted_hours = hours * cours_w
        elif assignment.type == 'td':
            hours = module_element.td_hours or 0
            weighted_hours = hours * td_w
        else:  # tp
            hours = module_element.tp_hours or 0
            weighted_hours = hours * tp_w

        module = module_element.module
        element = module_element.element

        return (
            jsonify(
                {
                    'id': assignment.id,
                    'module_element_id': module_element.id,
                    'module_element_name': (
                        f"{module.name} - "
                        f"{element.name if element else 'Direct Module'}"
                    ),
                    'professor_id': professor.id,
                    'professor_name': professor.user.name,
                    'professor_type': prof_type.name,
                    'subject_type': assignment.type,
                    'hours': hours,
                    'weighted_hours': weighted_hours,
                    'cost': (
                        weighted_hours * hourly_cost
                        if prof_type.is_vacataire
                        else 0
                    ),
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def delete_teaching_assignment(assignment_id):
    """Delete a teaching assignment and update professor workload"""
    try:
        assignment = ProfessorModuleElement.query.get(assignment_id)
        if not assignment:
            return jsonify({'error': 'Teaching assignment not found'}), 404

        professor = assignment.professor
        module_element = assignment.module_element
        prof_type = professor.professor_type

        # Safe prof type values
        cours_w = prof_type.cours_hours_weight or 1.0
        td_w = prof_type.td_hours_weight or 1.0
        tp_w = prof_type.tp_hours_weight or 1.0

        # Calculate hours being removed
        if assignment.type == 'cours':
            hours = module_element.cours_hours or 0
            weighted_hours = hours * cours_w
        elif assignment.type == 'td':
            hours = module_element.td_hours or 0
            weighted_hours = hours * td_w
        else:  # tp
            hours = module_element.tp_hours or 0
            weighted_hours = hours * tp_w

        db.session.delete(assignment)

        # Update professor's total_hours_assigned
        professor.total_hours_assigned = max(
            0, professor.total_hours_assigned - weighted_hours
        )

        db.session.commit()

        return (
            jsonify(
                {
                    'message': 'Teaching assignment deleted successfully',
                    'removed_weighted_hours': weighted_hours,
                    'professor_remaining_hours': (
                        professor.total_hours_assigned
                    ),
                }
            ),
            200,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_professor_assignments(professor_id):
    """Get all teaching assignments for a specific professor with
    workload summary"""
    try:
        professor = Professor.query.get(professor_id)
        if not professor:
            return jsonify({'error': 'Professor not found'}), 404

        if not professor.professor_type:
            return (
                jsonify(
                    {
                        'error': (
                            'Professor does not have a professor type '
                            'assigned'
                        )
                    }
                ),
                400,
            )

        workload = calculate_professor_workload(professor_id)

        return jsonify(workload), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_module_element_assignments(module_element_id):
    """Get all teaching assignments for a specific module element"""
    try:
        module_element = ModuleElement.query.get(module_element_id)
        if not module_element:
            return jsonify({'error': 'Module element not found'}), 404

        assignments = ProfessorModuleElement.query.filter_by(
            module_element_id=module_element_id
        ).all()

        result = []
        for assignment in assignments:
            professor = assignment.professor
            prof_type = professor.professor_type

            # Safe prof type values
            cours_w = prof_type.cours_hours_weight or 1.0
            td_w = prof_type.td_hours_weight or 1.0
            tp_w = prof_type.tp_hours_weight or 1.0

            # Calculate hours
            if assignment.type == 'cours':
                hours = module_element.cours_hours or 0
                weighted_hours = hours * cours_w
            elif assignment.type == 'td':
                hours = module_element.td_hours or 0
                weighted_hours = hours * td_w
            else:  # tp
                hours = module_element.tp_hours or 0
                weighted_hours = hours * tp_w

            result.append(
                {
                    'id': assignment.id,
                    'professor_id': professor.id,
                    'professor_name': professor.user.name,
                    'professor_type': prof_type.name,
                    'subject_type': assignment.type,
                    'hours': hours,
                    'weighted_hours': weighted_hours,
                    'cost': (
                            weighted_hours * (prof_type.hourly_cost or 0)
                            if prof_type.is_vacataire
                            else 0
                        ),
                }
            )

        # Summary
        summary = {
            'module_element_id': module_element_id,
            'module_element_name': (
                f"{module_element.module.name} - "
                f"{module_element.element.name if module_element.element else 'Direct Module'}"
            ),
            'cours_hours': module_element.cours_hours or 0,
            'td_hours': module_element.td_hours or 0,
            'tp_hours': module_element.tp_hours or 0,
            'assignments': result,
            'coverage': {
                'cours_assigned': any(
                    a['subject_type'] == 'cours' for a in result
                ),
                'td_assigned': any(a['subject_type'] == 'td' for a in result),
                'tp_assigned': any(a['subject_type'] == 'tp' for a in result),
            },
        }

        return jsonify(summary), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def calculate_professor_workload(professor_id):
    """
    Calculate detailed workload for a professor
    Returns total weighted hours, breakdown by type, and cost
    """
    professor = Professor.query.get(professor_id)
    if not professor or not professor.professor_type:
        return None

    prof_type = professor.professor_type
    assignments = ProfessorModuleElement.query.filter_by(
        professor_id=professor_id
    ).all()

    cours_hours = 0
    td_hours = 0
    tp_hours = 0
    total_weighted_hours = 0
    total_cost = 0
    assignment_details = []

    # Safe prof type values
    cours_w = prof_type.cours_hours_weight or 1.0
    td_w = prof_type.td_hours_weight or 1.0
    tp_w = prof_type.tp_hours_weight or 1.0
    hourly_cost = prof_type.hourly_cost or 0.0

    for assignment in assignments:
        module_element = assignment.module_element
        module = module_element.module
        element = module_element.element

        # Get actual hours based on type
        if assignment.type == 'cours':
            hours = module_element.cours_hours or 0
            weighted_hours = hours * cours_w
            cours_hours += hours
        elif assignment.type == 'td':
            hours = module_element.td_hours or 0
            weighted_hours = hours * td_w
            td_hours += hours
        else:  # tp
            hours = module_element.tp_hours or 0
            weighted_hours = hours * tp_w
            tp_hours += hours

        total_weighted_hours += weighted_hours
        cost = (weighted_hours * hourly_cost) if prof_type.is_vacataire else 0
        total_cost += cost

        assignment_details.append(
            {
                'id': assignment.id,
                'module_element_name': (
                    f"{module.name} - "
                    f"{element.name if element else 'Direct Module'}"
                ),
                'subject_type': assignment.type,
                'hours': hours,
                'weighted_hours': weighted_hours,
                'cost': cost,
            }
        )

    return {
        'professor_id': professor_id,
        'professor_name': professor.user.name,
        'professor_type': prof_type.name,
        'max_hours': prof_type.max_hours or 0,
        'is_vacataire': prof_type.is_vacataire,
        'hourly_cost': (prof_type.hourly_cost or 0) 
        if prof_type.is_vacataire else 0,
        'total_weighted_hours': total_weighted_hours,
        'remaining_hours': (prof_type.max_hours or 0) - total_weighted_hours,
        'utilization_percentage': round(
            (total_weighted_hours / (prof_type.max_hours or 0) * 100), 2
        )
        if (prof_type.max_hours or 0) > 0
        else 0,
        'breakdown': {
            'cours_hours': cours_hours,
            'cours_weighted': (
                cours_hours * (prof_type.cours_hours_weight or 1.0)
            ),
            'td_hours': td_hours,
            'td_weighted': (
                td_hours * (prof_type.td_hours_weight or 1.0)
            ),
            'tp_hours': tp_hours,
            'tp_weighted': (
                tp_hours * (prof_type.tp_hours_weight or 1.0)
            ),
        },
        'total_cost': total_cost,
        'assignments': assignment_details,
    }


def get_unassigned_module_elements():
    """Get module elements that don't have all subject types assigned"""
    try:
        module_elements = ModuleElement.query.all()

        unassigned = []
        for me in module_elements:
            module = me.module
            element = me.element

            # Get current assignments
            assignments = ProfessorModuleElement.query.filter_by(
                module_element_id=me.id
            ).all()
            assigned_types = {a.type for a in assignments}

            # Check what's missing
            missing = []
            if (me.cours_hours or 0) > 0 and 'cours' not in assigned_types:
                missing.append('cours')
            if (me.td_hours or 0) > 0 and 'td' not in assigned_types:
                missing.append('td')
            if (me.tp_hours or 0) > 0 and 'tp' not in assigned_types:
                missing.append('tp')

            if missing:
                unassigned.append(
                    {
                        'id': me.id,
                        'module_name': module.name,
                        'element_name': element.name
                        if element else 'Direct Module',
                        'cours_hours': me.cours_hours or 0,
                        'td_hours': me.td_hours or 0,
                        'tp_hours': me.tp_hours or 0,
                        'missing_assignments': missing,
                        'priority_level': me.priority_level,
                    }
                )

        # Sort by priority level (lower number = higher priority)
        unassigned.sort(key=lambda x: x['priority_level'])

        return (
            jsonify(
                {
                    'count': len(unassigned),
                    'unassigned_module_elements': unassigned,
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_available_professors_for_assignment():
    """
    Get professors who still have capacity for more assignments
    Optionally filter by subject type and required hours
    """
    try:
        data = request.args
        subject_type = data.get('type')  # Optional filter
        required_hours = float(data.get('hours', 0))  # Optional filter

        professors = Professor.query.filter(
            Professor.professor_type_id.isnot(None)
        ).all()

        available = []
        for prof in professors:
            workload = calculate_professor_workload(prof.id)
            if not workload:
                continue

            remaining = workload['remaining_hours']

            # If subject type is specified, calculate weighted hours needed
            if subject_type and required_hours > 0:
                prof_type = prof.professor_type
                # safe weights
                cours_w = prof_type.cours_hours_weight or 1.0
                td_w = prof_type.td_hours_weight or 1.0
                tp_w = prof_type.tp_hours_weight or 1.0
                if subject_type == 'cours':
                    weighted_needed = required_hours * cours_w
                elif subject_type == 'td':
                    weighted_needed = required_hours * td_w
                else:  # tp
                    weighted_needed = required_hours * tp_w

                can_assign = remaining >= weighted_needed
            else:
                can_assign = remaining > 0

            if can_assign:
                available.append(
                    {
                        'professor_id': prof.id,
                        'professor_name': prof.user.name,
                        'professor_type': workload['professor_type'],
                        'max_hours': workload['max_hours'],
                        'current_hours': workload['total_weighted_hours'],
                        'remaining_hours': remaining,
                        'utilization_percentage': workload[
                            'utilization_percentage'
                        ],
                        'is_vacataire': workload['is_vacataire'],
                        'hourly_cost': workload['hourly_cost'],
                    }
                )

        # Sort by remaining hours (most available first)
        available.sort(key=lambda x: x['remaining_hours'], reverse=True)

        return (
            jsonify(
                {'count': len(available), 'available_professors': available}),
            200,
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_teaching_cost_summary():
    """Get overall cost summary for all teaching assignments"""
    try:
        # Get all vacataire professors with assignments
        professors = (
            Professor.query.join(ProfessorType)
            .filter(ProfessorType.is_vacataire.is_(True))
            .all()
        )

        total_cost = 0
        professor_costs = []

        for prof in professors:
            workload = calculate_professor_workload(prof.id)
            if workload and workload['total_cost'] > 0:
                professor_costs.append(
                    {
                        'professor_id': prof.id,
                        'professor_name': prof.user.name,
                        'professor_type': workload['professor_type'],
                        'total_weighted_hours': (
                            workload['total_weighted_hours']
                        ),
                        'hourly_cost': workload['hourly_cost'],
                        'total_cost': workload['total_cost'],
                    }
                )
                total_cost += workload['total_cost']

        return (
            jsonify(
                {
                    'total_cost': total_cost,
                    'professors': professor_costs,
                    'count': len(professor_costs),
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500
