from typing import Tuple
import re

class TaskAnalyzer:
    """Analyzes tasks to determine complexity and structure."""
    
    # Heuristics for multi-step tasks
    ACTION_VERBS = ['send', 'email', 'create', 'generate', 'post', 'schedule', 'write', 'update', 'analyze', 'review']
    STEP_INDICATORS = [r'\d+\.', r'- \[ \]', r'first', 'then', 'finally']
    MULTIPLE_RECIPIENTS = [r'and', r',', r'&']
    
    @staticmethod
    def is_multi_step(task_text: str) -> Tuple[bool, int]:
        """
        Determine if a task is complex/multi-step.
        
        Args:
            task_text: The content of the task description.
            
        Returns:
            Tuple[bool, int]: (is_multi_step, confidence_score 0-100)
        """
        text_lower = task_text.lower()
        confidence = 0
        
        # 1. Check for multiple action verbs
        verb_count = sum(1 for verb in TaskAnalyzer.ACTION_VERBS if verb in text_lower)
        if verb_count >= 3:
            confidence += 40
        elif verb_count == 2:
            confidence += 20
            
        # 2. Check for explicit steps (numbered lists)
        step_count = sum(1 for indicator in TaskAnalyzer.STEP_INDICATORS if re.search(indicator, task_text))
        if step_count > 0:
            confidence += 30
            
        # 3. Check for multiple targets/recipients
        if ' and ' in text_lower and ('email' in text_lower or 'send' in text_lower):
            confidence += 20
            
        # 4. Length check (longer tasks are usually more complex)
        if len(task_text.split()) > 30:
            confidence += 15
            
        # Cap confidence at 100
        confidence = min(confidence, 100)
        
        # Threshold for multi-step classification
        return confidence >= 50, confidence