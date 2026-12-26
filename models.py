from typing import List
from uuid import uuid4

from research_taxonomy import DEFAULT_BUDGET_CONSERVATION

class ResearchSession:
    def __init__(self, objective: str):
        self.session_id = str(uuid4())
        self.objective = objective
        self.agents = []
        self.shared_budget = DEFAULT_BUDGET_CONSERVATION
        self.shared_research_registry = {}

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

    DEFAULT_BUDGET = 100 # turns
    DEFAULT_TIMEOUT = 10 # minutes

    def __init__(self, name: str, research_session: ResearchSession, parent: 'ResearchAgent' = None):
        self.agent_id = str(uuid4()) # for identifying indivdual agents in the graph to track agent relationships
        self.name = name
        self.research_session = research_session
        self.parent = parent
        self.assigned_contracts = []
        self.inbox = [] # stores incoming messages from another agent
        self.budget = ResearchAgent.DEFAULT_BUDGET
        self.usage = 0
        self.timeout = ResearchAgent.DEFAULT_TIMEOUT
        self.run_duration = 0
        self.children = [] # 1st level child agents

    def get_id(self):
        return self.agent_id

    def get_parent(self):
        if self.parent is None:
            return None

        return self.parent.get_id()

    def get_name(self):
        return self.name

    def get_children(self):
        return self.children

    def get_teammate_agents(self):
        if self.parent is None:
            return []
        return [child for child in self.parent.get_children() if child.get_id() != self.get_id()]

    def is_chief(self) -> bool:
        return self.parent is None

    def send_message(self, recipient: 'ResearchAgent', message: str):
        recipient.inbox.append((self, message))

    def add_research_contract(self, contract: ResearchContract):
        self.assigned_contracts.append(contract)

    def read_latest_message(self):
        if not self.inbox:
            return None
        latest_message = self.inbox[-1]

        return latest_message

    def read_message(self, index: int):
        if index < 0 or index >= len(self.inbox):
            return None
        return self.inbox[index]

    def escalate(self, message: str):
        if self.parent:
            self.send_message(self.parent, message)

    def add_to_research_registry(self, item_type: str, item: str):
        if not hasattr(self.research_session, 'shared_research_registry'):
            self.research_session.shared_research_registry = {}
        if item_type not in self.research_session.shared_research_registry:
            self.research_session.shared_research_registry[item_type] = []
        self.research_session.shared_research_registry[item_type].append(item)
