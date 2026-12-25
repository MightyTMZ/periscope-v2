"""Taxonomy for research decisions and judgement dimensions"""

DECISIONS = {
    "Persist": "Dig deeper into this",
    "Pivot": "Change research strategy",
    "Expand": "Investigate a newly discovered, relevant question within its scope",
    # An agent that has no subagents does not necessarily need to spawn another agent to expand its investigation. 
    # It can pursue a bounded follow-up by itself
    "Escalate": "Notify the parent of discovery",
    "Report": "Return findings"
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

