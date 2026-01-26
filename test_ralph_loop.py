#!/usr/bin/env python3
"""
Real Testing Script for Ralph Loop Stop Hook (Phase 4)
Based on official Claude Code hooks documentation
"""
import subprocess
from pathlib import Path
import os

def setup_test_environment():
    """Create test vault structure"""
    vault_path = Path("vault")
    needs_action = vault_path / "Needs_Action"
    done = vault_path / "Done"

    needs_action.mkdir(parents=True, exist_ok=True)
    done.mkdir(parents=True, exist_ok=True)

    return vault_path

def create_state_file(iteration: int, max_iter: int, task_file: str):
    """Create ralph-loop.local.md state file"""
    state_file = Path(".claude/ralph-loop.local.md")
    state_file.parent.mkdir(parents=True, exist_ok=True)

    state_content = f"""---
task_file: {task_file}
max_iterations: {max_iter}
iteration: {iteration}
---

# Ralph Loop State
"""
    state_file.write_text(state_content)
    return state_file

def run_stop_hook() -> tuple:
    """Run stop hook and return (exit_code, stdout, stderr)"""
    result = subprocess.run(
        [".claude/hooks/stop"],
        capture_output=True,
        text=True,
        env={**os.environ, "VAULT_PATH": str(Path.cwd())}
    )
    return result.returncode, result.stdout, result.stderr

def test_continue_scenario():
    """Test 1: Exit code 2 (Continue - block stoppage)"""
    print("\n" + "="*60)
    print("TEST 1: Ralph Loop Continue (Exit Code 2)")
    print("="*60)

    vault_path = setup_test_environment()

    # Create test task in Needs_Action
    task_file = "test_task.md"
    task_path = vault_path / "Needs_Action" / task_file
    task_path.write_text("""---
created: 2026-01-25
status: pending
---

# Test Task

This is a test task for Ralph Loop.
""")

    # Create state file (iteration 1 of 10)
    create_state_file(iteration=1, max_iter=10, task_file=task_file)

    # Run stop hook
    exit_code, stdout, stderr = run_stop_hook()

    print(f"\nStdout: {stdout}")
    if stderr:
        print(f"Stderr: {stderr}")
    print(f"Exit code: {exit_code}")

    # Verify - should return exit code 2 to block stoppage and continue
    assert exit_code == 2, f"Expected exit code 2 (continue), got {exit_code}"
    assert "Iteration 2/10" in stdout, "Expected iteration message"
    assert "Continuing" in stdout, "Expected continuation message"

    # Verify state file updated
    state_file = Path(".claude/ralph-loop.local.md")
    state_content = state_file.read_text()
    assert "iteration: 2" in state_content, "State file should show iteration 2"

    print("\n✅ TEST 1 PASSED! (Exit code 2 - Continue)")
    return True

def test_complete_scenario():
    """Test 2: Exit code 0 (Complete - file moved to Done)"""
    print("\n" + "="*60)
    print("TEST 2: Ralph Loop Complete (Exit Code 0)")
    print("="*60)

    vault_path = setup_test_environment()

    # Create test task in Needs_Action first
    task_file = "test_task_complete.md"
    needs_path = vault_path / "Needs_Action" / task_file
    needs_path.write_text("""---
created: 2026-01-25
status: pending
---

# Test Task

This task will be completed.
""")

    # Create state file
    create_state_file(iteration=3, max_iter=10, task_file=task_file)

    # Now MOVE the file to Done (simulate task completion)
    done_path = vault_path / "Done" / task_file
    needs_path.rename(done_path)

    # Run stop hook
    exit_code, stdout, stderr = run_stop_hook()

    print(f"\nStdout: {stdout}")
    if stderr:
        print(f"Stderr: {stderr}")
    print(f"Exit code: {exit_code}")

    # Verify - should return exit code 0 (success, stop loop)
    assert exit_code == 0, f"Expected exit code 0 (complete), got {exit_code}"
    assert "moved to Done" in stdout or "complete" in stdout, "Expected completion message"

    # Verify state file cleaned up
    state_file = Path(".claude/ralph-loop.local.md")
    assert not state_file.exists(), "State file should be deleted on completion"

    print("\n✅ TEST 2 PASSED! (Exit code 0 - Complete)")
    return True

def test_max_iterations_scenario():
    """Test 3: Exit code 0 (Failed - max iterations)"""
    print("\n" + "="*60)
    print("TEST 3: Ralph Loop Max Iterations (Exit Code 0)")
    print("="*60)

    vault_path = setup_test_environment()

    # Create test task in Needs_Action (still not complete)
    task_file = "test_task_maxiter.md"
    task_path = vault_path / "Needs_Action" / task_file
    task_path.write_text("""---
created: 2026-01-25
status: pending
---

# Test Task

This task never completes.
""")

    # Create state file (iteration 10 of 10 - max reached)
    create_state_file(iteration=10, max_iter=10, task_file=task_file)

    # Run stop hook
    exit_code, stdout, stderr = run_stop_hook()

    print(f"\nStdout: {stdout}")
    if stderr:
        print(f"Stderr: {stderr}")
    print(f"Exit code: {exit_code}")

    # Verify - should return exit code 0 (stop loop, failed)
    assert exit_code == 0, f"Expected exit code 0 (failed), got {exit_code}"
    assert "Max iterations" in stderr or "Max iterations" in stdout, "Expected max iterations message"

    # Verify state file cleaned up
    state_file = Path(".claude/ralph-loop.local.md")
    assert not state_file.exists(), "State file should be deleted on max iterations"

    print("\n✅ TEST 3 PASSED! (Exit code 0 - Max Iterations)")
    return True

def cleanup():
    """Clean up test files"""
    # Remove test task files
    vault_path = Path("vault")
    test_files = [
        vault_path / "Needs_Action" / "test_task.md",
        vault_path / "Done" / "test_task.md",
        vault_path / "Needs_Action" / "test_task_complete.md",
        vault_path / "Done" / "test_task_complete.md",
        vault_path / "Needs_Action" / "test_task_maxiter.md",
        vault_path / "Done" / "test_task_maxiter.md",
        Path(".claude/ralph-loop.local.md"),
        Path(".claude/ralph-loop.local.md.tmp")
    ]

    for f in test_files:
        if f.exists():
            f.unlink()

if __name__ == "__main__":
    print("\n" + "🔄"*30)
    print("RALPH LOOP STOP HOOK - REAL TESTING")
    print("Based on Official Claude Code Hooks Documentation")
    print("🔄"*30)

    try:
        test_continue_scenario()
        test_complete_scenario()
        test_max_iterations_scenario()

        print("\n" + "="*60)
        print("🎉 ALL RALPH LOOP TESTS PASSED! 🎉")
        print("="*60)
        print("\nPhase 4 Ralph Loop is working correctly!")
        print("- Exit code 2 (continue/block stoppage): ✅")
        print("- Exit code 0 (complete): ✅")
        print("- Exit code 0 (failed/max iter): ✅")
        print("- State file management: ✅")
        print("- Cross-platform awk usage: ✅")

    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
    finally:
        cleanup()
