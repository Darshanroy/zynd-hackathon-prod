"""Phase 2 Verification: Structured Eligibility Calculator
Tests the EligibilityEngine with various citizen profiles.
"""
import os, sys, io

# Fix Windows console encoding for ₹ and emoji characters
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.eligibility_engine import EligibilityEngine
from src.core.schemas import CitizenProfile

def test_pm_kisan_farmer():
    """Farmer should be eligible for PM-KISAN."""
    profile = CitizenProfile(
        age=45, income=80000, location="Uttar Pradesh",
        employment_status="Farmer", family_size=5
    )
    result = EligibilityEngine.check_pm_kisan(profile)
    assert result.status == "eligible", f"Expected eligible, got {result.status}"
    print(f"[PASS] PM-KISAN Farmer: {result.status} | {result.headline}")

def test_pm_kisan_engineer():
    """Engineer should NOT be eligible for PM-KISAN."""
    profile = CitizenProfile(
        age=30, income=1200000, location="Karnataka",
        employment_status="Software Engineer", family_size=3
    )
    result = EligibilityEngine.check_pm_kisan(profile)
    assert result.status == "not_eligible", f"Expected not_eligible, got {result.status}"
    print(f"[PASS] PM-KISAN Engineer: {result.status} | {result.headline}")

def test_pm_kisan_unknown_occupation():
    """Unknown occupation -> possibly_eligible."""
    profile = CitizenProfile(age=50, income=60000, location="Bihar")
    result = EligibilityEngine.check_pm_kisan(profile)
    assert result.status == "possibly_eligible", f"Expected possibly_eligible, got {result.status}"
    print(f"[PASS] PM-KISAN Unknown: {result.status} | {result.headline}")

def test_ayushman_sc():
    """SC category should be eligible for Ayushman Bharat."""
    profile = CitizenProfile(
        age=35, income=70000, location="Madhya Pradesh",
        category="SC", family_size=4
    )
    result = EligibilityEngine.check_ayushman_bharat(profile)
    assert result.status == "eligible", f"Expected eligible, got {result.status}"
    print(f"[PASS] Ayushman SC: {result.status} | {result.headline}")

def test_ayushman_high_income():
    """High income without special conditions -> possibly_eligible (needs SECC check)."""
    profile = CitizenProfile(
        age=40, income=800000, location="Delhi",
        employment_status="Employed (Full-time)", category="General"
    )
    result = EligibilityEngine.check_ayushman_bharat(profile)
    assert result.status == "possibly_eligible", f"Expected possibly_eligible, got {result.status}"
    print(f"[PASS] Ayushman High Income: {result.status} | {result.headline}")

def test_svanidhi_vendor():
    """Street vendor should be eligible for PM-SVANidhi."""
    profile = CitizenProfile(
        age=28, income=50000, location="Mumbai",
        employment_status="Street Vendor"
    )
    result = EligibilityEngine.check_pm_svanidhi(profile)
    assert result.status == "eligible", f"Expected eligible, got {result.status}"
    print(f"[PASS] SVANidhi Vendor: {result.status} | {result.headline}")

def test_svanidhi_office_worker():
    """Office worker should NOT be eligible for PM-SVANidhi."""
    profile = CitizenProfile(
        age=35, income=400000, location="Pune",
        employment_status="Office Assistant"
    )
    result = EligibilityEngine.check_pm_svanidhi(profile)
    assert result.status == "not_eligible", f"Expected not_eligible, got {result.status}"
    print(f"[PASS] SVANidhi Office: {result.status} | {result.headline}")

def test_evaluate_all_targeted():
    """evaluate_all with a target scheme should only return that scheme."""
    profile = CitizenProfile(age=60, income=50000, employment_status="Farmer", location="Punjab")
    results = EligibilityEngine.evaluate_all(profile, target_scheme="PM-KISAN")
    assert len(results) == 1, f"Expected 1 result, got {len(results)}"
    assert "pm-kisan" in results
    print(f"[PASS] evaluate_all targeted: returned {list(results.keys())}")

def test_evaluate_all_unsupported():
    """Unsupported scheme should return empty dict for LLM fallback."""
    profile = CitizenProfile(age=25, location="Delhi")
    results = EligibilityEngine.evaluate_all(profile, target_scheme="Mudra Loan")
    assert len(results) == 0, f"Expected 0 results for unsupported scheme, got {len(results)}"
    print(f"[PASS] evaluate_all unsupported: returned {len(results)} results (LLM fallback triggers)")

if __name__ == "__main__":
    print("=" * 60)
    print("  Phase 2: Structured Eligibility Engine Tests")
    print("=" * 60)
    
    tests = [
        test_pm_kisan_farmer,
        test_pm_kisan_engineer,
        test_pm_kisan_unknown_occupation,
        test_ayushman_sc,
        test_ayushman_high_income,
        test_svanidhi_vendor,
        test_svanidhi_office_worker,
        test_evaluate_all_targeted,
        test_evaluate_all_unsupported,
    ]
    
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:  # noqa
            print(f"[FAIL] {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"[ERROR] {test.__name__}: {e}")
            failed += 1
    
    print(f"\n{'=' * 60}")
    print(f"  Results: {passed} passed, {failed} failed out of {len(tests)}")
    print(f"{'=' * 60}")
