def requirement_parser(requirement: str) -> str:
    """
    Parses a raw requirement into a structured requirement analysis block.
    """
    print("[TOOL TRACE] Step 1: requirement_parser called")
    return f"""
Requirement Analysis:
- Functional Requirement: {requirement}
- Actor: User
- Action: Login
- Condition: Valid credentials
""".strip()


def test_case_generator(parsed_requirement: str) -> str:
    """
    Generates a test case body using the parsed requirement.
    """
    print("[TOOL TRACE] Step 2: test_case_generator called")
    return f"""
Test Case ID: TC_LOGIN_001
Title: Verify successful login with valid credentials

Preconditions:
- User account exists
- User is on login page

Steps:
1. Enter valid username
2. Enter valid password
3. Click Login button

Expected Result:
- User is redirected to dashboard
- Login is successful
""".strip()


def formatter(parsed_requirement: str, test_case: str) -> str:
    """
    Formats parsed requirement and generated test case into final output.
    """
    print("[TOOL TRACE] Step 3: formatter called")
    return f"""
==================================
FINAL STRUCTURED TEST CASE
==================================

{parsed_requirement}

{test_case}
""".strip()