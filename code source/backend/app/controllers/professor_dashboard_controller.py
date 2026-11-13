from flask import jsonify
from app.models import Professor, ProfessorModuleElement, ModuleElement, Module, Element, Major, AcademicSession
from app import db

def get_professor_modules(professor_id):
    """
    Get all modules and elements assigned to a specific professor.
    """
    try:
        # Check if professor exists
        professor = Professor.query.get(professor_id)
        if not professor:
            return jsonify({"error": "Professor not found"}), 404

        # Query assignments
        assignments = (
            db.session.query(ProfessorModuleElement)
            .join(ModuleElement)
            .join(Module)
            .outerjoin(Element)
            .outerjoin(Major)
            .filter(ProfessorModuleElement.professor_id == professor_id)
            .all()
        )

        result = []
        for assignment in assignments:
            module_element = assignment.module_element
            module = module_element.module
            element = module_element.element
            major = module.major

            # Determine hours based on assignment type
            assigned_hours = 0
            if assignment.type == 'cours':
                assigned_hours = module_element.cours_hours
            elif assignment.type == 'td':
                assigned_hours = module_element.td_hours
            elif assignment.type == 'tp':
                assigned_hours = module_element.tp_hours

            item = {
                "assignment_id": assignment.id,
                "type": assignment.type,
                "module": {
                    "id": module.id,
                    "code": module.code,
                    "name": module.name,
                    "description": module.description,
                    "credits": module.credits,
                },
                "major": {
                    "id": major.id if major else None,
                    "name": major.name if major else None,
                    "academic_year": major.academic_year if major else None,
                    "semester": major.semester if major else None,
                },
                "hours": assigned_hours,
            }

            if element:
                item["element"] = {
                    "id": element.id,
                    "code": element.code,
                    "name": element.name,
                    "description": element.description,
                }
            else:
                item["element"] = None

            result.append(item)

        return jsonify(result), 200

    except Exception as e:
        print(f"Error getting professor modules: {e}")
        return jsonify({"error": "Internal server error"}), 500

def get_professor_stats(professor_id):
    """
    Get workload statistics for a specific professor.
    """
    try:
        professor = Professor.query.get(professor_id)
        if not professor:
            return jsonify({"error": "Professor not found"}), 404

        # Query assignments
        assignments = (
            db.session.query(ProfessorModuleElement)
            .join(ModuleElement)
            .filter(ProfessorModuleElement.professor_id == professor_id)
            .all()
        )

        cours_hours = 0
        td_hours = 0
        tp_hours = 0

        for assignment in assignments:
            module_element = assignment.module_element
            if assignment.type == 'cours':
                cours_hours += (module_element.cours_hours or 0)
            elif assignment.type == 'td':
                td_hours += (module_element.td_hours or 0)
            elif assignment.type == 'tp':
                tp_hours += (module_element.tp_hours or 0)

        # Basic total (without coefficients for now, or apply if rules exist)
        # Assuming simple sum for display, or apply TD coeff 1.5 if required by frontend
        # The frontend says "TD (équiv. 4.5h)" implies 1.5x coeff might be desired in total
        # But for 'hours' breakdown let's send raw hours and total equivalent
        
        total_hours = cours_hours + (td_hours * 1) + tp_hours # Simple sum for now
        
        stats = {
            "cours": cours_hours,
            "td": td_hours,
            "tp": tp_hours,
            "total": total_hours,
            "target": 20 # Hardcoded target for now, or fetch from professor model if exists
        }

        return jsonify(stats), 200

    except Exception as e:
        print(f"Error getting professor stats: {e}")
        return jsonify({"error": "Internal server error"}), 500
