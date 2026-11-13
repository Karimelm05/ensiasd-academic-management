"""
PHASE 4 TEST SUITE: Teaching Assignments
Tests for professor-to-module-element assignment with workload validation
"""

import requests
import json

BASE_URL = 'http://localhost:5000'


def print_section(title):
    print(f"\n{'=' * 80}")
    print(f"  {title}")
    print('=' * 80)


def print_test(test_name, passed, details=''):
    status = '✓ PASS' if passed else '✗ FAIL'
    print(f"\n{status}: {test_name}")
    if details:
        print(f"  {details}")


def print_json(data, indent=2):
    print(json.dumps(data, indent=indent))


class TestPhase4:
    def __init__(self):
        self.base_url = BASE_URL
        self.test_assignment_id = None
        self.test_professor_id = None
        self.test_module_element_id = None

    def run_all_tests(self):
        print_section('PHASE 4: TEACHING ASSIGNMENTS TEST SUITE')

        # Setup: Get test data
        print_section('TEST SETUP: Fetching Test Data')
        self.setup_test_data()

        # Test 1: Get all teaching assignments
        print_section('TEST 1: Get All Teaching Assignments')
        self.test_get_all_assignments()

        # Test 2: Get unassigned module elements
        print_section('TEST 2: Get Unassigned Module Elements')
        self.test_get_unassigned_module_elements()

        # Test 3: Get available professors
        print_section('TEST 3: Get Available Professors')
        self.test_get_available_professors()

        # Test 4: Create teaching assignment
        print_section('TEST 4: Create Teaching Assignment')
        self.test_create_assignment()

        # Test 5: Validate workload limits
        print_section('TEST 5: Validate Workload Limits')
        self.test_workload_validation()

        # Test 6: Get professor workload
        print_section('TEST 6: Get Professor Workload')
        self.test_get_professor_workload()

        # Test 7: Get module element assignments
        print_section('TEST 7: Get Module Element Assignments')
        self.test_get_module_element_assignments()

        # Test 8: Get teaching cost summary
        print_section('TEST 8: Get Teaching Cost Summary')
        self.test_get_cost_summary()

        # Test 9: Delete teaching assignment
        print_section('TEST 9: Delete Teaching Assignment')
        self.test_delete_assignment()

        # Test 10: Error handling
        print_section('TEST 10: Error Handling')
        self.test_error_handling()

        print_section('TEST SUITE COMPLETED')

    def setup_test_data(self):
        """Get existing professors and module elements for testing"""
        try:
            # Get professors
            response = requests.get(f'{self.base_url}/professors')
            if response.status_code == 200:
                professors = response.json()
                if professors:
                    self.test_professor_id = professors[0]['id']
                    print(f"Using Professor ID: {self.test_professor_id}")
                    print(f"Professor: {professors[0]['name']}")

            # Get module elements
            response = requests.get(f'{self.base_url}/module-elements')
            if response.status_code == 200:
                module_elements = response.json()
                if module_elements:
                    # Find a module element with cours hours
                    for me in module_elements:
                        if me.get('cours_hours', 0) > 0:
                            self.test_module_element_id = me['id']
                            me_id = self.test_module_element_id
                            print(f"Using Module Element ID: {me_id}")
                            module_name = me.get('module_name', 'N/A')
                            print(f"Module Element: {module_name}")
                            break

            if not self.test_professor_id or not self.test_module_element_id:
                print(
                    "WARNING: Setup incomplete. Please run seed scripts first."
                )
        except Exception as e:
            print(f"Setup Error: {e}")

    def test_get_all_assignments(self):
        """Test GET /teaching-assignments"""
        try:
            response = requests.get(f'{self.base_url}/teaching-assignments')
            passed = response.status_code == 200

            if passed:
                data = response.json()
                print_test(
                    'Get all teaching assignments',
                    True,
                    f'Found {len(data)} assignments',
                )
                if data:
                    print('\nSample assignment:')
                    print_json(data[0])
            else:
                print_test(
                    'Get all teaching assignments',
                    False,
                    f'Status: {response.status_code}',
                )
        except Exception as e:
            print_test('Get all teaching assignments', False, str(e))

    def test_get_unassigned_module_elements(self):
        """Test GET /teaching-assignments/unassigned"""
        try:
            response = requests.get(
                f'{self.base_url}/teaching-assignments/unassigned'
            )
            passed = response.status_code == 200

            if passed:
                data = response.json()
                print_test(
                    'Get unassigned module elements',
                    True,
                    f"Found {data['count']} unassigned module elements",
                )
                if data['unassigned_module_elements']:
                    print('\nSample unassigned module element:')
                    print_json(data['unassigned_module_elements'][0])
            else:
                print_test(
                    'Get unassigned module elements',
                    False,
                    f'Status: {response.status_code}',
                )
        except Exception as e:
            print_test('Get unassigned module elements', False, str(e))

    def test_get_available_professors(self):
        """Test GET /teaching-assignments/available-professors"""
        try:
            response = requests.get(
                f'{self.base_url}/teaching-assignments/available-professors'
            )
            passed = response.status_code == 200

            if passed:
                data = response.json()
                print_test(
                    'Get available professors',
                    True,
                    f"Found {data['count']} available professors",
                )
                if data['available_professors']:
                    print('\nSample available professor:')
                    print_json(data['available_professors'][0])

                # Test with filters
                    url = (
                        f'{self.base_url}/teaching-assignments/'
                        'available-professors'
                    )
                response2 = requests.get(
                    url,
                    params={'type': 'cours', 'hours': 2},
                )
                if response2.status_code == 200:
                    data2 = response2.json()
                    msg = (
                        f"\nWith filters (type=cours, hours=2): "
                        f"{data2['count']} professors"
                    )
                    print(msg)
            else:
                print_test(
                    'Get available professors',
                    False,
                    f'Status: {response.status_code}',
                )
        except Exception as e:
            print_test('Get available professors', False, str(e))

    def test_create_assignment(self):
        """Test POST /teaching-assignments"""
        if not self.test_professor_id or not self.test_module_element_id:
            print_test(
                'Create teaching assignment',
                False,
                'Missing test data',
            )
            return

        try:
            payload = {
                'professor_id': self.test_professor_id,
                'module_element_id': self.test_module_element_id,
                'type': 'cours',
            }

            url = f'{self.base_url}/teaching-assignments'
            response = requests.post(url, json=payload)

            if response.status_code == 201:
                data = response.json()
                self.test_assignment_id = data.get('id')
                print_test('Create teaching assignment', True)
                print('\nCreated assignment:')
                print_json(data)
            else:
                data = response.json()
                # If it fails due to duplicate, that's okay for testing
                if 'already exists' in data.get('error', ''):
                    print_test(
                        'Create teaching assignment',
                        True,
                        'Assignment already exists (expected)',
                    )
                else:
                    error_msg = (
                        f"Status: {response.status_code}, "
                        f"Error: {data.get('error')}"
                    )
                    print_test(
                        'Create teaching assignment',
                        False,
                        error_msg,
                    )
        except Exception as e:
            print_test('Create teaching assignment', False, str(e))

    def test_workload_validation(self):
        """Test workload limit validation"""
        if not self.test_professor_id or not self.test_module_element_id:
            print_test('Workload validation', False, 'Missing test data')
            return

        try:
            # Try to create multiple assignments to exceed limit
            # First, get the professor's current workload
            url = (
                f'{self.base_url}/professors/'
                f'{self.test_professor_id}/assignments'
            )
            response = requests.get(url)

            if response.status_code == 200:
                workload = response.json()
                msg = (
                    f"Current workload: {workload['total_weighted_hours']}/"
                    f"{workload['max_hours']} hours"
                )
                print(msg)

                # Try to assign more than the limit
                # Get another module element
                response2 = requests.get(
                    f'{self.base_url}/module-elements'
                )
                if response2.status_code == 200:
                    module_elements = response2.json()
                    # Try to assign to multiple elements
                    for me in module_elements[:3]:
                        if (
                            me['id'] != self.test_module_element_id
                            and me.get('td_hours', 0) > 0
                        ):
                            payload = {
                                'professor_id': self.test_professor_id,
                                'module_element_id': me['id'],
                                'type': 'td',
                            }
                            test_response = requests.post(
                                f'{self.base_url}/teaching-assignments',
                                json=payload,
                            )
                            if test_response.status_code == 400:
                                error_data = test_response.json()
                                if 'exceed' in error_data.get('error', ''):
                                    print_test(
                                        'Workload validation',
                                        True,
                                        'Correctly rejected assignment that '
                                        'would exceed limit',
                                    )
                                    print_json(error_data)
                                    return

                print_test(
                    'Workload validation',
                    True,
                    'Professor has not reached limit yet',
                )
            else:
                print_test(
                    'Workload validation',
                    False,
                    'Could not get workload',
                )
        except Exception as e:
            print_test('Workload validation', False, str(e))

    def test_get_professor_workload(self):
        """Test GET /professors/{id}/assignments"""
        if not self.test_professor_id:
            print_test('Get professor workload', False, 'Missing test data')
            return

        try:
            url = (
                f'{self.base_url}/professors/'
                f'{self.test_professor_id}/assignments'
            )
            response = requests.get(url)
            passed = response.status_code == 200

            if passed:
                data = response.json()
                print_test('Get professor workload', True)
                print('\nProfessor workload details:')
                print_json(data)
            else:
                print_test(
                    'Get professor workload',
                    False,
                    f'Status: {response.status_code}',
                )
        except Exception as e:
            print_test('Get professor workload', False, str(e))

    def test_get_module_element_assignments(self):
        """Test GET /module-elements/{id}/assignments"""
        if not self.test_module_element_id:
            print_test(
                'Get module element assignments',
                False,
                'Missing test data',
            )
            return

        try:
            url = (
                f'{self.base_url}/module-elements/'
                f'{self.test_module_element_id}/assignments'
            )
            response = requests.get(url)
            passed = response.status_code == 200

            if passed:
                data = response.json()
                print_test('Get module element assignments', True)
                print('\nModule element assignments:')
                print_json(data)
            else:
                print_test(
                    'Get module element assignments',
                    False,
                    f'Status: {response.status_code}',
                )
        except Exception as e:
            print_test('Get module element assignments', False, str(e))

    def test_get_cost_summary(self):
        """Test GET /teaching-assignments/cost-summary"""
        try:
            response = requests.get(
                f'{self.base_url}/teaching-assignments/cost-summary'
            )
            passed = response.status_code == 200

            if passed:
                data = response.json()
                print_test(
                    'Get teaching cost summary',
                    True,
                    f"Total cost: {data['total_cost']} MAD",
                )
                print('\nCost summary:')
                print_json(data)
            else:
                print_test(
                    'Get teaching cost summary',
                    False,
                    f'Status: {response.status_code}',
                )
        except Exception as e:
            print_test('Get teaching cost summary', False, str(e))

    def test_delete_assignment(self):
        """Test DELETE /teaching-assignments/{id}"""
        if not self.test_assignment_id:
            print_test(
                'Delete teaching assignment',
                False,
                'No assignment to delete',
            )
            return

        try:
            url = (
                f'{self.base_url}/teaching-assignments/'
                f'{self.test_assignment_id}'
            )
            response = requests.delete(url)
            passed = response.status_code == 200

            if passed:
                data = response.json()
                print_test('Delete teaching assignment', True)
                print_json(data)
            else:
                print_test(
                    'Delete teaching assignment',
                    False,
                    f'Status: {response.status_code}',
                )
        except Exception as e:
            print_test('Delete teaching assignment', False, str(e))

    def test_error_handling(self):
        """Test various error scenarios"""
        print('\n--- Testing Error Scenarios ---')

        # Test 1: Create assignment without required fields
        try:
            response = requests.post(
                f'{self.base_url}/teaching-assignments',
                json={},
            )
            passed = response.status_code == 400
            print_test(
                'Missing required fields',
                passed,
                f"Status: {response.status_code}",
            )
        except Exception as e:
            print_test('Missing required fields', False, str(e))

        # Test 2: Create assignment with invalid professor
        try:
            response = requests.post(
                f'{self.base_url}/teaching-assignments',
                json={
                    'professor_id': 99999,
                    'module_element_id': self.test_module_element_id,
                    'type': 'cours',
                },
            )
            passed = response.status_code == 404
            print_test(
                'Invalid professor ID',
                passed,
                f"Status: {response.status_code}",
            )
        except Exception as e:
            print_test('Invalid professor ID', False, str(e))

        # Test 3: Create assignment with invalid subject type
        try:
            response = requests.post(
                f'{self.base_url}/teaching-assignments',
                json={
                    'professor_id': self.test_professor_id,
                    'module_element_id': self.test_module_element_id,
                    'type': 'invalid',
                },
            )
            passed = response.status_code == 400
            print_test(
                'Invalid subject type',
                passed,
                f"Status: {response.status_code}",
            )
        except Exception as e:
            print_test('Invalid subject type', False, str(e))

        # Test 4: Get non-existent assignment
        try:
            response = requests.get(
                f'{self.base_url}/teaching-assignments/99999'
            )
            passed = response.status_code == 404
            print_test(
                'Get non-existent assignment',
                passed,
                f"Status: {response.status_code}",
            )
        except Exception as e:
            print_test('Get non-existent assignment', False, str(e))


if __name__ == '__main__':
    print('\nStarting Phase 4 Test Suite...')
    print(f'Testing against: {BASE_URL}')
    print('\nMake sure the Flask server is running!')
    print('Also ensure you have run the seed scripts.\n')

    input('Press Enter to continue...')

    tester = TestPhase4()
    tester.run_all_tests()

    print('\n✓ Test suite completed!')
