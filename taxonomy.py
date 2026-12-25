"""Taxonomy for research decisions and judgement dimensions"""

DEFAULT_BUDGET_CONSERVATION = 1000 # research units, prevent infinite research loops

# E.g. 
# Orchestrator: 1,000 research units
# │
# ├── Product Research:          250
# │   ├── Documentation:         100
# │   ├── Feature Analysis:       80
# │   └── Retained Budget:        70
# │
# ├── Pricing Research:          150
# ├── Customer Research:         250
# ├── Strategic Research:        200
# └── Orchestrator Reserve:      150

SHARED_RESEARCH_REGISTRY_ITEM_TYPES = {
    "Questions": "Research questions already assigned.",
    "Completed investigations": "Investigations that have been completed.",
    "Sources": "Sources already retrieved.",
    "Evidence": "Evidence already extracted.",
    "Active branches": "Active research branches.",
    "Dependencies": "Outstanding dependencies.",
    "Hypotheses": "Existing hypotheses.",
}

DECISIONS = {
    "Persist": "Dig deeper into this",
    "Pivot": "Change research strategy",
    "Expand": "Investigate a newly discovered, relevant question within its scope",
    # An agent that has no subagents does not necessarily need to spawn another agent to expand its investigation. 
    # It can pursue a bounded follow-up by itself
    "Escalate": "Notify the parent of discovery",
    "Report": "Return findings",
    "Delegate": "Break the task into sub-tasks and assign them to subagents. Act as the coordinator for their efforts",
}


RESEARCH_JUDGEMENT_DIMENSIONS = {
    "Coverage": "Have I investigated what I was asked to investigate?",
    "Evidence quality": "Do I have sufficiently reliable evidence?",
    "Uncertainty": "What important things remain unknown?",
    "Contradiction": "What doesn't fit my current understanding?",
    "Discovery potential": "What might I be overlooking?",
    "Information gain": "Am I still learning anything meaningful?",
    "Decision value": "What additional information materially improve the outcome?",
}


QUESTION_IMPORTANCE = {
    "Critical": "This question is of high importance and must be addressed",
    "High": "This question is relevant but not urgent",
    "Medium": "This question is of medium importance and can be deferred",
    "Low": "This question is of low importance and can be ignored",
}


QUESTION_STATUS = {
    "Supported": "The question is supported by evidence",
    "Partial": "The question is partially supported by evidence",
    "Contested": "The question is challenged by contradictory evidence",
    "Inconclusive": "The question cannot be conclusively answered",
    "Unexplored": "The question has not been meaningfully investigated",
}


RESEARCH_COVERAGE = {
    "UNEXPLORED": "No meaningful investigation yet",
    "INVESTIGATING": "Research is underway",
    "PARTIAL": "Some relevant information has been discovered",
    "SUPPORTED": "Sufficient evidence supports an answer",
    "CONTESTED": "Material contradictory evidence exists",
    "INCONCLUSIVE": "Available evidence does not establish an answer",
    "EXHAUSTED": "Reasonable research approaches have been attempted",
    "OUT_OF_SCOPE": "The question belongs elsewhere"
}

# Continue when
PERSISTENCE_RULES = [
    "A required question remains uninvestigated.",
    "A decision-critical question is only partially resolved and a promising research approach remains available",
    "A newly discovered dependency prevents a reliable answer",
    "A material contradiction has emerged.",
    "A promising source remains partially explored.",
    "The current research strategy continues to produce meaningful information.",
    "A specific uncertainty can probably be reduced through an identifiable next action.",
    "The current evidence is insufficient for the intended conclusion.",
    "The next action has positive expected research value.",
]

STOPPING_RULES = [
    "A sufficient answer has been obtained for all required questions",
    "A justified inconclusive result",
    "A documented explanation of why it cannot reasonably be answered.",
    "Been explicitly reassigned or deffered by the parent"
]

# Completion does not require knowing everything, only enough to satisfy the stopping rules

EVIDENCE_QUALITY = {
    "Authority": "Is the source in a position to know?",
    "Directness": "Does the evidence directly establish the claim?",
    "Independence": "Is this genuinely independent evidence?",
    "Specificity": "Does it answer the precise question?",
    "Recency": "Is it sufficiently current?",
    "Context": "Are important qualifications understood?",
    "Incentives": "Does the source have an incentive to misrepresent the information?",
    "Traceability": "Can the finding be traced to its original source?",
    "Consistency": "Does it agree with other credible evidence?",
}

EVIDENCE_STRENGTHS = [
    "Strong",
    "Potentially Strong",
    "Moderate",
    "Weak",
    "Insufficient"
]

EVIDENCE_EXAMPLES = [
    {"Source": "Company pricing page", "Claim": "Published subscription price", "Evidential strength": "Strong"},
    {"Source": "Company pricing page", "Claim": "Actual average customer spending", "Evidential strength": "Weak"},
    {"Source": "Company homepage", "Claim": "Intended market positioning", "Evidential strength": "Strong"},
    {"Source": "Company homepage", "Claim": "Actual customer satisfaction", "Evidential strength": "Weak"},
    {"Source": "Customer review", "Claim": "This customer's reported experience", "Evidential strength": "Potentially strong"},
    {"Source": "Customer review", "Claim": "The experience of all customers", "Evidential strength": "Weak"},
    {"Source": "Job advertisement", "Claim": "Company is recruiting for a capability", "Evidential strength": "Strong"},
    {"Source": "Job advertisement", "Claim": "Company will successfully enter a market", "Evidential strength": "Weak"}
]


RESIDUAL_UNCERTAINTY_RULE = """The purpose of research is not necessarily to eliminate uncertainty. 
It is to reduce uncertainty to improve a decision. High uncertainty does not automatically justify more research. 
Residual uncertainty may remain even after thorough investigation, and this is acceptable as long as the stopping rules are satisfied.

Low uncertainty does not automatically justify stopping. A small remaining uncertainty could still be decisiive. 
Ask the question: "Could resolving this uncertainty change conclusion my parent agent will reach?"
If the answer is yes, further research may be warranted; if no, it may be acceptable to stop despite residual uncertainty.
"""

COMMON_CONTRADICTION_TYPES = [
    {
        "type": "Two different prices", 
        "potential_explanation": "Regional variation, billing frequency, outdated information", 
        "research_response": "Verify scope and dates"
    },
    {
        "type": "Marketing vs. documentation",
        "potential_explanation": "Simplified messaging or actual limitation",
        "research_response": "Inspect precise definitions"
    },
    {
        "type": "Old vs. new information",
        "potential_explanation": "Product or strategy change",
        "research_response": "Establish a timeline"
    },
    {
        "type": "Company claim vs. customer report",
        "potential_explanation": "Different use cases or product versions",
        "research_response": "Investigate conditions"
    },
    {
        "type": "Evidence vs. hypothesis",
        "potential_explanation": "Incorrect hypothesis",
        "research_response": "Reevaluate explanations"
    }
]

CONTRADICTION_PERSISTENCE_RULE = "Persist when resolving a contradiction could materially alter the conclusion and a promising way to resolve it exists."
CONTRADICTION_STOPPING_RULE = "Stop when a contradiction has been resolved, explained, established as immaterial, or documented as unresolved after reasonable investigation. Any important unresolved contradiction must be documented in the final report."


# Peripheral signals - Is there something important I haven't thought to look for?
PERIPHERAL_SIGNAL_TRIGGERS  = [
    { "trigger": "Unexpected terminology", "question_generated": "What does this mean, and why is it being used?" },
    { "trigger": "Unexpected product", "question_generated": "Why does this company offer this?" },
    { "trigger": "Unexpected customer segment", "question_generated": "Is the company entering a different market?" },
    { "trigger": "Unexpected limitation", "question_generated": "What is the commercial or operational consequence?" },
    { "trigger": "Repeated complaint", "question_generated": "Does this represent a broader customer problem?" },
    { "trigger": "New business relationship", "question_generated": "What does this relationship enable?" },
    { "trigger": "Disappearing feature", "question_generated": "Why was it removed or deemphasized?" },
    { "trigger": "Newly introduced pricing metric", "question_generated": "Is the monetization model changing?" },
    { "trigger": "Unusual emphasis", "question_generated": "Why is the company drawing attention to this?" },
    { "trigger": "Meaningful absence", "question_generated": "Would we reasonably expect this information to exist?" },
    { "trigger": "Outlier", "question_generated": "What makes this observation different?" },
    { "trigger": "Sudden historical change", "question_generated": "What might have caused the change?" }
]

PERIPHERAL_VISION_RULE = """An interesting discovery does not automatically imply a valuable suggestion. 
Evaluate against four questions: 
- Is this relevant to my assignment?
If yes, expand the investigation. If relevant but beyond scope or resources, escalate.
- Could this affect the broader founder objective?
- Is there a realistic way to investigate it?
If yes, investigate further. If no, consider deprioritizing or escalating.
- Am I the appropriate person to investigate this based on my assignment, primary objective, required questions, secondary questions, decision critical unknowns, or scope?
If no, send a research lead upstream. 
"""


# Marginal information gain
# Evaluate whether additional information provides meaningful insight/value.
# Consider the cost of obtaining the information versus the potential benefit it provides.
# If the expected value of the information is low relative to the effort required, it may be research diminishing.

EXAMPLE_RESEARCH_TRAJECTORY = [
    {"action": "Read pricing page", "result": "Discovered three plans and published prices", "information_gain": "Very high"},
    {"action": "Read pricing FAQ", "result": "Discovered annual discounts", "information_gain": "Medium"},
    {"action": "Read usage documentation", "result": "Discovered credit restrictions", "information_gain": "Very high"},
    {"action": "Read customer review", "result": "Discovered usage-related complaint", "information_gain": "Medium"},
    {"action": "Read comparison article", "result": "Repeated published prices", "information_gain": "None"},
    {"action": "Read another comparison", "result": "Repeated published prices", "information_gain": "None"},
    {"action": "Read another pricing review", "result": "Confirmed existing information from the same source", "information_gain": "None"},
    {"action": "Read commercial terms", "result": "Discovered additional usage conditions", "information_gain": "High"}
]

SATURATION_RULE = """Saturation occurs when additional research yields diminishing returns.
Distinguish between local and global saturation: 

- Local saturation: A particular source, query, or research strategy is no longer productive.
- Global saturation: The remaining reasonable research approaches are unlikely to produce meaningful additional evidence.
"""


INFORMATION_GAIN_CATEGORIES = {
    "Novel factual evidence": "Information that presents new, verifiable facts not previously known. Helps establish a previously unknown fact.",
    "Corroboration": "Information that strengthens a material claim through independent evidence.",
    "Uncertainty reduction": "Narrows the range of plausible outcomes or explanations, reducing ambiguity and increasing confidence in the current understanding.",
    "Contradiction discovery": "Challenges an existing finding",
    "Contradiction resolution": "Explains an inconsistency",
    "Hypothesis discrimination": "Helps distinguish between competing explanations",
    "New lead discovery": "Reveals a valuable new investigation",
    "Research constraint discovery": "Establishes why something cannot be determined"
}

EXPECTED_VALUE_OF_FURTHER_RESEARCH = """
What is the most valuable research action I could perform next, and is that action more valuable than reporting what I already know?
"""

# This is closely related to the value-of-information and value-of-computation concepts in decision theory. A metareasoning system selects further investigative or computational actions based on how much they are expected to improve the resulting decision.
# https://aima.eecs.berkeley.edu/~russell/papers/ptai13-intelligence.pdf#page=8

NEXT_ACTION_EVALUATION = {
    "Decision impact": "	How much could the answer affect the parent objective?",
    "Resolution potential": "How likely is this action to improve the answer?",
    "Evidence improvement": "Could it produce more authoritative or independent evidence?",
    "Discovery potential": "Could it uncover a consequential new lead?",
    "Remaining uncertainty": "Is there meaningful uncertainty to resolve?",
    "Redundancy": "How likely is this action to repeat existing evidence?",
    "Cost": "How much time and money will it consume?",
    "Opportunity cost": "Is another available investigation more valuable?"
}

DELEGATE_THRESHOLD  = [
    "Each subagent has a distinct, answerable objective",
    "Requires substantial independent work or specialist analysis.",
    "Can be performed with limited additional context", 
    "Has sufficient expected value",
    "Is not already being performed",
    "Justifies the overhead of delegation",
    "If none are satisfied, delegation may not be justified and should peform the follow-up action itself."
]


# Rules for determining when to pivot the research strategy.
PIVOT_RULES = [
    "Multiple sources repeat the same original information", 
    "The current source cannot answer the real question.",
    "The current search terminology is ineffective.",
    "The company does not directly disclose the information.",
    "Another type of evidence could better establish the answer.",
    "The current research approach has reached local saturation.",
    "New information changes the nature of the investigation.",
]

EXAMPLE_PIVOT_SCENARIOS = [
    {"scenario": "Company does not disclose revenue", "action": "Investigate defensible estimation methods"},
    {"scenario": "Homepage provides vague feature descriptions", "action": "Investigate product documentation"},
    {"scenario": "Pricing is not publicly disclosed", "action": "Investigate comparable contracts and customer reports"},
    {"scenario": "Current website does not reveal strategic change", "action": "Investigate historical website versions"},
    {"scenario": "Company claims strong adoption", "action": "Investigate independent customer evidence"},
    {"scenario": "Multiple articles repeat the same announcement", "action": "Locate the original announcement"},
    {"scenario": "Direct evidence is inaccessible", "action": "Identify observable indirect indicators"},
    {"scenario": "Search results are dominated by generic content", "action": "Change terminology or source category"}
]

EXPAND_RULES = [
    "A discovery reveals a previously unknown dependency.",
    "The original question was based on an incomplete assumption.",
    "A relevant anomaly appears.",
    "A newly discovered distinction changes how the question should be answered.",
    "A weak signal has meaningful implications for the assignment.",
    "An inexpensive follow-up could establish a valuable insight."
]

ESCALATE_RULES = [
    "A discovery materially affects the broader investigation.",
    "Another agent would be better positioned to investigate a lead.",
    "It discovers information that invalidates a parent assumption.",
    "It identifies an important question beyond its scope.",
    "Resolving an uncertainty requires more resources than allocated.",
    "A dependency requires another agent's findings.",
    "Further investigation is potentially valuable but not justified within its local assignment."
]

REPORT_STATUSES = {
    "SATISFIED": "The evidence requirements and essential questions have been satisfied",
    "SATURATED": "Remaining accessible approaches offer little meaningful new information",
    "LOW_VALUE": "Further research is unlikely to justify its cost",
    "INCONCLUSIVE": "Available evidence cannot distinguish competing explanations",
    "BLOCKED": "Required information cannot be accessed or established",
    "BUDGET_EXHAUSTED": "The allocated research resources are depleted",
    "SUPERSEDED": "Another agent or new evidence has made the assignment unnecessary",
    "CANCELLED": "The parent has terminated the assignment"
}