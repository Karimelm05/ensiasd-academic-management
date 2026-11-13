"""
AI-Powered Timetable Generation Engine using Google OR-Tools
Handles constraint satisfaction for scheduling optimization
"""
import uuid
from datetime import datetime, timedelta, time, date
from typing import List, Dict, Tuple, Optional, Set
import json

from ortools.sat.python import cp_model

from app import db
from app.models import (
    Schedule,
    ScheduleConflict,
    ProfessorModuleElement,
    Professor,
    ModuleElement,
    Classroom,
    ProfessorAvailability,
    ProfessorType,
    Enrollment,
    SchedulingConstraint,
    TimetableGenerationRequest,
    TimetableGenerationDetailLog,
    AcademicSession,
    Module,
    Major,
)


class AITimetableGenerator:
    """Main class for AI-powered timetable generation using OR-Tools"""
    
    def __init__(self, generation_request_id: int):
        self.generation_request = db.session.query(
            TimetableGenerationRequest
        ).get(generation_request_id)
        
        if not self.generation_request:
            raise ValueError("Generation request not found")
        
        self.generation_id = self.generation_request.generation_id
        self.academic_session_id = self.generation_request.academic_session_id
        self.model = cp_model.CpModel()
        
        # Data containers
        self.assignments = []
        self.classrooms = []
        self.constraints_config = {}
        self.professor_hours = {}
        self.availability_map = {}
        self.enrollments_map = {}
        
        # Time slot configuration
        self.time_slots = []
        self.days = []
        
        # Variables for OR-Tools
        self.schedule_vars = {}
        self.conflicts_detected = []
        
        # Student group tracking
        self.student_group_assignments = {}  # module_id -> list of assignment indices
        
        # Static flag for recurring pattern
        self.is_recurring = True  # Weekly consistency for school pattern
        
    def log_step(self, step_name: str, status: str, message: str, details: dict = None):
        """Log generation step details"""
        log = TimetableGenerationDetailLog(
            generation_request_id=self.generation_request.id,
            step_name=step_name,
            step_status=status,
            message=message,
            details=json.dumps(details) if details else None
        )
        db.session.add(log)
        db.session.commit()
    
    def load_data(self):
        """Step 1: Data Collection - Load ALL modules and their elements"""
        try:
            self.log_step("Data Collection", "in_progress", "Loading data...")
            
            # Get selected major IDs
            if self.generation_request.selected_majors != '"all"':
                major_ids = json.loads(self.generation_request.selected_majors)
            else:
                # Get all majors
                all_majors = db.session.query(Major).all()
                major_ids = [m.id for m in all_majors]
            
            # Load ALL modules for selected majors
            all_modules = db.session.query(Module).filter(Module.major_id.in_(major_ids)).all()
            
            print(f"\n{'='*80}")
            print(f"🎯 GENERATING TIMETABLE FOR {len(major_ids)} MAJOR(S)")
            print(f"{'='*80}")
            print(f"📚 Found {len(all_modules)} modules in selected major(s):")
            
            # Build comprehensive list of assignments
            self.assignments = []
            modules_without_elements = []
            modules_without_assignments = []
            
            for module in all_modules:
                print(f"\n  📖 Module: {module.code} - {module.name}")
                
                # Get all module elements for this module
                module_elements = module.module_elements
                
                if not module_elements:
                    modules_without_elements.append(module)
                    print(f"     ⚠️  No elements defined - creating default element")
                    
                    # Create a default module element if none exists
                    default_element = ModuleElement(
                        module_id=module.id,
                        element_id=None,
                        cours_hours=2,
                        td_hours=2,
                        tp_hours=2,
                        priority_level=3
                    )
                    db.session.add(default_element)
                    db.session.flush()  # Get ID without committing
                    module_elements = [default_element]
                
                for module_elem in module_elements:
                    elem_name = module_elem.element.name if module_elem.element else "Default"
                    print(f"     📝 Element: {elem_name}")
                    print(f"        Hours: Cours={module_elem.cours_hours or 0}h, TD={module_elem.td_hours or 0}h, TP={module_elem.tp_hours or 0}h")
                    
                    # Get existing professor assignments for this element
                    existing_assignments = db.session.query(ProfessorModuleElement).filter_by(
                        module_element_id=module_elem.id
                    ).all()
                    
                    if existing_assignments:
                        print(f"        ✅ {len(existing_assignments)} professor assignment(s) found")
                        for assignment in existing_assignments:
                            prof_name = assignment.professor.user.name if assignment.professor else "Unknown"
                            print(f"           → {assignment.type.upper()}: {prof_name}")
                            self.assignments.append(assignment)
                    else:
                        modules_without_assignments.append((module, module_elem))
                        print(f"        ⚠️  No professor assignments - creating placeholder schedules")
                        
                        # Create placeholder assignments for each session type that has hours
                        session_types = []
                        if (module_elem.cours_hours or 0) > 0 or not module_elem.cours_hours:
                            session_types.append('cours')
                        if (module_elem.td_hours or 0) > 0 or not module_elem.td_hours:
                            session_types.append('td')
                        if (module_elem.tp_hours or 0) > 0 or not module_elem.tp_hours:
                            session_types.append('tp')
                        
                        # Get any available professor or create TBD assignment
                        available_professors = db.session.query(Professor).limit(1).all()
                        
                        for session_type in session_types:
                            # Create temporary assignment (will be marked as TBD)
                            placeholder = ProfessorModuleElement(
                                professor_id=available_professors[0].id if available_professors else None,
                                module_element_id=module_elem.id,
                                type=session_type
                            )
                            # Mark as temporary/placeholder using custom attribute
                            placeholder._is_placeholder = True
                            placeholder._placeholder_module = module
                            
                            db.session.add(placeholder)
                            db.session.flush()
                            self.assignments.append(placeholder)
                            print(f"           → {session_type.upper()}: [PLACEHOLDER - TBD]")
            
            # Commit any new elements/assignments created
            db.session.commit()
            
            print(f"\n{'='*80}")
            print(f"📊 DATA COLLECTION SUMMARY:")
            print(f"   • Total Modules: {len(all_modules)}")
            print(f"   • Total Assignments: {len(self.assignments)}")
            if modules_without_elements:
                print(f"   • Modules without elements: {len(modules_without_elements)}")
            if modules_without_assignments:
                print(f"   • Module elements without professors: {len(modules_without_assignments)}")
            print(f"{'='*80}\n")
            
            # Load classrooms
            self.classrooms = db.session.query(Classroom).all()
            
            # Load constraints
            constraint = db.session.query(SchedulingConstraint).filter_by(
                constraint_type='global',
                is_active=True
            ).first()
            
            if constraint:
                self.constraints_config = {
                    'working_days': json.loads(constraint.working_days) if constraint.working_days else ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'],
                    'time_start': constraint.time_slot_start or time(8, 0),
                    'time_end': constraint.time_slot_end or time(18, 0),
                    'break_start': constraint.break_time_start or time(12, 0),
                    'break_end': constraint.break_time_end or time(14, 0),
                    'session_durations': json.loads(constraint.session_duration_options) if constraint.session_duration_options else [1.5, 2.0],
                    'max_daily_hours': constraint.max_daily_hours_student or 6.0,
                    'min_break': constraint.min_break_between_sessions or 0.5,
                    'is_recurring': constraint.is_recurring if hasattr(constraint, 'is_recurring') else False,
                }
            else:
                # Default constraints
                self.constraints_config = {
                    'working_days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'],
                    'time_start': time(8, 0),
                    'time_end': time(18, 0),
                    'break_start': time(12, 0),
                    'break_end': time(14, 0),
                    'session_durations': [1.5, 2.0],
                    'max_daily_hours': 6.0,
                    'min_break': 0.5,
                    'is_recurring': True,  # Default to recurring pattern
                }
            
            # Override with static flag if needed
            self.is_recurring = self.constraints_config.get('is_recurring', True)
            
            # Load professor availability
            availabilities = db.session.query(ProfessorAvailability).all()
            for avail in availabilities:
                key = f"{avail.professor_id}_{avail.day_of_week or avail.specific_date}"
                self.availability_map[key] = avail
            
            # Load enrollment counts
            enrollments = db.session.query(Enrollment).filter_by(
                academic_session_id=self.academic_session_id
            ).all()
            for enroll in enrollments:
                module_elem_id = enroll.module_element_id
                self.enrollments_map[module_elem_id] = \
                    self.enrollments_map.get(module_elem_id, 0) + 1
            
            # Build student group assignments mapping
            for idx, assignment in enumerate(self.assignments):
                if assignment.module_element and assignment.module_element.module:
                    module_id = assignment.module_element.module_id
                    if module_id not in self.student_group_assignments:
                        self.student_group_assignments[module_id] = []
                    self.student_group_assignments[module_id].append(idx)
            
            self.log_step(
                "Data Collection",
                "success",
                f"Loaded {len(self.assignments)} assignments, {len(self.classrooms)} classrooms",
                {
                    'assignments_count': len(self.assignments),
                    'classrooms_count': len(self.classrooms),
                    'enrollments_count': len(enrollments),
                    'modules_with_parallel_sessions': len([m for m, a in self.student_group_assignments.items() if len(a) > 1])
                }
            )
            
        except Exception as e:
            self.log_step("Data Collection", "failed", str(e))
            raise
    
    def generate_time_slots(self):
        """Generate available time slots based on constraints"""
        self.days = self.constraints_config['working_days']
        start_time = self.constraints_config['time_start']
        end_time = self.constraints_config['time_end']
        break_start = self.constraints_config['break_start']
        break_end = self.constraints_config['break_end']
        
        # Generate 30-minute intervals
        current = datetime.combine(date.today(), start_time)
        end_dt = datetime.combine(date.today(), end_time)
        
        while current < end_dt:
            slot_time = current.time()
            # Skip break times
            if not (break_start <= slot_time < break_end):
                self.time_slots.append(slot_time)
            current += timedelta(minutes=30)
    
    def validate_constraints(self):
        """Step 2: Constraint Validation"""
        try:
            self.log_step("Constraint Validation", "in_progress", "Validating constraints...")
            
            issues = []
            
            # Check professor max hours
            for assignment in self.assignments:
                prof = assignment.professor
                prof_type = prof.professor_type
                
                if prof_type and prof_type.max_hours:
                    total = prof.total_hours_assigned or 0
                    if total > prof_type.max_hours:
                        issues.append(
                            f"Professor {prof.user.name} exceeds max hours: {total}/{prof_type.max_hours}"
                        )
            
            # Validate classroom capacities
            for assignment in self.assignments:
                module_elem = assignment.module_element
                enrolled = self.enrollments_map.get(module_elem.id, 0)
                
                suitable_rooms = [
                    room for room in self.classrooms
                    if room.capacity and room.capacity >= enrolled
                ]
                
                if not suitable_rooms:
                    issues.append(
                        f"No suitable classroom for {enrolled} students in module element {module_elem.id}"
                    )
            
            # Check if module elements have hours defined (warnings only)
            for assignment in self.assignments:
                module_elem = assignment.module_element
                module = module_elem.module if module_elem else None
                module_name = f"{module.code} - {module.name}" if module else f"ID:{module_elem.id}"
                
                if assignment.type == 'cours' and not module_elem.cours_hours:
                    issues.append(f"Module {module_name} missing cours hours (will use 2h default)")
                elif assignment.type == 'td' and not module_elem.td_hours:
                    issues.append(f"Module {module_name} missing td hours (will use 2h default)")
                elif assignment.type == 'tp' and not module_elem.tp_hours:
                    issues.append(f"Module {module_name} missing tp hours (will use 2h default)")
            
            self.log_step(
                "Constraint Validation",
                "success" if not issues else "warning",
                f"Validation complete. {len(issues)} issues found.",
                {'issues': issues[:10]}  # Log first 10 issues
            )
            
        except Exception as e:
            self.log_step("Constraint Validation", "failed", str(e))
            raise
    
    def build_or_tools_model(self):
        """Step 3: Build OR-Tools CP-SAT model"""
        try:
            self.log_step("Model Building", "in_progress", "Building OR-Tools model...")
            
            # Generate time slots
            self.generate_time_slots()
            
            print(f"Time slots: {len(self.time_slots)} slots from {self.time_slots[0] if self.time_slots else 'N/A'} to {self.time_slots[-1] if self.time_slots else 'N/A'}")
            print(f"Days: {self.days}")
            
            # Create variables for each assignment, day, and time slot
            for idx, assignment in enumerate(self.assignments):
                module_elem = assignment.module_element
                
                # Calculate number of sessions needed based on assignment type
                # Use default of 2 hours per session if not defined
                if assignment.type == 'cours':
                    total_hours = module_elem.cours_hours or 2.0
                elif assignment.type == 'td':
                    total_hours = module_elem.td_hours or 2.0
                else:  # tp
                    total_hours = module_elem.tp_hours or 2.0
                
                # Debug: Print hours for each assignment
                print(f"Assignment {idx} (ID:{assignment.id}): Type={assignment.type}, "
                      f"Prof={assignment.professor_id}, Total hours={total_hours}")
                
                if total_hours == 0:
                    print(f"Warning: Assignment {idx} has 0 hours for {assignment.type}, using default 2 hours")
                    total_hours = 2.0
                
                # Use 2-hour sessions as default
                num_sessions = max(1, int(total_hours / 2.0) + (1 if total_hours % 2 != 0 else 0))
                
                for session_idx in range(num_sessions):
                    for day_idx, day in enumerate(self.days):
                        for time_idx, time_slot in enumerate(self.time_slots):
                            for room_idx, room in enumerate(self.classrooms):
                                # Create boolean variable: is this assignment scheduled at this time/place?
                                var_name = f"a{idx}_s{session_idx}_d{day_idx}_t{time_idx}_r{room_idx}"
                                var = self.model.NewBoolVar(var_name)
                                
                                self.schedule_vars[(
                                    idx, session_idx, day_idx, time_idx, room_idx
                                )] = var
            
            # Add constraints
            self._add_scheduling_constraints()
            
            self.log_step(
                "Model Building",
                "success",
                f"Model built with {len(self.schedule_vars)} variables"
            )
            
        except Exception as e:
            self.log_step("Model Building", "failed", str(e))
            raise
    
    def _add_scheduling_constraints(self):
        """Add all scheduling constraints to the model"""
        
        print("Adding scheduling constraints...")
        
        # Constraint 1: Each session must be scheduled exactly once
        for idx, assignment in enumerate(self.assignments):
            module_elem = assignment.module_element
            
            # Use default of 2 hours per session if not defined
            if assignment.type == 'cours':
                total_hours = module_elem.cours_hours or 2.0
            elif assignment.type == 'td':
                total_hours = module_elem.td_hours or 2.0
            else:
                total_hours = module_elem.tp_hours or 2.0
            
            if total_hours == 0:
                total_hours = 2.0
            
            num_sessions = max(1, int(total_hours / 2.0) + (1 if total_hours % 2 != 0 else 0))
            
            for session_idx in range(num_sessions):
                session_vars = [
                    self.schedule_vars[(idx, session_idx, d, t, r)]
                    for d in range(len(self.days))
                    for t in range(len(self.time_slots))
                    for r in range(len(self.classrooms))
                    if (idx, session_idx, d, t, r) in self.schedule_vars
                ]
                if session_vars:
                    self.model.Add(sum(session_vars) == 1)
        
        # Constraint 2: No professor double-booking
        professor_assignments = {}
        for idx, assignment in enumerate(self.assignments):
            prof_id = assignment.professor_id
            if prof_id not in professor_assignments:
                professor_assignments[prof_id] = []
            professor_assignments[prof_id].append(idx)
        
        for prof_id, assignment_indices in professor_assignments.items():
            if len(assignment_indices) > 1:
                print(f"Professor {prof_id} has {len(assignment_indices)} assignments")
                for day_idx in range(len(self.days)):
                    for time_idx in range(len(self.time_slots)):
                        overlapping = []
                        for idx in assignment_indices:
                            assignment = self.assignments[idx]
                            module_elem = assignment.module_element
                            
                            if assignment.type == 'cours':
                                total_hours = module_elem.cours_hours or 2.0
                            elif assignment.type == 'td':
                                total_hours = module_elem.td_hours or 2.0
                            else:
                                total_hours = module_elem.tp_hours or 2.0
                            
                            if total_hours == 0:
                                total_hours = 2.0
                            
                            num_sessions = max(1, int(total_hours / 2.0) + (1 if total_hours % 2 != 0 else 0))
                            
                            for session_idx in range(num_sessions):
                                for room_idx in range(len(self.classrooms)):
                                    key = (idx, session_idx, day_idx, time_idx, room_idx)
                                    if key in self.schedule_vars:
                                        overlapping.append(self.schedule_vars[key])
                        
                        if len(overlapping) > 1:
                            self.model.Add(sum(overlapping) <= 1)
        
        # Constraint 3: No classroom double-booking
        for room_idx in range(len(self.classrooms)):
            for day_idx in range(len(self.days)):
                for time_idx in range(len(self.time_slots)):
                    room_bookings = [
                        var for key, var in self.schedule_vars.items()
                        if key[2] == day_idx and key[3] == time_idx and key[4] == room_idx
                    ]
                    if len(room_bookings) > 1:
                        self.model.Add(sum(room_bookings) <= 1)
        
        # Constraint 4: CRITICAL - No student conflicts (students can't attend multiple classes at same time)
        # Group all assignments by major - students in same major take same courses
        major_assignments = {}
        
        for idx, assignment in enumerate(self.assignments):
            if assignment.module_element and assignment.module_element.module:
                # Get all majors that need this module
                module = assignment.module_element.module
                for major_module in module.major_modules:
                    major_id = major_module.major_id
                    if major_id not in major_assignments:
                        major_assignments[major_id] = []
                    major_assignments[major_id].append(idx)
        
        # For each major, ensure no two assignments overlap in time
        student_conflict_count = 0
        for major_id, assignment_indices in major_assignments.items():
            if len(assignment_indices) > 1:
                print(f"Major {major_id} has {len(assignment_indices)} requirements - adding student conflict constraints")
                
                # For each time slot, ensure at most 1 class from this major
                for day_idx in range(len(self.days)):
                    for time_idx in range(len(self.time_slots)):
                        time_slot_vars = []
                        
                        for idx in assignment_indices:
                            assignment = self.assignments[idx]
                            module_elem = assignment.module_element
                            
                            # Get hours for this assignment type
                            if assignment.type == 'cours':
                                total_hours = module_elem.cours_hours or 2.0
                            elif assignment.type == 'td':
                                total_hours = module_elem.td_hours or 2.0
                            else:
                                total_hours = module_elem.tp_hours or 2.0
                            
                            if total_hours == 0:
                                total_hours = 2.0
                            
                            num_sessions = max(1, int(total_hours / 2.0) + (1 if total_hours % 2 != 0 else 0))
                            
                            # Collect all variables for this assignment at this time slot
                            for session_idx in range(num_sessions):
                                for room_idx in range(len(self.classrooms)):
                                    var_key = (idx, session_idx, day_idx, time_idx, room_idx)
                                    if var_key in self.schedule_vars:
                                        time_slot_vars.append(self.schedule_vars[var_key])
                        
                        # At most 1 class from this major can be scheduled at this time
                        if len(time_slot_vars) > 1:
                            self.model.Add(sum(time_slot_vars) <= 1)
                            student_conflict_count += 1
        
        print(f"   Added {student_conflict_count} student conflict constraints")
        
        # Constraint 5: No overlapping parallel sessions for same module (TD/TD or TP/TP)
        # This is secondary to student conflicts but still important
        module_type_assignments = {}
        
        for idx, assignment in enumerate(self.assignments):
            if assignment.module_element and assignment.module_element.module:
                module_id = assignment.module_element.module_id
                session_type = assignment.type
                
                key = f"{module_id}_{session_type}"
                if key not in module_type_assignments:
                    module_type_assignments[key] = []
                module_type_assignments[key].append(idx)
        
        # Apply constraint for each module+type combination
        parallel_session_count = 0
        for key, assignment_indices in module_type_assignments.items():
            module_id, session_type = key.split('_')
            
            if len(assignment_indices) > 1 and session_type in ['td', 'tp']:
                
                for day_idx in range(len(self.days)):
                    for time_idx in range(len(self.time_slots)):
                        overlapping = []
                        for idx in assignment_indices:
                            assignment = self.assignments[idx]
                            module_elem = assignment.module_element
                            
                            # Get hours for this assignment type
                            if assignment.type == 'cours':
                                total_hours = module_elem.cours_hours or 2.0
                            elif assignment.type == 'td':
                                total_hours = module_elem.td_hours or 2.0
                            else:
                                total_hours = module_elem.tp_hours or 2.0
                            
                            if total_hours == 0:
                                total_hours = 2.0
                            
                            num_sessions = max(1, int(total_hours / 2.0) + (1 if total_hours % 2 != 0 else 0))
                            
                            for session_idx in range(num_sessions):
                                for room_idx in range(len(self.classrooms)):
                                    var_key = (idx, session_idx, day_idx, time_idx, room_idx)
                                    if var_key in self.schedule_vars:
                                        overlapping.append(self.schedule_vars[var_key])
                        
                        if len(overlapping) > 1:
                            # At most 1 of these parallel sessions can be scheduled at this time
                            self.model.Add(sum(overlapping) <= 1)
                            parallel_session_count += 1
        
        print(f"   Added {parallel_session_count} parallel session constraints")
        
        # Constraint 6: Student workload balance (optional but good)
        # This ensures students don't have back-to-back sessions without breaks
        # Implementation depends on your specific requirements
        
        print("All constraints added successfully")
    
    def solve(self):
        """Step 4: Solve the CP-SAT model"""
        try:
            self.log_step("Solving", "in_progress", "Running OR-Tools solver...")
            
            # Check if we have any variables to solve
            if len(self.schedule_vars) == 0:
                print("⚠️  No scheduling variables - using direct schedule creation")
                self.log_step(
                    "Solving",
                    "warning",
                    "No variables to solve - will create schedules directly"
                )
                return "DIRECT"  # Special flag for direct creation
            
            solver = cp_model.CpSolver()
            solver.parameters.max_time_in_seconds = 300.0  # 5 minutes timeout
            solver.parameters.num_search_workers = 8  # Use multiple cores
            solver.parameters.log_search_progress = True  # Enable logging
            
            print(f"Starting solver with {len(self.schedule_vars)} variables...")
            status = solver.Solve(self.model)
            
            if status == cp_model.OPTIMAL:
                print("OPTIMAL solution found!")
                self.log_step(
                    "Solving",
                    "success",
                    "Optimal solution found!",
                    {'status': 'OPTIMAL', 'objective_value': solver.ObjectiveValue()}
                )
                return solver
            elif status == cp_model.FEASIBLE:
                print("FEASIBLE solution found!")
                self.log_step(
                    "Solving",
                    "success",
                    "Feasible solution found!",
                    {'status': 'FEASIBLE'}
                )
                return solver
            else:
                # If solver fails, try direct creation as fallback
                print(f"⚠️  Solver failed (Status: {status}) - falling back to direct schedule creation")
                self.log_step(
                    "Solving",
                    "warning",
                    "Solver couldn't find solution - using direct creation as fallback",
                    {'status': 'INFEASIBLE', 'fallback': 'direct_creation'}
                )
                return "DIRECT"  # Use direct creation as fallback
                
        except Exception as e:
            print(f"⚠️  Solver exception: {str(e)} - falling back to direct schedule creation")
            self.log_step("Solving", "warning", f"Solver error: {str(e)} - using fallback")
            return "DIRECT"
    
    def create_schedules_directly(self):
        """Create schedules directly without OR-Tools optimization"""
        try:
            self.log_step("Direct Schedule Creation", "in_progress", "Creating schedules with simple distribution...")
            
            created_count = 0
            
            # Get academic session
            academic_session = db.session.query(AcademicSession).filter_by(
                id=self.academic_session_id
            ).first()
            
            if not academic_session:
                raise Exception("Academic session not found")
            
            start_date = academic_session.start_date or date.today()
            total_weeks = 15  # Default semester length
            
            days_map = {
                'Monday': 0, 'Tuesday': 1, 'Wednesday': 2,
                'Thursday': 3, 'Friday': 4, 'Saturday': 5
            }
            
            # Simple distribution strategy:
            # - Use first available time slot for each session
            # - Distribute across days
            # - Use first available classroom
            
            time_slot_idx = 0
            day_idx = 0
            room_idx = 0
            
            for assignment in self.assignments:
                module_elem = assignment.module_element
                
                # Get total hours for this assignment type
                if assignment.type == 'cours':
                    total_hours = module_elem.cours_hours or 2.0
                elif assignment.type == 'td':
                    total_hours = module_elem.td_hours or 2.0
                else:
                    total_hours = module_elem.tp_hours or 2.0
                
                if total_hours <= 0:
                    continue
                
                # Calculate number of sessions (2 hours each)
                num_sessions = max(1, int(total_hours / 2.0))
                
                for session_idx in range(num_sessions):
                    # Get time slot, day, room (cycle through available options)
                    time_slot = self.time_slots[time_slot_idx % len(self.time_slots)]
                    day_name = self.days[day_idx % len(self.days)]
                    room = self.classrooms[room_idx % len(self.classrooms)]
                    
                    target_weekday = days_map.get(day_name, 0)
                    
                    # Calculate session times
                    start_dt = datetime.combine(date.today(), time_slot)
                    end_dt = start_dt + timedelta(hours=2)
                    
                    if self.is_recurring:
                        # Create recurring schedule
                        for week_offset in range(total_weeks):
                            week_date = start_date + timedelta(weeks=week_offset)
                            days_to_add = (target_weekday - week_date.weekday()) % 7
                            schedule_date = week_date + timedelta(days=days_to_add)
                            
                            if academic_session.end_date and schedule_date > academic_session.end_date:
                                continue
                            
                            schedule = Schedule(
                                date=schedule_date,
                                start_time=time_slot,
                                end_time=end_dt.time(),
                                time=f"{time_slot.strftime('%H:%M')} - {end_dt.time().strftime('%H:%M')}",
                                session_type=assignment.type,
                                professor_module_element_id=assignment.id,
                                room_id=room.id,
                                academic_session_id=self.academic_session_id,
                                is_generated_by_ai=True,
                                generation_id=self.generation_id,
                                confidence_score=0.75,  # Lower confidence for direct creation
                                status='scheduled',
                                week_number=week_offset + 1
                            )
                            
                            db.session.add(schedule)
                            created_count += 1
                    else:
                        # Free scheduling - one-time session
                        schedule_date = start_date
                        while schedule_date.weekday() != target_weekday:
                            schedule_date += timedelta(days=1)
                        schedule_date += timedelta(weeks=session_idx)
                        
                        if academic_session.end_date and schedule_date > academic_session.end_date:
                            continue
                        
                        schedule = Schedule(
                            date=schedule_date,
                            start_time=time_slot,
                            end_time=end_dt.time(),
                            time=f"{time_slot.strftime('%H:%M')} - {end_dt.time().strftime('%H:%M')}",
                            session_type=assignment.type,
                            professor_module_element_id=assignment.id,
                            room_id=room.id,
                            academic_session_id=self.academic_session_id,
                            is_generated_by_ai=True,
                            generation_id=self.generation_id,
                            confidence_score=0.75,
                            status='scheduled'
                        )
                        
                        db.session.add(schedule)
                        created_count += 1
                    
                    # Cycle to next time/day/room for distribution
                    time_slot_idx += 1
                    if time_slot_idx % 3 == 0:  # Change day every 3 time slots
                        day_idx += 1
                    if day_idx % 5 == 0:  # Change room every 5 days
                        room_idx += 1
            
            db.session.commit()
            
            self.log_step(
                "Direct Schedule Creation",
                "success",
                f"Created {created_count} schedules (recurring: {self.is_recurring})"
            )
            
            return created_count
            
        except Exception as e:
            db.session.rollback()
            self.log_step("Direct Schedule Creation", "failed", str(e))
            raise
    
    def create_schedules(self, solver):
        """Step 5: Create Schedule records from solution"""
        try:
            self.log_step("Schedule Creation", "in_progress", "Creating schedule records...")
            
            created_count = 0
            academic_session = db.session.query(AcademicSession).get(
                self.academic_session_id
            )
            start_date = academic_session.start_date
            
            # Calculate semester duration in weeks
            if academic_session.end_date:
                total_weeks = max(1, ((academic_session.end_date - start_date).days // 7) + 1)
            else:
                total_weeks = 16  # Default 16-week semester
            
            # Days mapping for weekday calculation
            days_map = {
                'Monday': 0, 'Tuesday': 1, 'Wednesday': 2,
                'Thursday': 3, 'Friday': 4, 'Saturday': 5, 'Sunday': 6
            }
            
            # Track created schedules by assignment to avoid duplicates
            created_schedules = {}
            
            for key, var in self.schedule_vars.items():
                if solver.Value(var):
                    idx, session_idx, day_idx, time_idx, room_idx = key
                    
                    assignment = self.assignments[idx]
                    day_name = self.days[day_idx]
                    time_slot = self.time_slots[time_idx]
                    room = self.classrooms[room_idx]
                    
                    # Find the day of week (0=Monday, 6=Sunday)
                    target_weekday = days_map.get(day_name, 0)
                    
                    # Calculate session duration (2 hours as default)
                    start_dt = datetime.combine(date.today(), time_slot)
                    end_dt = start_dt + timedelta(hours=2)
                    
                    assignment_key = f"{assignment.id}_{session_idx}"
                    
                    if self.is_recurring:
                        # RECURRING PATTERN: Same time slot every week for the semester
                        for week_offset in range(total_weeks):
                            # Calculate date for this week
                            week_date = start_date + timedelta(weeks=week_offset)
                            
                            # Adjust to the target weekday
                            days_to_add = (target_weekday - week_date.weekday()) % 7
                            schedule_date = week_date + timedelta(days=days_to_add)
                            
                            # Ensure we don't exceed semester end date
                            if academic_session.end_date and schedule_date > academic_session.end_date:
                                continue
                            
                            # Create unique key for this schedule
                            schedule_key = f"{assignment_key}_{week_offset}"
                            
                            if schedule_key not in created_schedules:
                                schedule = Schedule(
                                    date=schedule_date,
                                    start_time=time_slot,
                                    end_time=end_dt.time(),
                                    time=f"{time_slot.strftime('%H:%M')} - {end_dt.time().strftime('%H:%M')}",
                                    session_type=assignment.type,
                                    professor_module_element_id=assignment.id,
                                    room_id=room.id,
                                    academic_session_id=self.academic_session_id,
                                    is_generated_by_ai=True,
                                    generation_id=self.generation_id,
                                    confidence_score=0.95,
                                    status='scheduled',
                                    week_number=week_offset + 1
                                )
                                
                                db.session.add(schedule)
                                created_count += 1
                                created_schedules[schedule_key] = True
                    else:
                        # FREE SCHEDULING: Different timing each session
                        # Find first occurrence of the day
                        schedule_date = start_date
                        while schedule_date.weekday() != target_weekday:
                            schedule_date += timedelta(days=1)
                        
                        # Add weeks for session index to spread sessions
                        schedule_date += timedelta(weeks=session_idx)
                        
                        # Ensure we don't exceed semester end date
                        if academic_session.end_date and schedule_date > academic_session.end_date:
                            continue
                        
                        if assignment_key not in created_schedules:
                            schedule = Schedule(
                                date=schedule_date,
                                start_time=time_slot,
                                end_time=end_dt.time(),
                                time=f"{time_slot.strftime('%H:%M')} - {end_dt.time().strftime('%H:%M')}",
                                session_type=assignment.type,
                                professor_module_element_id=assignment.id,
                                room_id=room.id,
                                academic_session_id=self.academic_session_id,
                                is_generated_by_ai=True,
                                generation_id=self.generation_id,
                                confidence_score=0.95,
                                status='scheduled'
                            )
                            
                            db.session.add(schedule)
                            created_count += 1
                            created_schedules[assignment_key] = True
            
            db.session.commit()
            
            self.log_step(
                "Schedule Creation",
                "success",
                f"Created {created_count} schedules (recurring: {self.is_recurring})"
            )
            
            return created_count
            
        except Exception as e:
            db.session.rollback()
            self.log_step("Schedule Creation", "failed", str(e))
            raise
    
    def detect_conflicts(self):
        """Step 6: Detect any remaining conflicts"""
        try:
            self.log_step("Conflict Detection", "in_progress", "Checking for conflicts...")
            
            schedules = db.session.query(Schedule).filter_by(
                generation_id=self.generation_id
            ).all()
            
            conflicts_found = 0
            
            # Group schedules by date for efficiency
            schedules_by_date = {}
            for schedule in schedules:
                if schedule.date not in schedules_by_date:
                    schedules_by_date[schedule.date] = []
                schedules_by_date[schedule.date].append(schedule)
            
            # Check for overlapping schedules
            for date_key, date_schedules in schedules_by_date.items():
                for i, schedule1 in enumerate(date_schedules):
                    for schedule2 in date_schedules[i+1:]:
                        # Check time overlap
                        if (schedule1.start_time <= schedule2.start_time < schedule1.end_time or
                            schedule2.start_time <= schedule1.start_time < schedule2.end_time):
                            
                            # Check if same professor
                            pme1 = schedule1.professor_module_element
                            pme2 = schedule2.professor_module_element
                            
                            if pme1 and pme2:
                                # Professor double-booking
                                if pme1.professor_id == pme2.professor_id:
                                    conflict = ScheduleConflict(
                                        schedule_id=schedule1.id,
                                        conflicting_schedule_id=schedule2.id,
                                        conflict_type='professor_double_booking',
                                        severity='critical',
                                        description=f"Professor {pme1.professor.user.name if pme1.professor.user else 'Unknown'} double-booked"
                                    )
                                    db.session.add(conflict)
                                    conflicts_found += 1
                                
                                # Check if parallel sessions for same module
                                me1 = pme1.module_element
                                me2 = pme2.module_element
                                
                                if (me1 and me2 and 
                                    me1.module_id == me2.module_id and 
                                    pme1.type == pme2.type and
                                    pme1.type in ['td', 'tp']):  # Only for TD/TP (parallel sessions)
                                    
                                    conflict = ScheduleConflict(
                                        schedule_id=schedule1.id,
                                        conflicting_schedule_id=schedule2.id,
                                        conflict_type='student_group_conflict',
                                        severity='critical',
                                        description=f"Parallel {pme1.type.upper()} sessions for same module scheduled at same time"
                                    )
                                    db.session.add(conflict)
                                    conflicts_found += 1
                            
                            # Classroom double-booking
                            if schedule1.room_id == schedule2.room_id:
                                conflict = ScheduleConflict(
                                    schedule_id=schedule1.id,
                                    conflicting_schedule_id=schedule2.id,
                                    conflict_type='classroom_double_booking',
                                    severity='critical',
                                    description=f"Classroom {schedule1.room.name if schedule1.room else 'Unknown'} double-booked"
                                )
                                db.session.add(conflict)
                                conflicts_found += 1
            
            db.session.commit()
            
            self.log_step(
                "Conflict Detection",
                "success",
                f"Found {conflicts_found} conflicts"
            )
            
            return conflicts_found
            
        except Exception as e:
            self.log_step("Conflict Detection", "failed", str(e))
            raise
    
    def generate(self):
        """Main generation method - orchestrates the entire process"""
        start_time = datetime.now()
        
        try:
            # Update status
            self.generation_request.status = 'in_progress'
            self.generation_request.started_at = start_time
            db.session.commit()
            
            print(f"Starting timetable generation for request {self.generation_request.id}")
            print(f"Academic Session: {self.academic_session_id}")
            print(f"Is Recurring: {self.is_recurring}")
            
            # Execute generation steps
            self.load_data()
            self.validate_constraints()
            self.build_or_tools_model()
            
            solver = self.solve()
            
            # Handle both solver solutions and direct creation
            if solver == "DIRECT":
                print("Using direct schedule creation")
                created_count = self.create_schedules_directly()
            elif solver:
                print("Using OR-Tools solution")
                created_count = self.create_schedules(solver)
            else:
                raise Exception("Scheduling failed - no solution found")
            
            conflicts_count = self.detect_conflicts()
            
            # Update generation request with results
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            self.generation_request.status = 'completed'
            self.generation_request.completed_at = end_time
            self.generation_request.total_schedules_created = created_count
            self.generation_request.unresolved_conflicts = conflicts_count
            self.generation_request.conflicts_resolved = 0
            
            # Calculate success rate
            valid_assignments = 0
            total_required_sessions = 0
            
            for assignment in self.assignments:
                module_elem = assignment.module_element
                if assignment.type == 'cours':
                    total_hours = module_elem.cours_hours or 2.0
                elif assignment.type == 'td':
                    total_hours = module_elem.td_hours or 2.0
                else:
                    total_hours = module_elem.tp_hours or 2.0
                
                if total_hours > 0:
                    valid_assignments += 1
                    num_sessions = max(1, int(total_hours / 2.0) + (1 if total_hours % 2 != 0 else 0))
                    if self.is_recurring:
                        total_required_sessions += num_sessions * 16  # 16 weeks
                    else:
                        total_required_sessions += num_sessions
            
            self.generation_request.success_rate = (
                (created_count / total_required_sessions * 100)
                if total_required_sessions > 0 else 0
            )
            self.generation_request.generation_time_seconds = duration
            
            db.session.commit()
            
            print(f"\n=== GENERATION COMPLETE ===")
            print(f"Schedules created: {created_count}")
            print(f"Conflicts found: {conflicts_count}")
            print(f"Success rate: {self.generation_request.success_rate:.2f}%")
            print(f"Generation time: {duration:.2f} seconds")
            print(f"Recurring pattern: {self.is_recurring}")
            
            return {
                'status': 'success',
                'schedules_created': created_count,
                'conflicts': conflicts_count,
                'success_rate': self.generation_request.success_rate,
                'duration': duration,
                'is_recurring': self.is_recurring
            }
                
        except Exception as e:
            self.generation_request.status = 'failed'
            self.generation_request.error_message = str(e)
            db.session.commit()
            
            print(f"\n=== GENERATION ERROR ===")
            print(f"Error: {str(e)}")
            
            return {
                'status': 'error',
                'message': str(e)
            }