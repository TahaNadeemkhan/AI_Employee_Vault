
import os
import shutil
import time
from pathlib import Path
from src.ai_employee.core.task_analyzer import TaskAnalyzer
from src.ai_employee.core.plan_generator import PlanGenerator

def verify_plan_creation_logic():
    """Verify that Plan.md creation logic works correctly."""
    
    print("🧪 Starting Real Verification of Plan Creation Logic...")
    
    # 1. Test Task Analyzer with Real Strings
    print("\n[1] Testing Task Analyzer...")
    
    simple_task = "Delete old log files"
    complex_task = """
    Please send an invoice to client@example.com for $500.
    Then update the sales spreadsheet.
    Finally, email me a confirmation.
    """
    
    is_complex_1, conf_1 = TaskAnalyzer.is_multi_step(simple_task)
    print(f"   Task: '{simple_task}' -> Complex: {is_complex_1}, Conf: {conf_1}%")
    
    is_complex_2, conf_2 = TaskAnalyzer.is_multi_step(complex_task)
    print(f"   Task: '{complex_task.strip()[:20]}...' -> Complex: {is_complex_2}, Conf: {conf_2}%")
    
    if not is_complex_2:
        print("   ❌ Error: Complex task not detected correctly!")
        return False
    else:
        print("   ✅ Task Analyzer working correctly.")
        
    # 2. Test Plan Generator with Real File Output
    print("\n[2] Testing Plan Generator Output...")
    
    mock_path = Path("vault/Needs_Action/TASK_verify.md")
    plan_content = PlanGenerator.create_plan(
        file_path=mock_path,
        content=complex_task,
        requires_approval=True,
        reason="payment_action"
    )
    
    print("\n--- Generated Plan Content ---")
    print(plan_content)
    print("------------------------------")
    
    if "status: pending_approval" in plan_content and "Draft email content" in plan_content:
        print("   ✅ Plan content generated correctly.")
    else:
        print("   ❌ Error: Plan content missing key elements.")
        return False
        
    return True

if __name__ == "__main__":
    success = verify_plan_creation_logic()
    if success:
        print("\n🎉 Verification Successful!")
    else:
        print("\n🔥 Verification Failed!")
        exit(1)
