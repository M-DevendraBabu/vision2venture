"""
test_pricing_engine.py
======================
Tests the dynamic offline PricingEngine across:
  1. All 20 specified offline business categories
  2. Unlisted/custom offline business category
  3. All 6 edge cases (missing products, missing costs, zero volume,
     very high opex, negative margin, no competitor pricing)
  4. Mathematical consistency & no double-counting of fixed costs
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.pricing_engine import PricingEngine, calculate_unit_economics

TEST_BUSINESSES = [
    {"title": "Hyderabadi Dum Biryani Point", "industry": "Food & Beverage", "sector": "offline", "description": "Selling chicken dum biryani, mutton biryani, and family packs."},
    {"title": "Sri Lakshmi Tiffin Center", "industry": "Food & Beverage", "sector": "offline", "description": "Morning idli, dosa, vada breakfast and lunch meal thalis."},
    {"title": "Spice Garden Family Restaurant", "industry": "Hospitality", "sector": "offline", "description": "Full-service dine-in restaurant serving North and South Indian dishes."},
    {"title": "Golden Crust Bakery", "industry": "Bakery", "sector": "offline", "description": "Fresh breads, pastries, and custom celebration cakes."},
    {"title": "FreshBasket Kirana & Grocery Store", "industry": "Retail", "sector": "offline", "description": "Daily groceries, rice, cooking oil, pulses, and packaged FMCG."},
    {"title": "Vastra Boutique Clothing Store", "industry": "Apparel", "sector": "offline", "description": "Men's, women's, and festive ethnic clothing."},
    {"title": "StepRight Footwear Shop", "industry": "Retail", "sector": "offline", "description": "Daily sandals, casual sneakers, and formal shoes."},
    {"title": "CityTech Electronics Store", "industry": "Electronics", "sector": "offline", "description": "Smartphones, home appliances, and accessories."},
    {"title": "QuickFix Mobile Repair Shop", "industry": "Electronics Repair", "sector": "offline", "description": "Screen replacement, battery swap, and motherboard repair."},
    {"title": "GlowCraft Beauty Salon", "industry": "Personal Care", "sector": "offline", "description": "Haircuts, hair spa, facials, and bridal grooming packages."},
    {"title": "SparkleWash Laundry Service", "industry": "Home Services", "sector": "offline", "description": "Wash and fold by kg, steam ironing, and dry cleaning."},
    {"title": "PerfectFit Tailoring Shop", "industry": "Apparel Services", "sector": "offline", "description": "Custom garment stitching and same-day alterations."},
    {"title": "LensCraft Photography Studio", "industry": "Media Services", "sector": "offline", "description": "Studio portraits, portfolio shoots, and wedding photography."},
    {"title": "BrightMinds Tuition Center", "industry": "Education", "sector": "offline", "description": "Class 8-12 mathematics, science, and board exam coaching."},
    {"title": "SmileCare Dental Clinic", "industry": "Healthcare", "sector": "offline", "description": "Dental checkups, scaling, fillings, and root canal procedures."},
    {"title": "Metro Diagnostic Center", "industry": "Healthcare", "sector": "offline", "description": "Blood tests, thyroid panels, and preventive full-body checkups."},
    {"title": "AquaShine Car Wash", "industry": "Automotive", "sector": "offline", "description": "Exterior foam wash, interior vacuuming, and ceramic detailing."},
    {"title": "Highway Auto Repair Garage", "industry": "Automotive", "sector": "offline", "description": "Periodic car servicing, brake repair, and engine overhaul."},
    {"title": "TeakWood Furniture Manufacturing", "industry": "Manufacturing", "sector": "offline", "description": "Custom wooden beds, tables, and wholesale dealer batches."},
    {"title": "BuildRight Construction Contractor", "industry": "Construction", "sector": "offline", "description": "Residential civil work, painting, and turnkey interior contracting."},
]


def run_tests():
    print("=" * 78)
    print("1. TESTING ALL 20 OFFLINE BUSINESS CATEGORIES")
    print("=" * 78)
    seen_units = set()
    for i, biz in enumerate(TEST_BUSINESSES, 1):
        plan = PricingEngine.generate_pricing_plan(biz)
        cls = plan["classification"]
        econ = plan["unit_economics"]
        tiers = plan["pricing_tiers"]
        comp = plan["competitor_intelligence"]

        assert cls["is_subscription"] is False, f"{biz['title']} must not force subscriptions"
        assert len(tiers) >= 1, f"{biz['title']} must produce offerings"
        assert comp["status_message"] == "Competitor pricing data unavailable.", "Must not fabricate competitor prices"
        assert plan["is_planning_assumption"] is True, "Missing costs must be flagged as planning assumptions"

        # Math consistency (no double-counting of fixed costs)
        expected_total_unit = round(econ["unit_variable_cost"] + econ["allocated_fixed_cost_per_unit"], 2)
        assert abs(econ["total_unit_cost"] - expected_total_unit) <= 0.02, f"Unit cost mismatch for {biz['title']}"
        expected_op_profit = round(
            econ["monthly_revenue"] - (econ["unit_variable_cost"] * econ["expected_monthly_volume"] + econ["monthly_fixed_costs"]),
            2,
        )
        assert abs(econ["monthly_operating_profit"] - expected_op_profit) <= 1.0, f"Profit mismatch for {biz['title']}"

        seen_units.add(cls["pricing_unit"])
        print(
            f"  {i:2d}. {biz['title']:36s} | Unit: {cls['pricing_unit']:15s} | "
            f"Rec Price: ₹{econ['recommended_selling_price']:8,.2f} | "
            f"Tier1: {tiers[0]['tier']} ({tiers[0]['price_display']} {tiers[0]['pricing_unit']})"
        )

    assert len(seen_units) >= 12, f"Expected diverse pricing units, got {seen_units}"

    print("\n" + "=" * 78)
    print("2. TESTING UNLISTED CUSTOM OFFLINE CATEGORY")
    print("=" * 78)
    custom = PricingEngine.generate_pricing_plan({
        "title": "EcoSolar Rooftop Panel Cleaning",
        "industry": "CleanTech Services",
        "sector": "offline",
        "description": "On-site solar panel washing and inspection per session.",
    })
    assert custom["classification"]["is_listed_category"] is False
    assert custom["classification"]["is_subscription"] is False
    assert custom["classification"]["pricing_unit"] == "per service"
    print("  Unlisted category OK ->", custom["classification"]["subcategory"], "| Unit:", custom["classification"]["pricing_unit"])

    print("\n" + "=" * 78)
    print("3. TESTING EDGE CASES")
    print("=" * 78)

    # Edge 1: No products/services supplied
    e1 = PricingEngine.generate_pricing_plan({"title": "Local Shop", "industry": "", "sector": "offline", "description": ""})
    assert len(e1["pricing_tiers"]) == 3 and e1["is_planning_assumption"] is True
    print("  [PASS] No products/services supplied")

    # Edge 2: Missing cost info
    assert len(e1["missing_inputs_guidance"]) >= 2
    print("  [PASS] Missing cost info flagged:", e1["missing_inputs_guidance"])

    # Edge 3: Zero sales volume
    e3 = calculate_unit_economics(unit_variable_cost=80, monthly_fixed_costs=40000, expected_monthly_volume=0, target_profit_margin=0.30)
    assert e3["allocated_fixed_cost_per_unit"] is None and e3["monthly_revenue"] == 0.0
    assert any("volume is 0" in w.lower() for w in e3["warnings"])
    print("  [PASS] Zero sales volume handled cleanly")

    # Edge 4: Very high operating expenses
    e4 = calculate_unit_economics(unit_variable_cost=100, monthly_fixed_costs=500000, expected_monthly_volume=200, target_profit_margin=0.25, custom_selling_price=200)
    assert e4["monthly_operating_profit"] < 0 and e4["break_even_units"] > 200 * 3
    print("  [PASS] Very high opex flagged -> Monthly profit:", e4["monthly_operating_profit"], "| Break-even:", e4["break_even_units"])

    # Edge 5: Negative profit margin & price below variable cost
    e5 = calculate_unit_economics(unit_variable_cost=150, monthly_fixed_costs=20000, expected_monthly_volume=100, target_profit_margin=-0.20, custom_selling_price=120)
    assert e5["break_even_units"] is None and e5["profit_per_unit"] < 0
    assert any("negative" in w.lower() for w in e5["warnings"])
    print("  [PASS] Negative margin & price < variable cost handled cleanly")

    # Edge 6: No competitor pricing data (only OSM location competitor without prices)
    e6 = PricingEngine.generate_pricing_plan(
        TEST_BUSINESSES[0],
        competitors=[{"name": "Paradise Biryani", "distance_km": 1.2, "data_sources": ["OpenStreetMap"], "pricing_details": None}],
    )
    assert e6["competitor_intelligence"]["status_message"] == "Competitor pricing data unavailable."
    assert e6["competitor_intelligence"]["nearby_competitors_count"] == 1
    assert e6["competitor_intelligence"]["verified_competitor_prices"] == []
    print("  [PASS] No competitor pricing data -> 'Competitor pricing data unavailable.' (1 nearby OSM rival noted)")

    print("\nALL PRICING ENGINE TESTS PASSED SUCCESSFULLY.")


if __name__ == "__main__":
    run_tests()
