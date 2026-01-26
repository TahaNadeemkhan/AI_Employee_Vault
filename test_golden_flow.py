#!/usr/bin/env python3
"""
Real Testing Script for Golden Flow Plan Generator
"""
from pathlib import Path
from ai_employee.core.golden_flow_planner import GoldenFlowPlanGenerator

def test_small_payment():
    """Test 1: Small payment to approved vendor (LOW risk)"""
    print("\n" + "="*60)
    print("TEST 1: Small Payment to Approved Vendor")
    print("="*60)

    vault_path = Path("vault")
    generator = GoldenFlowPlanGenerator(vault_path)

    # Verify handbook loaded
    print(f"\n✓ Handbook loaded: {generator.handbook is not None}")
    print(f"✓ Approved vendors: {generator.handbook.get('approved_vendors', [])}")

    # Create plan
    task_file = vault_path / "Needs_Action" / "TEST_small_payment.md"
    result = generator.create_plan(task_file)

    print(f"\n✓ Plan created: {result['plan_path']}")
    print(f"✓ Requires approval: {result['requires_approval']}")
    print(f"\nRisk Assessment:")
    for dimension, level in result['risk_assessment'].items():
        emoji = "🔴" if level == "high" else "🟡" if level == "medium" else "🟢"
        print(f"  {emoji} {dimension.capitalize()}: {level.upper()}")

    # Verify expected result
    assert result['risk_assessment']['financial'] == 'low', "Expected LOW financial risk"
    assert result['requires_approval'] == False, "Should NOT require approval (all LOW)"

    print("\n✅ TEST 1 PASSED!")
    return True

def test_large_payment():
    """Test 2: Large payment to new vendor (HIGH risk)"""
    print("\n" + "="*60)
    print("TEST 2: Large Payment to New Vendor")
    print("="*60)

    vault_path = Path("vault")
    generator = GoldenFlowPlanGenerator(vault_path)

    # Create test file
    test_file = vault_path / "Needs_Action" / "TEST_large_payment.md"
    test_file.write_text("""---
created: 2026-01-24
status: pending
---

# Large Payment to New Vendor

Pay $299 to NewVendor Inc for project management software.
Invoice #NV-001.
""")

    # Create plan
    result = generator.create_plan(test_file)

    print(f"\n✓ Plan created: {result['plan_path']}")
    print(f"✓ Requires approval: {result['requires_approval']}")
    print(f"\nRisk Assessment:")
    for dimension, level in result['risk_assessment'].items():
        emoji = "🔴" if level == "high" else "🟡" if level == "medium" else "🟢"
        print(f"  {emoji} {dimension.capitalize()}: {level.upper()}")

    # Verify expected result
    assert result['risk_assessment']['financial'] == 'high', "Expected HIGH financial risk"
    assert result['requires_approval'] == True, "Should require approval (HIGH risk)"

    print("\n✅ TEST 2 PASSED!")
    return True

def test_linkedin_post():
    """Test 3: Public LinkedIn post (HIGH communication risk)"""
    print("\n" + "="*60)
    print("TEST 3: LinkedIn Public Post")
    print("="*60)

    vault_path = Path("vault")
    generator = GoldenFlowPlanGenerator(vault_path)

    # Create test file
    test_file = vault_path / "Needs_Action" / "TEST_linkedin_post.md"
    test_file.write_text("""---
created: 2026-01-24
status: pending
---

# LinkedIn Post

Post on LinkedIn about our Q1 revenue growth: "Excited to announce $50K revenue!"
""")

    # Create plan
    result = generator.create_plan(test_file)

    print(f"\n✓ Plan created: {result['plan_path']}")
    print(f"✓ Requires approval: {result['requires_approval']}")
    print(f"\nRisk Assessment:")
    for dimension, level in result['risk_assessment'].items():
        emoji = "🔴" if level == "high" else "🟡" if level == "medium" else "🟢"
        print(f"  {emoji} {dimension.capitalize()}: {level.upper()}")

    # Verify expected result
    assert result['risk_assessment']['communication'] == 'high', "Expected HIGH communication risk"
    assert result['requires_approval'] == True, "Should require approval (PUBLIC post)"

    print("\n✅ TEST 3 PASSED!")
    return True

def test_internal_email():
    """Test 4: Internal team email (ALL LOW)"""
    print("\n" + "="*60)
    print("TEST 4: Internal Team Email")
    print("="*60)

    vault_path = Path("vault")
    generator = GoldenFlowPlanGenerator(vault_path)

    # Create test file
    test_file = vault_path / "Needs_Action" / "TEST_internal_email.md"
    test_file.write_text("""---
created: 2026-01-24
status: pending
---

# Team Update

Email alice@company.com with sprint retrospective notes.
Meeting scheduled for Monday 9 AM.
""")

    # Create plan
    result = generator.create_plan(test_file)

    print(f"\n✓ Plan created: {result['plan_path']}")
    print(f"✓ Requires approval: {result['requires_approval']}")
    print(f"\nRisk Assessment:")
    for dimension, level in result['risk_assessment'].items():
        emoji = "🔴" if level == "high" else "🟡" if level == "medium" else "🟢"
        print(f"  {emoji} {dimension.capitalize()}: {level.upper()}")

    # Verify expected result
    assert result['risk_assessment']['communication'] == 'low', "Expected LOW communication risk (team member)"
    assert result['requires_approval'] == False, "Should NOT require approval (all LOW)"

    print("\n✅ TEST 4 PASSED!")
    return True

if __name__ == "__main__":
    print("\n" + "🎯"*30)
    print("GOLDEN FLOW PLAN GENERATOR - REAL TESTING")
    print("🎯"*30)

    try:
        test_small_payment()
        test_large_payment()
        test_linkedin_post()
        test_internal_email()

        print("\n" + "="*60)
        print("🎉 ALL TESTS PASSED! 🎉")
        print("="*60)
        print("\nPhase 3 Golden Flow is working correctly!")
        print("- Context-aware decision making: ✅")
        print("- Handbook loading: ✅")
        print("- 4-dimension risk assessment: ✅")
        print("- Plan.md generation: ✅")

    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
