from typing import List
from uuid import uuid4

class ResearchSession:
    def __init__(self, objective: str):
        self.session_id = str(uuid4())
        self.objective = objective
        self.agents = []

    def add_agent(self, agent: 'ResearchAgent'):
        self.agents.append(agent)


class ResearchSource:
    POSSIBLE_STATES = [
        "Unexplored",
        "Underexplored",
        "Promising",
        "Saturated"
    ]


    def __init__(self, name: str, url: str = None):
        self.name = name
        self.url = url
        self.actions = []
        self.meaningful_discoveries = []
        self.state = ResearchSource.POSSIBLE_STATES[0]


    def get_action_trace(self):
        return self.actions

    def get_meaningful_discoveries(self):
        return self.meaningful_discoveries

    def add_action(self, action: str):
        self.actions.append(action)

    def add_meaningful_discovery(self, discovery: str):
        self.meaningful_discoveries.append(discovery)

    def mark_saturated(self):
        self.state = ResearchSource.POSSIBLE_STATES[-1]


class ResearchContract: 
    def __init__(
            self,
            assignment: str, 
            parent_objective: str,
            primary_question: str,
            required_questions: List[str],
            secondary_questions: List[str],
            decision_critical_unknowns: List[str],
            scope: str,
            escalation_conditions: str,
        ):
        
        self.assignment = assignment
        self.parent_objective = parent_objective
        self.primary_question = primary_question
        self.required_questions = required_questions
        self.secondary_questions = secondary_questions
        self.decision_critical_unknowns = decision_critical_unknowns
        self.scope = scope
        self.escalation_conditions = escalation_conditions
        self.deliverable = []

    
class ResearchAgent: 
    def __init__(self, name: str, parent: 'ResearchAgent' = None):
        self.name = name
        self.parent = parent
        self.assigned_contracts = []

    def is_chief(self) -> bool:
        return self.parent is None
