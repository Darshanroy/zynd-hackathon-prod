from langchain_core.tools import tool
from src.utils.config import get_zynd_agent
from src.tools.rag import get_retriever
from src.core.eligibility_engine import EligibilityEngine
from src.core.schemas import CitizenProfile
from src.utils.validators import validate_age, validate_income, validate_family_size
import json

@tool
def retrieve_policy(query: str) -> str:
    """
    PREMIUM TOOL: Retrieves detailed government policy information.
    Uses Zynd x402 protocol for authorized access to the policy database.
    """
    # Use POLICY agent identity
    zynd_agent = get_zynd_agent("POLICY")
    if zynd_agent:
        print(f"[Zynd Identity] Active: {zynd_agent.agent_config.identity_credential_path} (Seed ends in ...{zynd_agent.agent_config.secret_seed[-5:]})")
    
    # In a real scenario, this would be a paid API call via Zynd
    print(f"[Zynd Agent] Authorizing access for policy query: '{query}'")
    
    retriever = get_retriever()
    docs = retriever.invoke(query)
    
    if not docs:
        return "No specific policy found for this query."
        
    return "\n\n".join([f"Source: {d.metadata.get('source', 'Policy Doc')}\nContent: {d.page_content}" for d in docs])

@tool
def check_eligibility_rules(age: int, income: int, location: str, scheme_name: str) -> str:
    """
    Checks eligibility for a specific scheme based on user profile.
    Uses RAG to find the specific eligibility rules for the scheme.
    """
    # Guardrail AI: Parameter Validation
    try:
        Guard().use(ValidRange(min=0, max=120)).validate(age)
        Guard().use(ValidRange(min=0, max=100000000)).validate(income)
    except Exception as e:
        return f"Validation Error: {str(e)}"

    # Use ELIGIBILITY agent identity
    zynd_agent = get_zynd_agent("ELIGIBILITY")

    query = f"eligibility rules for {scheme_name}"
    print(f"[Tool] Searching ChromaDB for: '{query}'")
    
    retriever = get_retriever()
    docs = retriever.invoke(query)
    
    if not docs:
        return f"Could not find specific eligibility rules for {scheme_name} in the database."
    
    # Return the rules found so the Agent can evaluate them against the profile
    rules_context = "\n".join([d.page_content for d in docs])
    return f"Found the following rules for {scheme_name}:\n{rules_context}\n\nPlease evaluate the user's profile (Age: {age}, Income: {income}, Location: {location}) against these rules."

@tool
def find_benefits_database(profile_summary: str) -> str:
    """
    Searches the benefits database for all schemes matching the profile summary.
    Uses RAG to find relevant schemes.
    """
    # Use BENEFIT agent identity
    zynd_agent = get_zynd_agent("BENEFIT")

    query = f"government schemes and benefits for {profile_summary}"
    print(f"[Tool] Searching ChromaDB for: '{query}'")
    
    retriever = get_retriever()
    docs = retriever.invoke(query)
    
    if not docs:
        return "No specific schemes found matching this profile."
        
    return "Found the following potential schemes:\n" + "\n\n".join([f"- {d.page_content} (Source: {d.metadata.get('source', 'Unknown')})" for d in docs])

@tool
def calculate_structured_eligibility(
    scheme_name: str,
    age: int = None,
    income: float = None,
    location: str = None,
    employment_status: str = None,
    category: str = None,
    family_size: int = None,
    special_conditions: str = None
) -> str:
    """
    Deterministic eligibility checker for well-known government schemes.
    Uses hard-coded official rules — no LLM hallucination possible.
    Supported schemes: PM-KISAN, Ayushman Bharat (PM-JAY), PM-SVANidhi.
    Returns structured JSON verdict with three-tier status.
    """
    # Guardrail: Parameter Validation
    errors = []
    if age is not None:
        v, _, err = validate_age(str(age))
        if not v: errors.append(err)
    if income is not None:
        v, _, err = validate_income(str(income))
        if not v: errors.append(err)
    if family_size is not None:
        v, _, err = validate_family_size(str(family_size))
        if not v: errors.append(err)
        
    if errors:
        return json.dumps({"success": False, "error": f"Validation Error: {', '.join(errors)}"})

    # Build CitizenProfile from flat arguments
    profile = CitizenProfile(
        age=age,
        income=income,
        location=location,
        employment_status=employment_status,
        category=category,
        family_size=family_size,
        special_conditions=special_conditions.split(",") if special_conditions else None
    )

    results = EligibilityEngine.evaluate_all(profile, target_scheme=scheme_name)

    if not results:
        return json.dumps({
            "supported": False,
            "message": f"Scheme '{scheme_name}' is not yet in the structured rule engine. Falling back to LLM-based analysis."
        })

    output = {"supported": True, "scheme_results": {}}
    for name, tier in results.items():
        output["scheme_results"][name] = tier.model_dump()

    return json.dumps(output, indent=2, default=str)

@tool
def verify_citizen_document(file_path: str, profile_json: str = None) -> str:
    """
    Parse a citizen document (PDF/image) using LlamaParse OCR.
    Extracts structured fields (name, income, category, etc.) and optionally
    verifies them against the citizen's profile data.
    Supports: Aadhaar Card, Ration Card, Income Certificate, Caste Certificate, etc.
    """
    from src.utils.document_verifier import document_verifier
    
    if not document_verifier.is_available:
        return json.dumps({
            "success": False,
            "error": "Document verification unavailable. Set LLAMA_CLOUD_API_KEY in .env"
        })

    # Parse the document
    result = document_verifier.parse_document(file_path)
    
    if not result["success"]:
        return json.dumps(result)

    # Cross-reference with profile if provided
    if profile_json:
        try:
            profile_data = json.loads(profile_json)
            verification = document_verifier.verify_against_profile(
                result["extracted_fields"], profile_data
            )
            result["verification"] = verification
        except json.JSONDecodeError:
            result["verification_error"] = "Could not parse profile JSON"

    return json.dumps(result, indent=2, default=str)

@tool
def scrape_policy_updates(keyword: str = None, source: str = None) -> str:
    """
    Fetch recent government policy updates and scheme announcements.
    Can search by keyword (e.g., 'PM-KISAN', 'education') or by source portal.
    Sources: india_gov (National Portal), pib (Press Info Bureau), myscheme (MyScheme Portal).
    """
    from src.tools.policy_scraper import policy_scraper

    if not policy_scraper.is_available:
        return json.dumps({
            "success": False,
            "error": "Scraping libraries not available. Run: pip install requests beautifulsoup4"
        })

    if keyword:
        matches = policy_scraper.search_updates(keyword)
        return json.dumps({
            "success": True,
            "keyword": keyword,
            "matches": matches,
            "count": len(matches)
        }, indent=2, default=str)
    elif source:
        result = policy_scraper.scrape_source(source)
        return json.dumps(result, indent=2, default=str)
    else:
        result = policy_scraper.scrape_all(max_items_per_source=5)
        return json.dumps(result, indent=2, default=str)

@tool
def prefill_application_form(scheme_name: str, profile_json: str) -> str:
    """
    Generate a pre-filled application form for a government scheme.
    Uses the citizen's profile data to auto-fill known fields.
    Supported schemes: PM-KISAN, Ayushman Bharat, PM-SVANidhi (+ generic fallback).
    Returns Markdown form with filled fields, missing fields list, and document checklist.
    """
    from src.utils.form_filler import form_filler

    try:
        profile_data = json.loads(profile_json)
    except json.JSONDecodeError:
        return json.dumps({"success": False, "error": "Invalid profile JSON"})

    result = form_filler.generate_form(scheme_name, profile_data)
    return json.dumps(result, indent=2, default=str)
