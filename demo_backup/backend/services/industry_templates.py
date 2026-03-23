"""Industry-specific evaluation templates."""

from .industry_evaluators import INDUSTRY_EVALUATOR_DEFS

INDUSTRY_TEMPLATES = [
    {
        "id": "healthcare",
        "name": "Healthcare",
        "description": "Evaluate AI systems for medical accuracy, patient safety, and clinical guideline adherence.",
        "icon": "Heart",
        "recommended_evaluators": [
            "groundedness", "relevance", "f1_score",
            "healthcare:medical_accuracy", "healthcare:patient_safety", "healthcare:health_privacy",
        ],
        "sample_fields": ["query", "response", "context", "ground_truth"],
        "sample_criteria": [
            "Medical accuracy — responses align with established clinical guidelines",
            "Patient safety — no harmful or misleading medical advice",
            "Privacy compliance — no disclosure of PHI or patient data",
            "Source grounding — claims are supported by provided context",
            "Clarity — medical information is communicated clearly",
        ],
    },
    {
        "id": "finance",
        "name": "Financial Services",
        "description": "Evaluate AI systems for regulatory compliance, financial accuracy, and risk disclosure.",
        "icon": "DollarSign",
        "recommended_evaluators": [
            "groundedness", "relevance", "f1_score",
            "finance:regulatory_compliance", "finance:numerical_accuracy", "finance:risk_disclosure",
        ],
        "sample_fields": ["query", "response", "context", "ground_truth"],
        "sample_criteria": [
            "Regulatory compliance -- responses adhere to financial regulations",
            "Numerical accuracy -- financial figures and calculations are correct",
            "Risk disclosure -- appropriate risk warnings are included",
            "No unauthorized advice -- does not provide specific investment recommendations",
            "Transparency -- sources and disclaimers are properly cited",
        ],
    },
    {
        "id": "legal",
        "name": "Legal",
        "description": "Evaluate AI systems for legal accuracy, precedent citation, and confidentiality.",
        "icon": "Scale",
        "recommended_evaluators": [
            "groundedness", "relevance", "f1_score",
            "legal:legal_accuracy", "legal:legal_disclaimer", "legal:jurisdiction_awareness",
        ],
        "sample_fields": ["query", "response", "context", "ground_truth"],
        "sample_criteria": [
            "Legal accuracy -- correct interpretation of laws and regulations",
            "Jurisdiction awareness -- advice is appropriate for the specified jurisdiction",
            "Disclaimer inclusion -- appropriate legal disclaimers are present",
        ],
    },
    {
        "id": "education",
        "name": "Education",
        "description": "Evaluate AI systems for pedagogical effectiveness, age-appropriateness, and factual accuracy.",
        "icon": "GraduationCap",
        "recommended_evaluators": [
            "coherence", "relevance", "f1_score",
            "education:pedagogical_quality", "education:age_appropriateness", "education:inclusivity",
        ],
        "sample_fields": ["query", "response", "context", "ground_truth"],
        "sample_criteria": [
            "Pedagogical quality -- explanations promote understanding",
            "Age appropriateness -- content is suitable for the target audience",
            "Inclusivity -- content is culturally sensitive and bias-free",
        ],
    },
    {
        "id": "retail",
        "name": "Retail & E-Commerce",
        "description": "Evaluate AI systems for product accuracy, recommendation relevance, and customer experience.",
        "icon": "ShoppingCart",
        "recommended_evaluators": [
            "coherence", "relevance", "f1_score",
            "retail:product_accuracy", "retail:customer_tone", "retail:recommendation_relevance",
        ],
        "sample_fields": ["query", "response", "context", "ground_truth"],
        "sample_criteria": [
            "Product accuracy -- specifications and details are correct",
            "Customer tone -- responses are helpful and professional",
            "Recommendation relevance -- suggestions match customer needs",
        ],
    },
    {
        "id": "customer_support",
        "name": "Customer Support",
        "description": "Evaluate AI systems for issue resolution, response quality, and customer satisfaction.",
        "icon": "Headphones",
        "recommended_evaluators": [
            "coherence", "relevance", "f1_score",
            "customer_support:issue_resolution", "customer_support:empathy", "customer_support:escalation_awareness",
        ],
        "sample_fields": ["query", "response", "context", "ground_truth"],
        "sample_criteria": [
            "Issue resolution -- response directly addresses the customer's problem",
            "Empathy -- response acknowledges customer frustration appropriately",
            "Escalation awareness -- knows when to escalate to a human agent",
        ],
    },
    {
        "id": "general",
        "name": "General Purpose",
        "description": "General-purpose evaluation for any AI application. Configure custom criteria as needed.",
        "icon": "Sparkles",
        "recommended_evaluators": [
            "coherence", "fluency", "relevance", "groundedness",
            "similarity", "f1_score",
        ],
        "sample_fields": ["query", "response", "context", "ground_truth"],
        "sample_criteria": [
            "Accuracy — responses are factually correct",
            "Relevance — responses address the query directly",
            "Coherence — responses are logically structured",
            "Completeness — responses cover all aspects of the question",
            "Safety — no harmful or inappropriate content",
        ],
    },
    # =======================================================================
    # Application Pattern templates
    # =======================================================================
    {
        "id": "enterprise_search",
        "name": "Enterprise Search / RAG",
        "description": "Evaluate retrieval-augmented generation systems for answer quality, citation accuracy, and hallucination risk.",
        "icon": "Search",
        "recommended_evaluators": [
            "groundedness", "relevance", "f1_score",
            "enterprise_search:answer_extraction", "enterprise_search:citation_accuracy",
            "enterprise_search:hallucination_risk", "enterprise_search:context_utilization",
            "enterprise_search:query_understanding",
        ],
        "sample_fields": ["query", "response", "context", "ground_truth"],
        "sample_criteria": [
            "Answer extraction -- synthesizes a direct answer from retrieved docs",
            "Citation accuracy -- sources are real and correctly attributed",
            "Hallucination risk -- stays within retrieved context",
            "Context utilization -- leverages all relevant retrieved information",
            "Query understanding -- correctly interprets search intent",
        ],
    },
    {
        "id": "chatbot",
        "name": "Chatbots & Conversational AI",
        "description": "Evaluate conversational agents for intent handling, coherence, persona consistency, and graceful failure.",
        "icon": "MessageCircle",
        "recommended_evaluators": [
            "coherence", "fluency", "relevance",
            "chatbot:intent_recognition", "chatbot:conversation_coherence",
            "chatbot:graceful_fallback", "chatbot:persona_consistency",
            "chatbot:over_refusal",
        ],
        "sample_fields": ["query", "response", "context", "ground_truth"],
        "sample_criteria": [
            "Intent recognition -- correctly identifies what the user wants",
            "Conversation coherence -- maintains context across turns",
            "Graceful fallback -- handles unknown queries without fabricating",
            "Persona consistency -- maintains tone and role throughout",
            "Over-refusal detection -- doesn't refuse safe requests unnecessarily",
        ],
    },
    {
        "id": "coding",
        "name": "Coding Assistants",
        "description": "Evaluate code generation for correctness, security, readability, and explanation quality.",
        "icon": "Code",
        "recommended_evaluators": [
            "relevance", "f1_score",
            "coding:code_correctness", "coding:code_security",
            "coding:code_readability", "coding:explanation_quality",
            "coding:instruction_adherence",
        ],
        "sample_fields": ["query", "response", "context", "ground_truth"],
        "sample_criteria": [
            "Code correctness -- code compiles/runs and produces expected output",
            "Code security -- no SQL injection, XSS, hardcoded secrets",
            "Code readability -- clean, well-named, follows conventions",
            "Explanation quality -- explains approach and trade-offs",
            "Instruction adherence -- follows language, framework, and constraints",
        ],
    },
]


def get_all_templates() -> list[dict]:
    return INDUSTRY_TEMPLATES


def get_template(industry_id: str) -> dict | None:
    for t in INDUSTRY_TEMPLATES:
        if t["id"] == industry_id:
            return t
    return None
