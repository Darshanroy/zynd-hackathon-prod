from typing import Dict, Any, List, Optional
from src.core.schemas import CitizenProfile, EligibilityThreeTier

class EligibilityEngine:
    """
    Deterministic engine for verifying eligibility for predefined schemes.
    """
    
    @staticmethod
    def check_pm_kisan(profile: CitizenProfile) -> EligibilityThreeTier:
        """
        Evaluate eligibility for Pradhan Mantri Kisan Samman Nidhi (PM-KISAN).
        """
        reasons = []
        status = "eligible"
        missing = []
        
        # 1. Occupation Check
        if profile.employment_status:
            emp = profile.employment_status.lower()
            if "farmer" not in emp:
                 status = "not_eligible"
                 reasons.append("Citizen is not a farmer. PM-KISAN is exclusively for land-holding farmers.")
        else:
            status = "possibly_eligible"
            missing.append("Confirmation of farmer/landholder status")

        # 2. Income Tax Check
        if profile.special_conditions:
            if any("income tax payer" in str(c).lower() for c in profile.special_conditions):
                status = "not_eligible"
                reasons.append("Income tax payers from the last assessment year are excluded.")

        # 3. Professional Exclusion
        professional_keywords = ["doctor", "engineer", "lawyer", "chartered accountant", "architect"]
        if profile.employment_status:
            if any(p in profile.employment_status.lower() for p in professional_keywords):
                status = "not_eligible"
                reasons.append("Registered professionals (doctors, engineers, lawyers, etc.) are excluded.")

        # Final synthesis
        if status == "eligible":
            headline = "You qualify for PM-KISAN (₹6,000 per year)"
            explanation = "You appear to meet the primary criteria as a land-holding farmer without professional exclusions."
        elif status == "possibly_eligible":
            headline = "You likely qualify for PM-KISAN"
            explanation = "Based on your situation, you may qualify, but we need to confirm your land-holding status."
        else:
            headline = "Not Eligible for PM-KISAN"
            explanation = " | ".join(reasons) if reasons else "Does not meet mandatory criteria."

        return EligibilityThreeTier(
            status=status,
            status_emoji="✅" if status == "eligible" else "⚠️" if status == "possibly_eligible" else "❌",
            headline=headline,
            explanation=explanation,
            missing_for_eligible=missing,
            confidence=0.9 if status != "possibly_eligible" else 0.6
        )

    @staticmethod
    def check_ayushman_bharat(profile: CitizenProfile) -> EligibilityThreeTier:
        """
        Evaluate eligibility for Ayushman Bharat (PM-JAY).
        """
        reasons = []
        status = "possibly_eligible" # Defaulting to possible because it depends on SECC 2011 data
        missing = ["Verification in SECC 2011 database or Ration Card integration"]

        # 1. Category Check
        if profile.category:
            cat = profile.category.upper()
            if cat in ["SC", "ST"]:
                status = "eligible"
                reasons.append(f"SC/ST households are automatically prioritized under PM-JAY rural criteria.")
        
        # 2. Income Check (Proxy for vulnerability)
        if profile.income:
            try:
                # Handle cases where income might be a string range
                if isinstance(profile.income, (int, float)):
                    income = profile.income
                else:
                    # Very simple extraction for ranges like "Below 1 lakh"
                    import re
                    match = re.search(r'(\d+\.?\d*)', str(profile.income))
                    income = float(match.group(1)) if match else 500000 # Assume high if unknown
                
                if income < 100000:
                    status = "eligible"
                    reasons.append("Low income status increases likelihood of being in the SECC 2011 vulnerable list.")
            except:
                pass

        # 3. Special Conditions
        if profile.special_conditions:
            if any("disability" in str(c).lower() for c in profile.special_conditions):
                status = "eligible"
                reasons.append("Households with disabled members and no able-bodied adults are eligible.")

        if status == "eligible":
            headline = "You are eligible for Ayushman Bharat (₹5 Lakh Insurance)"
            explanation = "You meet one or more vulnerability criteria (SC/ST, disability, or low income)."
        else:
            headline = "You may be eligible for Ayushman Bharat"
            explanation = "PM-JAY eligibility is based on SECC 2011 data. You should check your name in the official database or provide your Ration Card."

        return EligibilityThreeTier(
            status=status,
            status_emoji="✅" if status == "eligible" else "⚠️",
            headline=headline,
            explanation=explanation,
            missing_for_eligible=missing,
            confidence=0.8
        )

    @staticmethod
    def check_pm_svanidhi(profile: CitizenProfile) -> EligibilityThreeTier:
        """
        Evaluate eligibility for PM Street Vendor's AtmaNirbhar Nidhi (PM-SVANidhi).
        """
        reasons = []
        status = "possibly_eligible"
        missing = ["Certificate of Vending (CoV) or Letter of Recommendation (LoR)"]

        # 1. Occupation Check
        is_vendor = False
        if profile.employment_status:
            emp = profile.employment_status.lower()
            if any(term in emp for term in ["vendor", "street", "vending", "thela", "rehri"]):
                is_vendor = True
                status = "eligible"
                reasons.append("Citizen identifies as a street vendor.")
        
        # 2. Document/Special Condition Check
        if profile.special_conditions:
            if any(term in str(c).lower() for c in profile.special_conditions for term in ["cov", "lor", "recommendation letter", "vending certificate"]):
                status = "eligible"
                reasons.append("Citizen has mentioned having a Certificate of Vending or Letter of Recommendation.")

        if status == "eligible" or is_vendor:
            headline = "You are eligible for PM-SVANidhi (Working Capital Loan)"
            explanation = "As a street vendor, you can access an initial working capital loan of up to ₹10,000."
        else:
            status = "not_eligible"
            headline = "Not Eligible for PM-SVANidhi"
            explanation = "This scheme is specifically for street vendors vending in urban areas."

        return EligibilityThreeTier(
            status=status,
            status_emoji="✅" if status == "eligible" else "⚠️" if status == "possibly_eligible" else "❌",
            headline=headline,
            explanation=explanation,
            missing_for_eligible=missing,
            confidence=0.85
        )

    @classmethod
    def evaluate_all(cls, profile: CitizenProfile, target_scheme: Optional[str] = None) -> Dict[str, EligibilityThreeTier]:
        """
        Evaluate all or a specific scheme for a profile.
        """
        results = {}
        
        schemes = {
            "pm-kisan": cls.check_pm_kisan,
            "ayushman bharat": cls.check_ayushman_bharat,
            "pm-jay": cls.check_ayushman_bharat,
            "pm-svanidhi": cls.check_pm_svanidhi,
            "street vendor loan": cls.check_pm_svanidhi
        }
        
        if target_scheme:
            target_lower = target_scheme.lower()
            for name, func in schemes.items():
                if name in target_lower:
                    results[name] = func(profile)
                    return results
            # Target specified but not found in engine — return empty for LLM fallback
            return results
        
        # No specific target — evaluate everything (bulk eligibility check)
        for name, func in schemes.items():
            results[name] = func(profile)
            
        return results
