"""
reevaluate_admin_pricing.py
===========================
Idempotently migrates `business_models.pricing_data` if needed, finds all
admin account startup ideas, and regenerates + persists their dynamic
business-specific pricing plans using each idea's saved FinancialAnalysis
and Competitor records.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database.connection import SessionLocal
from app.database.migration_helper import ensure_competitor_tables_and_columns
from app.models.user import User
from app.models.startup_idea import StartupIdea
from app.models.analysis import BusinessModel, FinancialAnalysis, Competitor
from app.services.pricing_engine import PricingEngine


def main():
    ensure_competitor_tables_and_columns()
    db = SessionLocal()
    try:
        admins = db.query(User).filter(User.role == "admin").all()
        if not admins:
            print("No users with role='admin' found.")
            return

        admin_ids = [u.id for u in admins]
        print(f"Found {len(admins)} admin user(s): {[u.email for u in admins]}")

        ideas = db.query(StartupIdea).filter(StartupIdea.user_id.in_(admin_ids)).all()
        print(f"Found {len(ideas)} startup idea(s) in admin account(s).")

        updated_count = 0
        for idea in ideas:
            bm = db.query(BusinessModel).filter(BusinessModel.idea_id == idea.id).first()
            if not bm:
                print(f"  [SKIP] '{idea.title}' ({idea.id}) — no BusinessModel row yet.")
                continue

            fin_row = db.query(FinancialAnalysis).filter(FinancialAnalysis.idea_id == idea.id).first()
            fin_dict = {
                "rent_cost": float(fin_row.rent_cost) if fin_row and fin_row.rent_cost is not None else None,
                "staff_cost": float(fin_row.staff_cost) if fin_row and fin_row.staff_cost is not None else None,
                "utility_cost": float(fin_row.utility_cost) if fin_row and fin_row.utility_cost is not None else None,
                "marketing_cost": float(fin_row.marketing_cost) if fin_row and fin_row.marketing_cost is not None else None,
                "raw_material_cost": float(fin_row.raw_material_cost) if fin_row and fin_row.raw_material_cost is not None else None,
                "daily_customers_estimate": int(fin_row.daily_customers_estimate) if fin_row and fin_row.daily_customers_estimate is not None else None,
            } if fin_row else {}

            comp_rows = db.query(Competitor).filter(Competitor.idea_id == idea.id).all()
            comp_list = [
                {
                    "name": c.name,
                    "distance_km": c.distance_km,
                    "location": c.location,
                    "pricing_details": c.pricing_details,
                    "data_sources": c.data_sources,
                    "source_label": c.source_label,
                    "evidence_status": c.evidence_status,
                    "data_freshness": c.data_freshness,
                }
                for c in comp_rows
            ]

            context = {
                "id": idea.id,
                "title": idea.title,
                "description": idea.description,
                "industry": idea.industry,
                "country": idea.country,
                "location": idea.location,
                "sector": idea.sector,
                "business_type": idea.business_type,
                "pricing_model": idea.pricing_model,
                "budget": idea.budget,
                "team_size": idea.team_size,
            }
            plan = PricingEngine.generate_pricing_plan(
                context=context,
                financial_record=fin_dict,
                competitors=comp_list,
            )
            bm.pricing_data = plan
            db.commit()
            updated_count += 1
            cls = plan["classification"]
            econ = plan["unit_economics"]
            print(
                f"  [UPDATED] '{idea.title}' ({idea.sector}/{idea.industry}) -> "
                f"{cls['subcategory']} | Unit: {cls['pricing_unit']} | "
                f"Rec Price: ₹{econ['recommended_selling_price']:,.2f} | "
                f"Comps: {len(comp_list)}"
            )

        print(f"Done. Re-evaluated pricing plans for {updated_count} admin idea(s).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
