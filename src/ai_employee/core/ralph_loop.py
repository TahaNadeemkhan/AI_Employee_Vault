from typing import List, Optional, Callable, Dict, Any
import subprocess
import logging
import time
from dataclasses import dataclass, field
from ai_employee.utils.time_utils import get_current_timestamp

@dataclass
class LoopResult:
    success: bool
    iterations: int
    history: List[str] = field(default_factory=list)
    final_output: Optional[str] = None
    error: Optional[str] = None

class RalphLoopManager:
    """
    Manages the 'Ralph Wiggum' persistence loop.
    Iterates on a task until a verification command passes or max retries reached.
    """

    def __init__(self, agent_runner: Callable[[str, List[str]], str], logger: Optional[logging.Logger] = None):
        """
        Args:
            agent_runner: Function that takes (prompt, history) and returns AI response string.
            logger: Optional logger instance.
        """
        self.agent_runner = agent_runner
        self.logger = logger or logging.getLogger("RalphLoop")

    def start_loop(
        self, 
        task_prompt: str, 
        verification_command: str, 
        max_iterations: int = 10,
        file_to_watch: Optional[str] = None
    ) -> LoopResult:
        """
        Executes the loop.
        
        Args:
            task_prompt: The initial instruction to the agent.
            verification_command: Shell command that returns 0 on success.
            max_iterations: Safety limit.
            file_to_watch: Optional file path to check for existence as a fast-fail/success.
        """
        history: List[str] = []
        self.logger.info(f"🔄 Starting Ralph Loop. Task: {task_prompt[:50]}...")

        for i in range(1, max_iterations + 1):
            self.logger.info(f"🔄 Iteration {i}/{max_iterations}")
            
            # 1. Action: Run Agent
            # We construct a context-aware prompt
            current_prompt = task_prompt
            if history:
                current_prompt += "\\n\\nPREVIOUS ATTEMPTS HAVE FAILED. Review the feedback below and fix the issue:\\n"
                current_prompt += "\\n".join(history[-3:]) # Keep last 3 errors context

            try:
                response = self.agent_runner(current_prompt, history)
                # In a real implementation, we'd capture the agent's "thought" or output here
                # For now, we assume the agent performs side-effects (file writing) implicitly
            except Exception as e:
                self.logger.error(f"❌ Agent execution failed: {e}")
                history.append(f"System Error: Agent failed to run: {str(e)}")
                continue

            # 2. Verification: Run Check
            # Check file first if provided (fast check)
            if file_to_watch and self._check_file_moved(file_to_watch):
                 self.logger.info(f"✅ File {file_to_watch} moved/processed. Loop success.")
                 return LoopResult(success=True, iterations=i, history=history, final_output="File processed.")

            # Run explicit verification command
            self.logger.debug(f"🔍 Verifying with: {verification_command}")
            verify_proc = subprocess.run(
                verification_command, 
                shell=True, 
                capture_output=True, 
                text=True
            )

            if verify_proc.returncode == 0:
                self.logger.info("✅ Verification command passed. Loop success.")
                return LoopResult(success=True, iterations=i, history=history, final_output=response)
            
            # 3. Feedback
            error_msg = verify_proc.stderr.strip() or verify_proc.stdout.strip() or "Verification failed with no output."
            feedback = f"Verification Failed (Exit Code {verify_proc.returncode}): {error_msg}"
            self.logger.warning(f"⚠️  {feedback}")
            
            history.append(feedback)
            time.sleep(1) # Breath

        self.logger.error("❌ Max iterations reached.")
        return LoopResult(success=False, iterations=max_iterations, history=history, error="Max iterations reached")

    def _check_file_moved(self, file_path: str) -> bool:
        """Returns True if the file NO LONGER exists (implying it was moved to Done/Approvals)."""
        import os
        return not os.path.exists(file_path)
