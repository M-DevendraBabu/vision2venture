"""
pricing_engine.py
=================
Universal, reusable, deterministic-math + hierarchical-classification Pricing
Plan Generation Engine for ALL offline (and hybrid/online) businesses in
Vision2Venture.

Design principles:
1. Hierarchical classification:
   Delivery Mode -> Business Category -> Subcategory -> Products/Services
   -> Revenue Model -> Pricing Unit -> Pricing Offerings (up to 3 tiers).
2. Deterministic financial calculations in Python (never LLM arithmetic):
   - Unit Variable Cost = Total Variable Cost / Expected Units Sold
   - Allocated Fixed Cost / Unit = Monthly Fixed Costs / Expected Monthly Sales Volume
   - Total Unit Cost = Unit Variable Cost + Allocated Fixed Cost / Unit
   - Recommended Selling Price = Total Unit Cost / (1 - Target Profit Margin)
   - Profit / Unit = Selling Price - Total Unit Cost
   - Profit Margin (%) = (Profit / Unit / Selling Price) * 100
   - Monthly Revenue = Selling Price * Expected Monthly Sales Volume
   - Monthly Operating Profit = Monthly Revenue - (Unit Variable Cost * Volume + Monthly Fixed Costs)
     (no double-counting of fixed costs)
   - Break-even Units = Monthly Fixed Costs / (Selling Price - Unit Variable Cost)
3. Epistemic honesty & provenance:
   - Never fabricates competitor prices; displays "Competitor pricing data unavailable."
     when real competitor prices are absent.
   - Separates verified competitor prices, benchmark price ranges, and strategic rationale.
   - Flags unverified cost defaults as planning assumptions with confidence indicators.
"""

from __future__ import annotations

import math
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# 1. HIERARCHICAL OFFLINE BUSINESS TAXONOMY (8 CATEGORIES + GENERAL FALLBACK)
# ---------------------------------------------------------------------------
# Each archetype defines default operational structure, realistic Indian
# unit-economics baselines (used ONLY when user/DB costs are missing, and
# explicitly tagged as Benchmark / Planning Assumption), and up to 3 offerings.
SUBCATEGORY_TAXONOMY: Dict[str, Dict[str, Any]] = {
    # --- A. FOOD & HOSPITALITY ---
    "biryani_point": {
        "category": "Food and Hospitality",
        "subcategory": "Biryani Point / QSR",
        "keywords": ["biryani", "dum biryani", "handi", "pulao", "kebab", "biryani point"],
        "revenue_model": "Per-Plate & Bulk Order Food Sales",
        "pricing_unit": "per plate",
        "is_subscription": False,
        "default_monthly_volume": 1200,
        "default_target_margin": 0.32,
        "default_variable_cost": 92.0,
        "default_fixed_costs": 45000.0,
        "variable_cost_note": "Basmati rice, meat/paneer, spices, cooking fuel, and takeaway packaging",
        "market_range": {"min": 120, "max": 280, "unit": "per plate"},
        "offerings": [
            {
                "name": "Regular Biryani",
                "unit": "per plate",
                "cost_factor": 0.85,
                "margin": 0.30,
                "target_customer": "Daily walk-in students, office commuters, and solo diners",
                "description": "Single-portion signature dum biryani served with raita and salan.",
                "features": ["Standard 450g portion", "Raita & mirchi ka salan", "Hygienic takeaway box"],
                "justification": "High-velocity anchor item priced for daily affordability and repeat footfall."
            },
            {
                "name": "Premium Special Biryani",
                "unit": "per plate",
                "cost_factor": 1.15,
                "margin": 0.36,
                "target_customer": "Quality-focused dine-in customers and weekend foodies",
                "description": "Boneless / double-masala special biryani with boiled egg and starter bite.",
                "features": ["600g generous portion", "Extra protein / boneless cut", "Complimentary beverage or sweet"],
                "justification": "Captures higher margin per plate from customers seeking richer portions."
            },
            {
                "name": "Family Pack / Bulk Catering",
                "unit": "per pack",
                "cost_factor": 2.85,
                "margin": 0.34,
                "target_customer": "Families (4–5 pax), hostels, and local office team lunches",
                "description": "Multi-portion handi pack or per-person bulk catering tray for group orders.",
                "features": ["Serves 4–5 people", "Bulk packaging & serving spoons", "Pre-order priority preparation"],
                "justification": "Raises average ticket size while lowering packaging and kitchen overhead per serving."
            },
        ],
    },
    "tiffin_center": {
        "category": "Food and Hospitality",
        "subcategory": "Tiffin Center / Breakfast & Mess",
        "keywords": ["tiffin", "idli", "dosa", "vada", "paratha", "mess", "thali", "breakfast center", "canteen"],
        "revenue_model": "Per-Meal / Per-Plate Counter Sales (with Optional Meal Pass)",
        "pricing_unit": "per meal",
        "is_subscription": False,
        "default_monthly_volume": 1800,
        "default_target_margin": 0.28,
        "default_variable_cost": 32.0,
        "default_fixed_costs": 28000.0,
        "variable_cost_note": "Batter/grains, vegetables, oil, LPG fuel, and leaf/paper plates",
        "market_range": {"min": 40, "max": 120, "unit": "per meal"},
        "offerings": [
            {
                "name": "Single Tiffin Item",
                "unit": "per plate",
                "cost_factor": 0.72,
                "margin": 0.28,
                "target_customer": "Morning commuters, students, and walk-in neighborhood patrons",
                "description": "Standard breakfast plate (idli, dosa, vada, or poha) with chutney and sambar.",
                "features": ["Freshly steamed/griddled", "Unlimited sambar & chutney", "Quick 3-minute counter service"],
                "justification": "Fast-turnover breakfast staple driving morning cashflow."
            },
            {
                "name": "Full Meal / Combo Thali",
                "unit": "per meal",
                "cost_factor": 1.15,
                "margin": 0.30,
                "target_customer": "Working professionals, bachelors, and local shop staff",
                "description": "Balanced lunch/dinner meal with rice, rotis, dal, sabzi, and curd.",
                "features": ["Home-style daily rotating menu", "Dine-in or packed parcel", "Nutritious portion balance"],
                "justification": "Core lunch/dinner revenue driver with predictable daily ingredient planning."
            },
            {
                "name": "30-Meal Token Pass",
                "unit": "per pack",
                "cost_factor": 24.0,
                "margin": 0.26,
                "target_customer": "Hostel students and regular neighborhood office workers",
                "description": "Pre-paid 30-meal punch card / token bundle for regular daily diners.",
                "features": ["30 redeemable meal tokens", "Flexible skip/carry-forward", "Upfront working-capital lock-in"],
                "justification": "Optional convenience bundle that stabilizes daily kitchen volume without forcing subscriptions."
            },
        ],
    },
    "restaurant": {
        "category": "Food and Hospitality",
        "subcategory": "Full-Service Restaurant / Dining",
        "keywords": ["restaurant", "dining", "bistro", "dhaba", "kitchen", "eatery", "cafe", "tea", "coffee", "juice", "fast food", "food truck", "catering"],
        "revenue_model": "A-La-Carte Dish & Combo Meal Sales",
        "pricing_unit": "per dish",
        "is_subscription": False,
        "default_monthly_volume": 1000,
        "default_target_margin": 0.35,
        "default_variable_cost": 110.0,
        "default_fixed_costs": 65000.0,
        "variable_cost_note": "Fresh ingredients, kitchen consumables, gas/power, and table service/packaging",
        "market_range": {"min": 140, "max": 450, "unit": "per dish"},
        "offerings": [
            {
                "name": "Quick Bite / Value Dish",
                "unit": "per dish",
                "cost_factor": 0.70,
                "margin": 0.32,
                "target_customer": "Solo diners, students, and weekday lunch guests",
                "description": "Entry-level signature dish, beverage, or snack bowl.",
                "features": ["Freshly prepared to order", "Standard portion", "Dine-in or takeaway"],
                "justification": "Lowers trial friction and keeps tables active during off-peak hours."
            },
            {
                "name": "Signature Main Course",
                "unit": "per meal",
                "cost_factor": 1.15,
                "margin": 0.36,
                "target_customer": "Evening diners, couples, and working professionals",
                "description": "Chef-special main course or curated single-person meal platter.",
                "features": ["Full main + accompaniment", "Table service hospitality", "Consistent plating"],
                "justification": "Primary margin contributor balancing food cost and table-turn economics."
            },
            {
                "name": "Group / Catering Platter",
                "unit": "per order",
                "cost_factor": 2.75,
                "margin": 0.35,
                "target_customer": "Families, celebrations, and corporate group bookings",
                "description": "Multi-course sharing platter or small-event catering order.",
                "features": ["Serves 4+ guests", "Assorted starters & mains", "Reserved seating / bulk delivery"],
                "justification": "Maximizes kitchen batch efficiency and per-table revenue."
            },
        ],
    },
    "bakery": {
        "category": "Food and Hospitality",
        "subcategory": "Bakery & Confectionery",
        "keywords": ["bakery", "cake", "pastry", "bread", "sourdough", "patisserie", "sweet shop", "mithai", "confectionery"],
        "revenue_model": "Per-Piece & Custom Weight-Based Sales",
        "pricing_unit": "per piece",
        "is_subscription": False,
        "default_monthly_volume": 1600,
        "default_target_margin": 0.38,
        "default_variable_cost": 42.0,
        "default_fixed_costs": 38000.0,
        "variable_cost_note": "Flour, butter/cream, sugar, chocolate, oven electricity, and cake boxes",
        "market_range": {"min": 45, "max": 950, "unit": "per item / kg"},
        "offerings": [
            {
                "name": "Single Pastry / Loaf",
                "unit": "per piece",
                "cost_factor": 0.75,
                "margin": 0.35,
                "target_customer": "Walk-in snackers and daily bread buyers",
                "description": "Freshly baked daily loaf, bun, puff, or single pastry slice.",
                "features": ["Baked fresh daily", "Food-grade paper wrap", "Zero-preservative batch"],
                "justification": "High-frequency footfall driver that keeps display counters moving."
            },
            {
                "name": "Celebration Cake (0.5–1 kg)",
                "unit": "per kg",
                "cost_factor": 5.20,
                "margin": 0.42,
                "target_customer": "Birthday, anniversary, and family celebration buyers",
                "description": "Standard cream or truffle cake available ready-to-pick or same-day.",
                "features": ["Custom message piping", "Insulated cake box & knife", "Fresh sponge & cream"],
                "justification": "Core profit engine with strong margin per kilogram."
            },
            {
                "name": "Custom Theme / Event Order",
                "unit": "per order",
                "cost_factor": 12.0,
                "margin": 0.45,
                "target_customer": "Weddings, corporate events, and gifting buyers",
                "description": "Multi-tier designer cake or assorted festive gift hamper.",
                "features": ["Bespoke flavor & fondant/design", "Advance booking slot", "Dedicated delivery care"],
                "justification": "High-ticket custom work compensated for specialized pastry chef hours."
            },
        ],
    },

    # --- B. RETAIL ---
    "dairy_farm": {
        "category": "Food & Agriculture / Dairy",
        "subcategory": "Dairy Farm & Milk Supply",
        "keywords": ["dairy", "dairy farm", "dairy form", "milk", "milk parlor", "milk parlour", "a2 milk", "buffalo milk", "cow milk", "paneer", "ghee", "curd", "cattle", "livestock"],
        "revenue_model": "Per-Litre / Per-Kg Fresh & Value-Added Dairy",
        "pricing_unit": "per litre / kg",
        "is_subscription": False,
        "default_monthly_volume": 4500,
        "default_target_margin": 0.32,
        "default_variable_cost": 48.0,
        "default_fixed_costs": 45000.0,
        "variable_cost_note": "Cattle feed & fodder, veterinary care, chilling electricity, milk cans/pouches, and morning route delivery",
        "market_range": {"min": 55, "max": 750, "unit": "per litre / kg"},
        "offerings": [
            {
                "name": "Fresh Farm Milk (Cow / Buffalo)",
                "unit": "per litre",
                "cost_factor": 1.00,
                "margin": 0.26,
                "target_customer": "Daily neighborhood households, tea stalls, and local sweet shops",
                "description": "Chilled, unadulterated morning & evening farm milk tested for fat and SNF.",
                "features": ["4°C bulk milk chilling", "Lactometer & fat-tested", "Tamper-evident glass bottle or pouch"],
                "justification": "High-frequency daily anchor product driving predictable morning cashflow."
            },
            {
                "name": "Value-Added Dairy (Fresh Paneer & Curd)",
                "unit": "per kg",
                "cost_factor": 4.20,
                "margin": 0.38,
                "target_customer": "Health-conscious families, local restaurants, and caterers",
                "description": "Fresh malai paneer, thick farm curd, and probiotic buttermilk made from surplus milk.",
                "features": ["Zero preservatives", "Same-day cold-chain dispatch", "Higher shelf margin than raw milk"],
                "justification": "Converts raw milk volume into 38%+ margin value-added products."
            },
            {
                "name": "Pure Desi Ghee & Bulk B2B Supply",
                "unit": "per kg",
                "cost_factor": 10.50,
                "margin": 0.44,
                "target_customer": "Premium urban households, temples, and regional sweet/bakery buyers",
                "description": "Slow-churned bilona desi ghee and scheduled bulk milk/paneer supply contracts.",
                "features": ["Long shelf life", "Lab-tested purity certificate", "B2B weekly/monthly invoicing"],
                "justification": "Highest per-unit rupee profit and buffers seasonal milk surplus."
            },
        ],
    },
    "grocery_store": {
        "category": "Retail",
        "subcategory": "Grocery / Kirana / Supermarket",
        "keywords": ["grocery", "kirana", "supermarket", "provisions", "vegetables", "fruits", "ration", "organic store"],
        "revenue_model": "Per-Unit & Per-Kg Retail Markup",
        "pricing_unit": "per kg / item",
        "is_subscription": False,
        "default_monthly_volume": 2500,
        "default_target_margin": 0.18,
        "default_variable_cost": 52.0,
        "default_fixed_costs": 36000.0,
        "variable_cost_note": "Wholesale procurement, freight, cold-storage spoilage/shrinkage, and carry bags",
        "market_range": {"min": 40, "max": 220, "unit": "per kg / litre"},
        "offerings": [
            {
                "name": "Economy Staples Basket",
                "unit": "per kg",
                "cost_factor": 0.85,
                "margin": 0.14,
                "target_customer": "Price-sensitive neighborhood households buying daily essentials",
                "description": "Loose grains, pulses, flour, sugar, and cooking essentials.",
                "features": ["Accurate digital weighing", "Daily wholesale replenishment", "Zero-middleman bulk sourcing"],
                "justification": "Thin-margin traffic builder essential for daily household retention."
            },
            {
                "name": "Standard Branded FMCG",
                "unit": "per item",
                "cost_factor": 1.25,
                "margin": 0.18,
                "target_customer": "Middle-income families doing weekly pantry restocks",
                "description": "Packaged cooking oils, dairy, snacks, beverages, and home-care SKUs.",
                "features": ["MRP-competitive shelf pricing", "UPI / card checkout", "Same-day local delivery option"],
                "justification": "Steady volume turnover balancing wholesale distributor margins."
            },
            {
                "name": "Premium / Organic & Specialty",
                "unit": "per pack",
                "cost_factor": 2.10,
                "margin": 0.26,
                "target_customer": "Health-conscious buyers seeking cold-pressed oils, millets, or imported items",
                "description": "Curated organic staples, dry fruits, and specialty pantry goods.",
                "features": ["Traceable farm/brand sourcing", "Higher per-unit rupee margin", "Curated shelf placement"],
                "justification": "Lifts blended store gross margin above pure commodity staples."
            },
        ],
    },
    "clothing_store": {
        "category": "Retail",
        "subcategory": "Clothing & Apparel Store",
        "keywords": ["clothing", "apparel", "garment", "fashion", "boutique", "saree", "menswear", "womenswear", "kids wear", "textile"],
        "revenue_model": "Per-Item & Set Apparel Retail Margin",
        "pricing_unit": "per item",
        "is_subscription": False,
        "default_monthly_volume": 420,
        "default_target_margin": 0.42,
        "default_variable_cost": 420.0,
        "default_fixed_costs": 52000.0,
        "variable_cost_note": "Wholesale garment purchase, tagging/steaming, packaging bags, and alteration allowance",
        "market_range": {"min": 499, "max": 3500, "unit": "per item"},
        "offerings": [
            {
                "name": "Budget Everyday Collection",
                "unit": "per item",
                "cost_factor": 0.70,
                "margin": 0.36,
                "target_customer": "Students, college youth, and value-focused daily wear shoppers",
                "description": "Casual tees, kurtis, and daily essentials with fast size rotation.",
                "features": ["Breathable cotton blends", "Exchange within 7 days", "Fast-moving seasonal colors"],
                "justification": "Drives walk-in conversion and clears inventory quickly."
            },
            {
                "name": "Standard Office & Casual Wear",
                "unit": "per item",
                "cost_factor": 1.15,
                "margin": 0.43,
                "target_customer": "Working professionals and family shoppers",
                "description": "Branded/private-label shirts, trousers, denim, and ethnic sets.",
                "features": ["Tailored fit range", "Free minor length alteration", "Loyalty point eligibility"],
                "justification": "Core profit pillar with balanced volume and retail markup."
            },
            {
                "name": "Premium / Festive Collection",
                "unit": "per set",
                "cost_factor": 2.30,
                "margin": 0.48,
                "target_customer": "Wedding, festival, and occasion shoppers",
                "description": "Designer ethnic sets, occasionwear, and curated gift ensembles.",
                "features": ["Premium fabric & finish", "Garment cover & styling help", "Custom fitting included"],
                "justification": "Highest rupee profit per sale, offsetting slow-season showroom rent."
            },
        ],
    },
    "footwear_shop": {
        "category": "Retail",
        "subcategory": "Footwear Shop",
        "keywords": ["footwear", "shoe", "shoes", "sandal", "sneaker", "chappal", "slipper", "boot"],
        "revenue_model": "Per-Pair Retail Sales",
        "pricing_unit": "per pair",
        "is_subscription": False,
        "default_monthly_volume": 380,
        "default_target_margin": 0.40,
        "default_variable_cost": 380.0,
        "default_fixed_costs": 42000.0,
        "variable_cost_note": "Wholesale footwear cost, shoe boxes/bags, and defective-size clearance reserve",
        "market_range": {"min": 399, "max": 2800, "unit": "per pair"},
        "offerings": [
            {
                "name": "Daily Comfort Footwear",
                "unit": "per pair",
                "cost_factor": 0.65,
                "margin": 0.35,
                "target_customer": "Daily commuters, students, and household shoppers",
                "description": "Durable sandals, flip-flops, and everyday walking slip-ons.",
                "features": ["All-weather sole", "Full UK/India size availability", "30-day sole defect exchange"],
                "justification": "High-turn essential SKU maintaining steady daily register cashflow."
            },
            {
                "name": "Casual Sneakers & Formals",
                "unit": "per pair",
                "cost_factor": 1.20,
                "margin": 0.42,
                "target_customer": "Young adults and office professionals",
                "description": "Cushioned sneakers, formal leather/synthetic shoes, and school/sports pairs.",
                "features": ["Arch-support insole", "In-store fit trial", "Boxed packaging"],
                "justification": "Primary revenue contributor with healthy retail markup."
            },
            {
                "name": "Premium / Performance & Occasion",
                "unit": "per pair",
                "cost_factor": 2.20,
                "margin": 0.45,
                "target_customer": "Running enthusiasts, wedding shoppers, and brand-conscious buyers",
                "description": "Top-tier athletic runners or handcrafted occasion footwear.",
                "features": ["Warranty-backed construction", "Complimentary care kit", "Priority size ordering"],
                "justification": "Elevates average order value and captures premium local demand."
            },
        ],
    },
    "electronics_store": {
        "category": "Retail",
        "subcategory": "Electronics / Mobile / Appliance Store",
        "keywords": ["electronics", "mobile shop", "smartphone", "appliance", "laptop", "computer shop", "gadget", "medical store", "pharmacy", "stationery", "cosmetics", "gift shop", "hardware", "furniture store"],
        "revenue_model": "Per-Product / Per-Device Retail & Accessory Margin",
        "pricing_unit": "per product",
        "is_subscription": False,
        "default_monthly_volume": 220,
        "default_target_margin": 0.22,
        "default_variable_cost": 1650.0,
        "default_fixed_costs": 55000.0,
        "variable_cost_note": "Distributor unit cost, transit insurance, demo/display shrinkage, and packaging",
        "market_range": {"min": 499, "max": 25000, "unit": "per product"},
        "offerings": [
            {
                "name": "High-Margin Accessories & Essentials",
                "unit": "per item",
                "cost_factor": 0.25,
                "margin": 0.38,
                "target_customer": "Walk-in buyers needing cables, cases, consumables, or add-ons",
                "description": "Fast-moving accessories, peripherals, or everyday companion products.",
                "features": ["Instant counter pickup", "7-day replacement guarantee", "Bundle discount eligible"],
                "justification": "Accessories deliver higher percentage margins than flagship hardware."
            },
            {
                "name": "Core Mid-Range Products",
                "unit": "per product",
                "cost_factor": 1.00,
                "margin": 0.20,
                "target_customer": "Mainstream local households and students",
                "description": "Core devices, appliances, or primary store merchandise with manufacturer warranty.",
                "features": ["Official GST invoice", "Manufacturer warranty", "EMI / UPI payment support"],
                "justification": "Drives major top-line volume while remaining competitive against e-commerce."
            },
            {
                "name": "Flagship / Bundled Installation Pack",
                "unit": "per set",
                "cost_factor": 2.40,
                "margin": 0.24,
                "target_customer": "Families and SMEs buying complete setups or premium models",
                "description": "Primary product bundled with extended care, accessories, and setup.",
                "features": ["Extended protection plan", "Free local delivery & setup", "Priority service desk"],
                "justification": "Protects blended margin on high-ticket items via value-added bundling."
            },
        ],
    },

    # --- C. PERSONAL & PROFESSIONAL SERVICES ---
    "pet_care": {
        "category": "Personal and Professional Services",
        "subcategory": "Pet Care, Grooming & Veterinary",
        "keywords": ["pet", "pet grooming", "pet spa", "dog", "cat", "veterinary", "vet", "pet care"],
        "revenue_model": "Per-Session Pet Grooming & Care Package",
        "pricing_unit": "per session",
        "is_subscription": False,
        "default_monthly_volume": 240,
        "default_target_margin": 0.48,
        "default_variable_cost": 320.0,
        "default_fixed_costs": 42000.0,
        "variable_cost_note": "Pet-safe shampoos, grooming consumables, groomer labor, and sanitization",
        "market_range": {"min": 450, "max": 2800, "unit": "per session"},
        "offerings": [
            {
                "name": "Basic Bath & Hygiene Trim",
                "unit": "per session",
                "cost_factor": 0.80,
                "margin": 0.45,
                "target_customer": "Local pet parents scheduling routine monthly hygiene baths",
                "description": "Medicated/gentle bath, blow-dry, ear cleaning, and nail trim.",
                "features": ["Pet-safe herbal shampoo", "Nail & ear hygiene", "Stress-free handling"],
                "justification": "High-repeat baseline service driving monthly visits."
            },
            {
                "name": "Full Breed Grooming & Styling",
                "unit": "per session",
                "cost_factor": 1.40,
                "margin": 0.50,
                "target_customer": "Dog and cat owners seeking breed-specific coat styling",
                "description": "Full haircut, de-shedding, sanitary trim, and paw balm.",
                "features": ["Breed-standard styling", "De-matting treatment", "Aromatherapy coat finish"],
                "justification": "Core margin driver reflecting skilled groomer hours."
            },
            {
                "name": "Spa & Tick-Control Care Package",
                "unit": "per package",
                "cost_factor": 2.10,
                "margin": 0.52,
                "target_customer": "Premium pet owners bundling spa care and wellness checks",
                "description": "Deep coat conditioning, anti-tick spa, teeth brushing, and blueberry facial.",
                "features": ["Anti-tick/flea treatment", "Conditioning spa mask", "Priority weekend slot"],
                "justification": "Maximizes per-visit ticket size and customer retention."
            },
        ],
    },
    "beauty_salon": {
        "category": "Personal and Professional Services",
        "subcategory": "Beauty Salon / Hair & Spa",
        "keywords": ["salon", "hair", "beauty", "parlour", "parlor", "spa", "barber", "grooming", "makeup", "skin"],
        "revenue_model": "Per-Service Session & Grooming Package",
        "pricing_unit": "per service",
        "is_subscription": False,
        "default_monthly_volume": 480,
        "default_target_margin": 0.48,
        "default_variable_cost": 115.0,
        "default_fixed_costs": 48000.0,
        "variable_cost_note": "Shampoo/serums/consumables, disposable towels, stylist commission, and water/AC",
        "market_range": {"min": 150, "max": 2500, "unit": "per service"},
        "offerings": [
            {
                "name": "Basic Express Service",
                "unit": "per service",
                "cost_factor": 0.65,
                "margin": 0.44,
                "target_customer": "Regular walk-in clients for quick grooming upkeep",
                "description": "Standard haircut, beard trim, threading, or express blow-dry.",
                "features": ["20–30 min chair time", "Sanitized tools", "Style consultation"],
                "justification": "Keeps stylist chairs utilized and builds neighborhood repeat trust."
            },
            {
                "name": "Premium Treatment Session",
                "unit": "per session",
                "cost_factor": 1.65,
                "margin": 0.50,
                "target_customer": "Clients seeking hair spa, facial, coloring, or keratin care",
                "description": "45–75 min targeted hair or skin therapy using branded salon products.",
                "features": ["Branded professional serums", "Head/shoulder relaxation", "Post-care guidance"],
                "justification": "High margin per chair-hour compared to basic haircuts."
            },
            {
                "name": "Complete Grooming / Bridal Package",
                "unit": "per package",
                "cost_factor": 4.20,
                "margin": 0.52,
                "target_customer": "Brides, grooms, and festive/event clients",
                "description": "Bundled multi-service makeover covering hair, skin, and styling.",
                "features": ["End-to-end 3+ service bundle", "Dedicated senior stylist", "Pre-booked private slot"],
                "justification": "Locks in high-value appointments with strong gross profit."
            },
        ],
    },
    "laundry_service": {
        "category": "Personal and Professional Services",
        "subcategory": "Laundry & Dry Cleaning",
        "keywords": ["laundry", "dry clean", "dry cleaning", "ironing", "wash and fold", "dhobi"],
        "revenue_model": "Per-Kg Wash & Per-Garment Specialty Care",
        "pricing_unit": "per kg",
        "is_subscription": False,
        "default_monthly_volume": 1400,
        "default_target_margin": 0.42,
        "default_variable_cost": 34.0,
        "default_fixed_costs": 35000.0,
        "variable_cost_note": "Detergents, stain removers, electricity/water per cycle, and garment bags",
        "market_range": {"min": 60, "max": 350, "unit": "per kg / garment"},
        "offerings": [
            {
                "name": "Wash & Fold (Everyday)",
                "unit": "per kg",
                "cost_factor": 0.85,
                "margin": 0.40,
                "target_customer": "Hostel students, bachelors, and busy working households",
                "description": "Machine wash, tumble dry, and neat fold billed strictly by weight.",
                "features": ["48-hour turnaround", "Hygienic separate batching", "Softener included"],
                "justification": "Predictable machine-load economics with low labor per kg."
            },
            {
                "name": "Wash & Steam Iron",
                "unit": "per kg",
                "cost_factor": 1.15,
                "margin": 0.43,
                "target_customer": "Office-goers needing crisp daily workwear",
                "description": "Weight-based wash finished with commercial steam pressing.",
                "features": ["Crease-free hanger/fold", "24–36 hour delivery", "Collar pre-treatment"],
                "justification": "Captures higher per-kg value for minimal extra steam-press time."
            },
            {
                "name": "Specialty Dry Cleaning",
                "unit": "per garment",
                "cost_factor": 2.30,
                "margin": 0.48,
                "target_customer": "Families cleaning suits, silk sarees, blankets, and winterwear",
                "description": "Solvent/delicate per-garment care with stain spotting and protective cover.",
                "features": ["Fabric-safe solvent care", "Individual inspection", "Dust-proof garment bag"],
                "justification": "High-margin specialty tier for delicate garments."
            },
        ],
    },
    "tailoring_shop": {
        "category": "Personal and Professional Services",
        "subcategory": "Tailoring & Custom Stitching",
        "keywords": ["tailoring", "tailor shop", "stitching", "alteration", "boutique stitching", "blouse"],
        "revenue_model": "Per-Garment Stitching & Alteration Fee",
        "pricing_unit": "per garment",
        "is_subscription": False,
        "default_monthly_volume": 190,
        "default_target_margin": 0.45,
        "default_variable_cost": 180.0,
        "default_fixed_costs": 26000.0,
        "variable_cost_note": "Master/tailor piece-rate labor, thread, lining, buttons, and machine power",
        "market_range": {"min": 150, "max": 2200, "unit": "per garment"},
        "offerings": [
            {
                "name": "Quick Alteration & Fitting",
                "unit": "per alteration",
                "cost_factor": 0.45,
                "margin": 0.45,
                "target_customer": "Local shoppers needing same-day hemming or waist fitting",
                "description": "Precision length, sleeve, or fit adjustment for ready-made garments.",
                "features": ["Same-day / 24h pickup", "Exact measurement match", "Reinforced stitching"],
                "justification": "Fast cashflow filler between larger custom tailoring orders."
            },
            {
                "name": "Standard Custom Garment",
                "unit": "per garment",
                "cost_factor": 1.00,
                "margin": 0.45,
                "target_customer": "Professionals and regular clients bringing custom fabric",
                "description": "Custom-measured shirt, trouser, salwar suit, or lined blouse.",
                "features": ["Personal measurement profile", "1 free post-trial fit tweak", "5-day delivery"],
                "justification": "Core workshop revenue covering master-cutter and tailor hours."
            },
            {
                "name": "Designer / Bridal Bespoke",
                "unit": "per garment",
                "cost_factor": 2.50,
                "margin": 0.50,
                "target_customer": "Wedding, festive, and bespoke suiting clients",
                "description": "Intricate pattern work, padded/embroidered finishing, or 3-piece suit.",
                "features": ["Two trial fittings", "Premium canvas & lining", "Priority master craftsman"],
                "justification": "Rewards high skilled-hour investment with strong per-order profit."
            },
        ],
    },
    "photography_studio": {
        "category": "Personal and Professional Services",
        "subcategory": "Photography & Print Studio",
        "keywords": ["photography", "photo studio", "wedding shoot", "videography", "portrait", "printing shop"],
        "revenue_model": "Per-Session & Per-Event Coverage",
        "pricing_unit": "per session",
        "is_subscription": False,
        "default_monthly_volume": 65,
        "default_target_margin": 0.50,
        "default_variable_cost": 650.0,
        "default_fixed_costs": 38000.0,
        "variable_cost_note": "Assistant/editor hours, print paper/albums, lighting power, and gear depreciation",
        "market_range": {"min": 300, "max": 25000, "unit": "per session / event"},
        "offerings": [
            {
                "name": "Studio Portrait / ID Session",
                "unit": "per session",
                "cost_factor": 0.35,
                "margin": 0.52,
                "target_customer": "Passport/visa applicants, LinkedIn professionals, and families",
                "description": "In-studio lighting session with instant retouched prints and soft copies.",
                "features": ["15-minute studio shoot", "Color-corrected digital file", "Instant physical prints"],
                "justification": "Steady daily walk-in revenue with minimal marginal cost."
            },
            {
                "name": "Half-Day Portfolio / Small Event",
                "unit": "per session",
                "cost_factor": 2.20,
                "margin": 0.48,
                "target_customer": "Maternity, birthday, product catalog, and portfolio clients",
                "description": "2–4 hour indoor/outdoor shoot with curated edited gallery.",
                "features": ["40+ color-graded photos", "3 outfit/backdrop changes", "Cloud gallery delivery"],
                "justification": "Balanced mid-tier booking filling weekday and weekend calendar slots."
            },
            {
                "name": "Full Event / Wedding Coverage",
                "unit": "per event",
                "cost_factor": 8.50,
                "margin": 0.50,
                "target_customer": "Weddings, corporate conferences, and milestone celebrations",
                "description": "Full-day multi-camera photo/video team with printed photobook album.",
                "features": ["Lead + candid photographer", "Highlight reel & raw backup", "Hardbound designer album"],
                "justification": "High-ticket anchor bookings driving seasonal studio profitability."
            },
        ],
    },
    "mobile_repair": {
        "category": "Personal and Professional Services",
        "subcategory": "Mobile & Electronics Repair Center",
        "keywords": ["mobile repair", "phone repair", "repair center", "computer service", "laptop repair", "screen replacement"],
        "revenue_model": "Per-Repair Labor & Replacement Part Fee",
        "pricing_unit": "per repair",
        "is_subscription": False,
        "default_monthly_volume": 240,
        "default_target_margin": 0.44,
        "default_variable_cost": 480.0,
        "default_fixed_costs": 30000.0,
        "variable_cost_note": "Spare parts/displays/batteries, solder/adhesives, and technician bench time",
        "market_range": {"min": 250, "max": 4500, "unit": "per repair"},
        "offerings": [
            {
                "name": "Diagnostics & Software Fix",
                "unit": "per repair",
                "cost_factor": 0.35,
                "margin": 0.55,
                "target_customer": "Users facing OS crashes, charging port cleaning, or software locks",
                "description": "Bench inspection, port cleaning, OS flash, or virus/backup recovery.",
                "features": ["30-minute express check", "Data-safe diagnostics", "Fee waived on hardware repair"],
                "justification": "High-margin technician skill fee with near-zero parts cost."
            },
            {
                "name": "Standard Part Replacement",
                "unit": "per repair",
                "cost_factor": 1.10,
                "margin": 0.42,
                "target_customer": "Walk-in customers needing battery, charging flex, or speaker swap",
                "description": "OEM-grade component replacement with 90-day service warranty.",
                "features": ["Tested replacement part", "60-minute turnaround", "90-day warranty slip"],
                "justification": "Bread-and-butter repair volume with transparent part + labor pricing."
            },
            {
                "name": "Display / Motherboard Micro-Soldering",
                "unit": "per repair",
                "cost_factor": 2.40,
                "margin": 0.44,
                "target_customer": "Customers with cracked OLED/LCD screens or liquid-damaged boards",
                "description": "Precision screen assembly or chip-level motherboard restoration.",
                "features": ["Genuine/OEM display module", "Water-seal re-application", "Post-repair QA checklist"],
                "justification": "Specialized micro-soldering commands strong skill premium."
            },
        ],
    },

    # --- D. HEALTHCARE ---
    "dental_clinic": {
        "category": "Healthcare",
        "subcategory": "Dental Clinic / Consultation",
        "keywords": ["dental", "dentist", "tooth", "orthodontic", "root canal", "clinic", "physiotherapy", "veterinary", "healthcare consultation"],
        "revenue_model": "Per-Consultation & Per-Procedure Clinical Fee",
        "pricing_unit": "per procedure",
        "is_subscription": False,
        "default_monthly_volume": 210,
        "default_target_margin": 0.48,
        "default_variable_cost": 420.0,
        "default_fixed_costs": 62000.0,
        "variable_cost_note": "Sterile disposables, dental composites/anesthesia, lab crown fees, and chair consumables",
        "market_range": {"min": 300, "max": 8500, "unit": "per procedure"},
        "offerings": [
            {
                "name": "OPD Consultation & Checkup",
                "unit": "per consultation",
                "cost_factor": 0.35,
                "margin": 0.50,
                "target_customer": "Walk-in patients seeking oral checkup, X-ray, or pain triage",
                "description": "Clinical examination, digital RVG X-ray assessment, and treatment plan.",
                "features": ["15–20 min dentist consult", "Written treatment estimate", "Hygiene & sterilization protocol"],
                "justification": "Accessible entry point converting consultations into clinical procedures."
            },
            {
                "name": "Preventive Scaling / Filling",
                "unit": "per procedure",
                "cost_factor": 1.00,
                "margin": 0.48,
                "target_customer": "Families and working adults for routine dental maintenance",
                "description": "Ultrasonic scaling & polishing or tooth-colored composite restoration.",
                "features": ["Single-sitting care", "Aesthetic composite material", "6-month recall reminder"],
                "justification": "Consistent clinical throughput covering chair-time and nurse overhead."
            },
            {
                "name": "Root Canal / Crown Restoration",
                "unit": "per procedure",
                "cost_factor": 3.40,
                "margin": 0.48,
                "target_customer": "Patients requiring endodontic therapy, crowns, or aligner care",
                "description": "Endodontic root canal treatment paired with zirconia/PFM crown.",
                "features": ["Rotary endodontics", "Custom lab-fabricated crown", "Follow-up bite check"],
                "justification": "High-value clinical procedure driving clinic equipment ROI."
            },
        ],
    },
    "diagnostic_center": {
        "category": "Healthcare",
        "subcategory": "Diagnostic Lab & Pathology Center",
        "keywords": ["diagnostic", "pathology", "blood test", "lab", "radiology", "scan center", "ultrasound", "ecg"],
        "revenue_model": "Per-Test & Preventive Panel Fee",
        "pricing_unit": "per test",
        "is_subscription": False,
        "default_monthly_volume": 650,
        "default_target_margin": 0.45,
        "default_variable_cost": 180.0,
        "default_fixed_costs": 75000.0,
        "variable_cost_note": "Reagents, vacutainers/needles, analyzer calibration, and home-phlebotomy travel",
        "market_range": {"min": 250, "max": 3500, "unit": "per test / panel"},
        "offerings": [
            {
                "name": "Single Routine Test (CBC / Sugar)",
                "unit": "per test",
                "cost_factor": 0.55,
                "margin": 0.42,
                "target_customer": "Doctor-referred OPD patients needing single-parameter monitoring",
                "description": "Individual blood, urine, or ECG screening with same-day digital report.",
                "features": ["WhatsApp/PDF same-day report", "Barcoded sample tracking", "Walk-in collection"],
                "justification": "High daily sample volume spreading fixed analyzer lease costs."
            },
            {
                "name": "Organ / Disease Panel (Thyroid / Lipid)",
                "unit": "per panel",
                "cost_factor": 1.35,
                "margin": 0.46,
                "target_customer": "Chronic-care patients (diabetes, thyroid, cardiac) and families",
                "description": "Multi-biomarker panel covering 6–12 related pathology parameters.",
                "features": ["Free morning home collection", "Pathologist-signed report", "Trend comparison"],
                "justification": "Bundles multiple reagents per phlebotomy visit for better margin."
            },
            {
                "name": "Full-Body Preventive Package",
                "unit": "per package",
                "cost_factor": 3.20,
                "margin": 0.50,
                "target_customer": "Adults 30+, senior citizens, and corporate health checkups",
                "description": "Comprehensive 60+ parameter preventive profile with liver, kidney, and vitamin markers.",
                "features": ["60+ lab parameters", "Priority 12-hour reporting", "Doctor summary call"],
                "justification": "Strongest rupee contribution per patient sample."
            },
        ],
    },

    # --- E. EDUCATION & FITNESS ---
    "fitness_gym": {
        "category": "Personal and Professional Services",
        "subcategory": "Fitness Center / Gym & Wellness Studio",
        "keywords": ["gym", "crossfit", "fitness", "workout", "yoga", "pilates", "strength training", "calisthenics"],
        "revenue_model": "Per-Session, Class Pack & Facility Access Fee",
        "pricing_unit": "per session / pack",
        "is_subscription": False,
        "default_monthly_volume": 420,
        "default_target_margin": 0.45,
        "default_variable_cost": 140.0,
        "default_fixed_costs": 65000.0,
        "variable_cost_note": "Trainer session incentives, shower/towel consumables, and equipment wear",
        "market_range": {"min": 250, "max": 3500, "unit": "per session / pack"},
        "offerings": [
            {
                "name": "Drop-In Day Pass",
                "unit": "per session",
                "cost_factor": 0.70,
                "margin": 0.48,
                "target_customer": "Visitors, travelers, and trial fitness enthusiasts",
                "description": "Single-day full gym floor and group class access.",
                "features": ["Full strength & cardio floor", "Locker & shower access", "No long-term lock-in"],
                "justification": "Monetizes drop-in trials and converts walk-ins into regular packs."
            },
            {
                "name": "12-Session Group Training Pack",
                "unit": "per pack",
                "cost_factor": 6.50,
                "margin": 0.45,
                "target_customer": "Regular local members attending 3x/week",
                "description": "12 coach-led CrossFit, HIIT, or strength conditioning sessions.",
                "features": ["Coach-supervised form checks", "Body-composition check", "Flexible slot booking"],
                "justification": "Core studio revenue balancing trainer-to-member ratios."
            },
            {
                "name": "1-on-1 Personal Training Bundle",
                "unit": "per pack",
                "cost_factor": 16.0,
                "margin": 0.48,
                "target_customer": "Clients seeking dedicated transformation & nutrition coaching",
                "description": "12 private 1-on-1 trainer sessions with custom workout and diet plan.",
                "features": ["Dedicated certified coach", "Custom nutrition macros", "Weekly progress tracking"],
                "justification": "Highest margin per trainer-hour on the gym floor."
            },
        ],
    },
    "tuition_center": {
        "category": "Education",
        "subcategory": "Tuition & Coaching Institute",
        "keywords": ["tuition", "coaching", "training center", "computer institute", "music academy", "dance academy", "classes", "academy"],
        "revenue_model": "Per-Course / Per-Batch Instructional Fee",
        "pricing_unit": "per course",
        "is_subscription": False,
        "default_monthly_volume": 140,
        "default_target_margin": 0.46,
        "default_variable_cost": 480.0,
        "default_fixed_costs": 42000.0,
        "variable_cost_note": "Faculty hourly honorarium, printed workbooks, test sheets, and classroom utilities",
        "market_range": {"min": 800, "max": 6000, "unit": "per subject / course"},
        "offerings": [
            {
                "name": "Individual Subject Batch",
                "unit": "per subject",
                "cost_factor": 0.70,
                "margin": 0.44,
                "target_customer": "School/college students needing targeted help in one subject or skill",
                "description": "Focused classroom batch (e.g., Mathematics, Science, Tally, or Guitar).",
                "features": ["Small 15–20 student batch", "Weekly concept tests", "Printed practice sheets"],
                "justification": "Low-commitment entry enrollment that fills classroom seats."
            },
            {
                "name": "Combined Core Course Package",
                "unit": "per course",
                "cost_factor": 1.35,
                "margin": 0.47,
                "target_customer": "Board-exam or skill-certification learners enrolling for a full term",
                "description": "Multi-subject or full-syllabus term course with mock assessments.",
                "features": ["All core subjects covered", "Parent/progress reviews", "Doubt-clearing clinics"],
                "justification": "Maximizes classroom seat utilization and reduces per-student admin overhead."
            },
            {
                "name": "Intensive Exam / 1-on-1 Mentorship",
                "unit": "per program",
                "cost_factor": 2.40,
                "margin": 0.50,
                "target_customer": "Competitive exam aspirants or accelerated skill-track learners",
                "description": "High-touch rankers batch with full-length test series and personal mentoring.",
                "features": ["Personalized study plan", "1-on-1 faculty doubt sessions", "Full mock test analytics"],
                "justification": "Premium instructional tier reflecting senior faculty time."
            },
        ],
    },

    # --- F. MANUFACTURING & PRODUCTION ---
    "manufacturing": {
        "category": "Manufacturing and Production",
        "subcategory": "Small-Scale Manufacturing & Custom Production",
        "keywords": ["manufacturing", "factory", "production", "furniture manufacturing", "garment manufacturing", "food processing", "workshop", "fabrication"],
        "revenue_model": "Per-Unit / Per-Batch B2B & Custom Order Pricing",
        "pricing_unit": "per unit",
        "is_subscription": False,
        "default_monthly_volume": 350,
        "default_target_margin": 0.30,
        "default_variable_cost": 650.0,
        "default_fixed_costs": 85000.0,
        "variable_cost_note": "Raw materials, direct factory labor, machine power, scrap allowance, and crating",
        "market_range": {"min": 800, "max": 12000, "unit": "per unit / batch"},
        "offerings": [
            {
                "name": "Standard Catalogue Unit",
                "unit": "per unit",
                "cost_factor": 0.90,
                "margin": 0.28,
                "target_customer": "Local dealers and retail buyers ordering standard specifications",
                "description": "Repeatable standard-spec manufactured item produced in efficient runs.",
                "features": ["Standardized bill of materials", "QC inspection stamp", "Factory-gate pickup or dispatch"],
                "justification": "Maintains steady machine utilization with minimal setup changeover."
            },
            {
                "name": "Wholesale / Batch Order",
                "unit": "per batch",
                "cost_factor": 4.20,
                "margin": 0.26,
                "target_customer": "Distributors, retail chains, and institutional buyers",
                "description": "Minimum-order-quantity (MOQ) production batch with volume efficiency.",
                "features": ["Bulk raw-material discount", "Palletized packaging", "Scheduled dispatch SLA"],
                "justification": "Lower margin percentage offset by guaranteed batch volume and faster cash conversion."
            },
            {
                "name": "Custom-Spec / OEM Production",
                "unit": "per order",
                "cost_factor": 2.40,
                "margin": 0.36,
                "target_customer": "Architects, interior firms, or private-label B2B clients",
                "description": "Made-to-order dimensions, finishes, or custom-branded batch.",
                "features": ["CAD / sample approval", "Custom finish & branding", "50% advance milestone"],
                "justification": "Higher margin compensates for tooling setup and custom engineering."
            },
        ],
    },

    # --- G. AUTOMOTIVE ---
    "car_wash": {
        "category": "Automotive",
        "subcategory": "Car Wash & Detailing",
        "keywords": ["car wash", "bike wash", "detailing", "foam wash", "ceramic coating", "auto spa"],
        "revenue_model": "Per-Vehicle Wash & Detailing Service",
        "pricing_unit": "per vehicle",
        "is_subscription": False,
        "default_monthly_volume": 360,
        "default_target_margin": 0.50,
        "default_variable_cost": 140.0,
        "default_fixed_costs": 36000.0,
        "variable_cost_note": "Snow-foam shampoo, microfiber cloths, wax/polish, water/compressor power, and bay labor",
        "market_range": {"min": 250, "max": 4500, "unit": "per vehicle"},
        "offerings": [
            {
                "name": "Express Exterior Foam Wash",
                "unit": "per vehicle",
                "cost_factor": 0.65,
                "margin": 0.48,
                "target_customer": "Daily commuters and two-wheeler/hatchback owners",
                "description": "High-pressure rinse, pH-neutral snow foam, and microfiber dry.",
                "features": ["20-minute bay turnaround", "Tyre dressing", "Underbody rinse"],
                "justification": "High-throughput bay filler with low chemical cost per vehicle."
            },
            {
                "name": "Full Interior + Exterior Clean",
                "unit": "per vehicle",
                "cost_factor": 1.15,
                "margin": 0.50,
                "target_customer": "Family car owners (sedans & SUVs) for weekend upkeep",
                "description": "Complete foam wash plus deep vacuuming, dashboard polish, and mat sanitize.",
                "features": ["Deep cabin vacuum", "Glass & dashboard UV care", "45-minute service"],
                "justification": "Core revenue driver balancing bay occupancy and average ticket."
            },
            {
                "name": "Paint Polish / Ceramic Detailing",
                "unit": "per service",
                "cost_factor": 5.50,
                "margin": 0.54,
                "target_customer": "Enthusiasts and new-car owners seeking paint protection",
                "description": "Multi-stage rubbing/polishing, interior shampoo, and hydrophobic sealant.",
                "features": ["Swirl-mark correction", "Engine bay dressing", "6-month hydrophobic coat"],
                "justification": "High-margin detailing package utilizing off-peak bay hours."
            },
        ],
    },
    "automobile_garage": {
        "category": "Automotive",
        "subcategory": "Automobile Repair Garage & Bike Service",
        "keywords": ["garage", "auto repair", "car repair", "bike service", "mechanic", "tyre shop", "spare parts", "automobile"],
        "revenue_model": "Per-Service Labor + Spare Parts Margin",
        "pricing_unit": "per service",
        "is_subscription": False,
        "default_monthly_volume": 160,
        "default_target_margin": 0.36,
        "default_variable_cost": 950.0,
        "default_fixed_costs": 48000.0,
        "variable_cost_note": "Engine oil/filters/spares, mechanic labor hours, waste oil disposal, and lift power",
        "market_range": {"min": 600, "max": 6500, "unit": "per service / repair"},
        "offerings": [
            {
                "name": "Quick Inspection / Tyre & Brake Fix",
                "unit": "per repair",
                "cost_factor": 0.45,
                "margin": 0.42,
                "target_customer": "Walk-in motorists with punctures, battery, or brake-pad issues",
                "description": "Targeted mechanical check, brake-pad swap, or wheel/battery service.",
                "features": ["30-point safety check", "Transparent parts bill", "Same-day release"],
                "justification": "Builds local driver trust and converts emergency visits into regular servicing."
            },
            {
                "name": "Periodic Scheduled Service",
                "unit": "per service",
                "cost_factor": 1.15,
                "margin": 0.35,
                "target_customer": "Car and two-wheeler owners outside OEM free-service window",
                "description": "Engine oil, oil/air filter replacement, coolant top-up, and full wash.",
                "features": ["OEM-spec lubricants", "Old parts returned for trust", "15-day workmanship warranty"],
                "justification": "Predictable recurring workshop volume at 30–40% lower cost than authorized dealers."
            },
            {
                "name": "Major Overhaul / AC & Clutch Job",
                "unit": "per repair",
                "cost_factor": 3.10,
                "margin": 0.36,
                "target_customer": "High-mileage vehicles needing clutch, suspension, or AC rebuild",
                "description": "Multi-hour mechanical overhaul billed by labor hours plus genuine spares.",
                "features": ["Itemized labor + spare estimate", "Road-test sign-off", "Dedicated bay lift"],
                "justification": "High rupee contribution per bay-day for complex skilled labor."
            },
        ],
    },

    # --- H. CONSTRUCTION & HOME SERVICES ---
    "construction_contractor": {
        "category": "Construction and Home Services",
        "subcategory": "Construction, Interior & Home Contracting",
        "keywords": ["construction", "contractor", "interior design", "plumbing", "electrical", "painting", "renovation", "civil", "furniture installation"],
        "revenue_model": "Per-Sq.-Ft. / Per-Project Milestone Contracting",
        "pricing_unit": "per sq. ft.",
        "is_subscription": False,
        "default_monthly_volume": 1800,
        "default_target_margin": 0.25,
        "default_variable_cost": 165.0,
        "default_fixed_costs": 65000.0,
        "variable_cost_note": "Site materials, skilled mason/painter/electrician wages, site transport, and tool wear",
        "market_range": {"min": 80, "max": 2200, "unit": "per sq. ft. / project"},
        "offerings": [
            {
                "name": "Site Visit / Repair Callout",
                "unit": "per visit",
                "cost_factor": 2.40,
                "margin": 0.40,
                "target_customer": "Homeowners needing plumbing, electrical, or minor civil fixes",
                "description": "On-site technician inspection, fault diagnosis, and minor repair execution.",
                "features": ["Upfront rate card", "Skilled verified technician", "7-day work warranty"],
                "justification": "Monetizes site visits while generating leads for full renovation projects."
            },
            {
                "name": "Standard Sq. Ft. Execution",
                "unit": "per sq. ft.",
                "cost_factor": 1.00,
                "margin": 0.24,
                "target_customer": "Residential apartments and commercial offices",
                "description": "Area-based painting, tiling, modular installation, or civil finishing.",
                "features": ["Bill of Quantities (BOQ) transparency", "Stage-wise milestone billing", "Standard branded materials"],
                "justification": "Industry-standard area pricing protecting against material-price swings."
            },
            {
                "name": "Turnkey Interior / Build Project",
                "unit": "per project",
                "cost_factor": 650.0,
                "margin": 0.26,
                "target_customer": "Homeowners and retail outlets seeking end-to-end handover",
                "description": "Design-to-execution turnkey contract with 3D renders and site supervision.",
                "features": ["Dedicated site supervisor", "3D design + material sign-off", "1-year workmanship defect cover"],
                "justification": "Captures full project value with milestone-linked working capital."
            },
        ],
    },

    # --- GENERAL / UNLISTED OFFLINE FALLBACK ---
    "general_offline": {
        "category": "Offline Local Business",
        "subcategory": "General Physical Product / Service Business",
        "keywords": [],
        "revenue_model": "Per-Unit / Per-Service Transaction Sales",
        "pricing_unit": "per unit / service",
        "is_subscription": False,
        "default_monthly_volume": 450,
        "default_target_margin": 0.30,
        "default_variable_cost": 180.0,
        "default_fixed_costs": 38000.0,
        "variable_cost_note": "Direct materials/inventory, direct labor, packaging, and local fulfillment",
        "market_range": {"min": 150, "max": 1200, "unit": "per unit / service"},
        "offerings": [
            {
                "name": "Entry / Basic Offering",
                "unit": "per unit",
                "cost_factor": 0.75,
                "margin": 0.28,
                "target_customer": "First-time local walk-in customers",
                "description": "Core entry-level product or standard service unit.",
                "features": ["Transparent unit pricing", "Immediate local fulfillment", "Quality check"],
                "justification": "Lowers customer trial barrier in the local catchment."
            },
            {
                "name": "Standard Core Offering",
                "unit": "per unit",
                "cost_factor": 1.05,
                "margin": 0.32,
                "target_customer": "Mainstream repeat customers",
                "description": "Primary revenue-generating product or full-service session.",
                "features": ["Full standard specification", "Customer support", "Repeat-buyer value"],
                "justification": "Primary margin pillar sized against local fixed overhead."
            },
            {
                "name": "Premium / Bulk Bundle",
                "unit": "per order",
                "cost_factor": 2.10,
                "margin": 0.35,
                "target_customer": "High-value or group/corporate buyers",
                "description": "Bundled multi-unit order or premium customized service package.",
                "features": ["Priority fulfillment", "Value-added customization", "Higher rupee margin"],
                "justification": "Increases average order value and accelerates fixed-cost recovery."
            },
        ],
    },
}


# ---------------------------------------------------------------------------
# 2. HIERARCHICAL CLASSIFIER & PRODUCT/SERVICE EXTRACTION
# ---------------------------------------------------------------------------
def _extract_products_or_services(context: Dict[str, Any], archetype: Dict[str, Any]) -> List[str]:
    """
    Extracts concrete product/service phrases from the user's title and description.
    Falls back transparently to the subcategory's default offerings when none are listed.
    """
    text = f"{context.get('title', '')} {context.get('description', '')}".strip()
    extracted: List[str] = []

    # Look for explicit comma/and-separated lists after verbs like selling, offering, serving, providing
    m = re.search(
        r"(?:sell(?:ing)?|offer(?:ing)?|serv(?:e|ing)|provid(?:e|ing)|specializ(?:e|ing)\s+in|menu\s+of)\s+([^.;\n]+)",
        text,
        flags=re.IGNORECASE,
    )
    if m:
        raw_items = re.split(r",|\band\b|/", m.group(1))
        for item in raw_items:
            cleaned = re.sub(r"^(?:a|an|the|fresh|quality|affordable)\s+", "", item.strip(), flags=re.IGNORECASE)
            if 2 <= len(cleaned) <= 45:
                extracted.append(cleaned.title())

    if not extracted:
        extracted = [o["name"] for o in archetype["offerings"]]
    return extracted[:5]


def classify_offline_business(context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Hierarchically classifies any startup into:
      delivery_mode -> business_category -> subcategory -> products_services
      -> revenue_model -> pricing_unit.
    """
    title = str(context.get("title") or "")
    industry = str(context.get("industry") or "")
    description = str(context.get("description") or "")
    sector = str(context.get("sector") or context.get("business_type") or "offline").lower()
    combined = f"{title} {industry} {description}".lower()

    delivery_mode = "offline"
    if "hybrid" in sector or "phygital" in sector:
        delivery_mode = "hybrid"
    elif "online" in sector and not any(k in f"{title} {industry}".lower() for k in ("shop", "store", "point", "center", "salon", "clinic", "garage", "wash", "contractor", "bakery", "tiffin")):
        delivery_mode = "online"

    if delivery_mode == "online":
        return {
            "matched_key": "general_offline",
            "is_listed_category": False,
            "delivery_mode": "online",
            "business_category": "Online / Digital SaaS",
            "subcategory": f"{industry or 'Digital'} (Online Platform)",
            "products_services": [title or "Core Platform"],
            "revenue_model": "Tiered Digital / SaaS Pricing",
            "pricing_unit": "per month",
            "is_subscription": True,
        }

    best_key = "general_offline"
    best_score = 0
    for key, spec in SUBCATEGORY_TAXONOMY.items():
        if key == "general_offline":
            continue
        score = 0
        for kw in spec["keywords"]:
            if " " in kw or "-" in kw:
                if kw in combined:
                    score += 3 if kw in title.lower() or kw in industry.lower() else 2
            else:
                if re.search(r"\b" + re.escape(kw) + r"(?:es|s)?\b", combined):
                    score += 3 if kw in title.lower() or kw in industry.lower() else 2
        if score > best_score:
            best_score = score
            best_key = key

    archetype = SUBCATEGORY_TAXONOMY[best_key]

    # Dynamic category/unit refinement for unlisted offline businesses
    inferred_unit = archetype["pricing_unit"]
    inferred_category = archetype["category"]
    inferred_subcategory = archetype["subcategory"]
    if best_key == "general_offline":
        if industry.strip():
            inferred_subcategory = f"{industry.strip()} (Custom Offline Category)"
        if any(w in combined for w in ("sq ft", "sq. ft.", "square feet", "renovation", "interior")):
            inferred_unit = "per sq. ft."
            inferred_category = "Construction and Home Services"
        elif any(w in combined for w in ("hour", "hourly", "consultation", "session", "repair")):
            inferred_unit = "per service"
            inferred_category = "Personal and Professional Services"
        elif any(w in combined for w in ("kg", "litre", "liter", "gram", "pack")):
            inferred_unit = "per kg / pack"
            inferred_category = "Retail"

    products_services = _extract_products_or_services(context, archetype)

    return {
        "matched_key": best_key,
        "is_listed_category": best_key != "general_offline",
        "delivery_mode": delivery_mode,
        "business_category": inferred_category,
        "subcategory": inferred_subcategory,
        "products_services": products_services,
        "revenue_model": archetype["revenue_model"],
        "pricing_unit": inferred_unit,
        "is_subscription": bool(archetype.get("is_subscription", False)),
    }


# ---------------------------------------------------------------------------
# 3. DETERMINISTIC FINANCIAL PRICING CALCULATION ENGINE
# ---------------------------------------------------------------------------
def _safe_num(val: Any, default: Optional[float] = None) -> Optional[float]:
    if val is None or val == "":
        return default
    try:
        n = float(val)
        if math.isnan(n) or math.isinf(n):
            return default
        return n
    except (TypeError, ValueError):
        return default


def calculate_unit_economics(
    unit_variable_cost: float,
    monthly_fixed_costs: float,
    expected_monthly_volume: float,
    target_profit_margin: float = 0.30,
    custom_selling_price: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Pure deterministic financial calculation engine.
    Enforces exact formulas and guards against division by zero, negative
    contribution margins, unrealistic margins >= 100%, and double-counting fixed costs.
    """
    warnings: List[str] = []

    uvc = max(0.0, float(unit_variable_cost or 0.0))
    mfc = max(0.0, float(monthly_fixed_costs or 0.0))
    vol = float(expected_monthly_volume or 0.0)
    margin_target = float(target_profit_margin if target_profit_margin is not None else 0.30)

    # Support either 0.30 or 30 (percentage) passed in
    if margin_target > 1.0:
        margin_target = margin_target / 100.0

    if margin_target >= 0.95:
        warnings.append("Target profit margin >= 95% is unrealistic; capped at 90% for price calculation.")
        margin_target = 0.90
    elif margin_target < 0.0:
        warnings.append("Negative target profit margin supplied; treated as 0% cost-recovery baseline.")
        margin_target = 0.0

    if vol <= 0:
        warnings.append("Expected monthly sales volume is 0; per-unit fixed cost allocation and monthly totals cannot be computed.")
        allocated_fixed = None
        total_unit_cost = None
        recommended_price = round(uvc / (1.0 - margin_target), 2) if margin_target < 1.0 else round(uvc, 2)
        selling_price = round(custom_selling_price, 2) if (custom_selling_price is not None and custom_selling_price > 0) else recommended_price
        profit_per_unit = None
        profit_margin_pct = None
        monthly_revenue = 0.0
        total_monthly_operating_costs = round(mfc, 2)
        monthly_operating_profit = round(-mfc, 2)
        contribution_margin = round(selling_price - uvc, 2)
        if contribution_margin > 0 and mfc > 0:
            break_even_units = math.ceil(mfc / contribution_margin)
        elif mfc == 0:
            break_even_units = 0
        else:
            break_even_units = None
            warnings.append("Contribution margin is zero or negative; break-even quantity is unreachable at this price.")
        return {
            "unit_variable_cost": round(uvc, 2),
            "allocated_fixed_cost_per_unit": allocated_fixed,
            "total_unit_cost": total_unit_cost,
            "recommended_selling_price": recommended_price,
            "selling_price": selling_price,
            "profit_per_unit": profit_per_unit,
            "profit_margin_pct": profit_margin_pct,
            "target_profit_margin_pct": round(margin_target * 100, 1),
            "expected_monthly_volume": 0,
            "monthly_fixed_costs": round(mfc, 2),
            "total_monthly_variable_costs": 0.0,
            "total_monthly_operating_costs": total_monthly_operating_costs,
            "monthly_revenue": monthly_revenue,
            "monthly_operating_profit": monthly_operating_profit,
            "contribution_margin_per_unit": contribution_margin,
            "break_even_units": break_even_units,
            "warnings": warnings,
        }

    allocated_fixed = mfc / vol
    total_unit_cost = uvc + allocated_fixed
    recommended_price = total_unit_cost / (1.0 - margin_target)

    if custom_selling_price is not None and custom_selling_price >= 0:
        selling_price = float(custom_selling_price)
    else:
        selling_price = recommended_price

    profit_per_unit = selling_price - total_unit_cost
    profit_margin_pct = (profit_per_unit / selling_price * 100.0) if selling_price > 0 else -100.0

    # Monthly P&L (NO double-counting of fixed costs: total_opex = variable * vol + fixed)
    total_monthly_variable = uvc * vol
    total_monthly_opex = total_monthly_variable + mfc
    monthly_revenue = selling_price * vol
    monthly_operating_profit = monthly_revenue - total_monthly_opex

    contribution_margin = selling_price - uvc
    if contribution_margin <= 0:
        break_even_units = None
        warnings.append(
            f"Negative or zero contribution margin (₹{contribution_margin:,.2f}/unit): selling price does not cover variable cost per unit."
        )
    else:
        break_even_units = math.ceil(mfc / contribution_margin) if mfc > 0 else 0
        if break_even_units > vol * 3:
            warnings.append(
                f"High break-even threshold ({break_even_units:,} units vs. {int(vol):,} expected monthly volume); fixed costs are high relative to volume."
            )

    if profit_per_unit < 0:
        warnings.append(
            f"Operating at a unit loss of ₹{abs(profit_per_unit):,.2f}/unit at current price and volume."
        )

    return {
        "unit_variable_cost": round(uvc, 2),
        "allocated_fixed_cost_per_unit": round(allocated_fixed, 2),
        "total_unit_cost": round(total_unit_cost, 2),
        "recommended_selling_price": round(recommended_price, 2),
        "selling_price": round(selling_price, 2),
        "profit_per_unit": round(profit_per_unit, 2),
        "profit_margin_pct": round(profit_margin_pct, 2),
        "target_profit_margin_pct": round(margin_target * 100, 1),
        "expected_monthly_volume": round(vol, 2),
        "monthly_fixed_costs": round(mfc, 2),
        "total_monthly_variable_costs": round(total_monthly_variable, 2),
        "total_monthly_operating_costs": round(total_monthly_opex, 2),
        "monthly_revenue": round(monthly_revenue, 2),
        "monthly_operating_profit": round(monthly_operating_profit, 2),
        "contribution_margin_per_unit": round(contribution_margin, 2),
        "break_even_units": break_even_units,
        "warnings": warnings,
    }


# ---------------------------------------------------------------------------
# 4. COMPETITOR-BASED PRICE INTELLIGENCE (ZERO FABRICATION)
# ---------------------------------------------------------------------------
def build_competitor_price_intelligence(
    context: Dict[str, Any],
    classification: Dict[str, Any],
    archetype: Dict[str, Any],
    competitors: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Strictly separates:
      1. Verified competitor prices (only if actually retrieved from real sources)
      2. Estimated market price ranges (labelled as benchmark)
      3. Strategic positioning recommendations
    Never fabricates competitor prices.
    """
    comps = competitors or []
    verified_prices: List[Dict[str, Any]] = []

    for c in comps:
        raw_price_text = str(c.get("pricing_details") or "").strip()
        sources = c.get("data_sources") or []
        evidence_status = str(c.get("evidence_status") or "").lower()
        # Only treat as verified if there is an actual numeric price AND a non-AI source
        has_real_source = any(
            s in str(sources).lower()
            for s in ("web", "website", "tomtom", "here", "official", "menu")
        ) or evidence_status in ("verified", "web_verified")
        if raw_price_text and re.search(r"(?:₹|rs\.?|inr|\$)\s*\d+", raw_price_text, re.I) and has_real_source:
            verified_prices.append({
                "competitor_name": c.get("name", "Nearby Competitor"),
                "price_info": raw_price_text,
                "distance_km": c.get("distance_km"),
                "location": c.get("location") or context.get("location"),
                "source": ", ".join(sources) if sources else (c.get("source_label") or "Verified Web Source"),
                "retrieved_at": str(c.get("data_freshness") or datetime.now(timezone.utc).strftime("%Y-%m-%d")),
            })

    nearby_summary = [
        {
            "name": c.get("name"),
            "distance_km": c.get("distance_km"),
            "sources": c.get("data_sources") or [c.get("source_label") or "OpenStreetMap"],
        }
        for c in comps[:8]
        if c.get("name")
    ]

    market_range = archetype.get("market_range", {"min": 100, "max": 1000, "unit": classification["pricing_unit"]})
    status_message = (
        f"Retrieved {len(verified_prices)} verified competitor price reference(s)."
        if verified_prices
        else "Competitor pricing data unavailable."
    )

    return {
        "status_message": status_message,
        "verified_competitor_prices": verified_prices,
        "nearby_competitors_count": len(nearby_summary),
        "nearby_competitors": nearby_summary,
        "geographic_relevance": {
            "location": context.get("location") or context.get("country") or "India",
            "radius_km": context.get("radius_km", 5.0),
            "note": "OpenStreetMap / HERE / TomTom provide physical business locations and identities, not product menu prices.",
        },
        "estimated_market_price_range": {
            "min": market_range["min"],
            "max": market_range["max"],
            "unit": market_range["unit"],
            "source_label": "Estimated Market Range (Benchmark — Not Observed Competitor Menu)",
        },
        "strategic_positioning": (
            f"Position {context.get('title') or classification['subcategory']} competitively within the "
            f"₹{market_range['min']:,}–₹{market_range['max']:,} {market_range['unit']} benchmark range "
            f"while anchoring prices above total unit cost."
        ),
    }


# ---------------------------------------------------------------------------
# 5. MAIN REUSABLE PRICING ENGINE ORCHESTRATOR
# ---------------------------------------------------------------------------
class PricingEngine:
    """One reusable engine for any offline (or hybrid/online) business."""

    @classmethod
    def generate_pricing_plan(
        cls,
        context: Dict[str, Any],
        financial_record: Optional[Dict[str, Any]] = None,
        competitors: Optional[List[Dict[str, Any]]] = None,
        overrides: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        overrides = overrides or {}
        fin = financial_record or {}

        classification = classify_offline_business(context)
        archetype = SUBCATEGORY_TAXONOMY[classification["matched_key"]]

        # --- Resolve cost & volume inputs with full provenance tracking ---
        cost_sources: List[Dict[str, str]] = []
        missing_inputs: List[str] = []

        # Monthly Fixed Costs (rent + staff + utilities + marketing from FinancialAnalysis or fallback)
        db_rent = _safe_num(fin.get("rent_cost"))
        db_staff = _safe_num(fin.get("staff_cost"))
        db_util = _safe_num(fin.get("utility_cost"))
        db_mkt = _safe_num(fin.get("marketing_cost"))
        db_fixed_sum = sum(v for v in (db_rent, db_staff, db_util, db_mkt) if v is not None and v > 0)

        if _safe_num(overrides.get("monthly_fixed_costs")) is not None:
            monthly_fixed = float(overrides["monthly_fixed_costs"])
            fixed_source = "User-edited assumption"
        elif db_fixed_sum > 0:
            monthly_fixed = db_fixed_sum
            fixed_source = "Financial analysis model (rent, staff, utilities, marketing)"
        else:
            monthly_fixed = archetype["default_fixed_costs"]
            fixed_source = "Category benchmark assumption (rent, salaries, utilities, overhead)"
            missing_inputs.append("Actual monthly rent, staff salaries, and utility bills")

        cost_sources.append({
            "item": "Monthly Fixed Costs",
            "value": f"₹{monthly_fixed:,.0f}",
            "source": fixed_source,
        })

        # Expected Monthly Sales Volume
        items_per_visit = 2.0 if classification["matched_key"] in ("biryani_point", "tiffin_center", "bakery", "grocery_store", "restaurant") else 1.0
        db_daily_cust = _safe_num(fin.get("daily_customers_estimate"))
        if _safe_num(overrides.get("expected_monthly_volume")) is not None:
            monthly_volume = float(overrides["expected_monthly_volume"])
            vol_source = "User-edited sales volume"
        elif db_daily_cust is not None and db_daily_cust > 0:
            monthly_volume = db_daily_cust * 26.0 * items_per_visit
            vol_source = f"Derived from financial estimate ({int(db_daily_cust)} customers/day × 26 days × {items_per_visit:g} units/visit)"
        else:
            monthly_volume = float(archetype["default_monthly_volume"])
            vol_source = "Category benchmark sales volume"
            missing_inputs.append("Expected monthly sales volume (units/services per month)")

        cost_sources.append({
            "item": f"Expected Monthly Volume ({classification['pricing_unit']})",
            "value": f"{monthly_volume:,.0f}",
            "source": vol_source,
        })

        # Unit Variable Cost
        db_raw_mat = _safe_num(fin.get("raw_material_cost"))
        if _safe_num(overrides.get("unit_variable_cost")) is not None:
            unit_var_cost = float(overrides["unit_variable_cost"])
            var_source = "User-edited variable cost per unit"
        elif db_raw_mat is not None and db_raw_mat > 0 and monthly_volume > 0:
            # Guard against raw_material_cost exceeding plausible per-unit ranges by keeping benchmark when skewed
            derived_uvc = db_raw_mat / monthly_volume
            if 5.0 <= derived_uvc <= archetype["default_variable_cost"] * 4.0:
                unit_var_cost = round(derived_uvc, 2)
                var_source = "Derived from financial raw-material/procurement estimate ÷ monthly volume"
            else:
                unit_var_cost = archetype["default_variable_cost"]
                var_source = f"Category benchmark ({archetype['variable_cost_note']})"
                missing_inputs.append("Exact per-unit material, packaging, and direct labor cost")
        else:
            unit_var_cost = archetype["default_variable_cost"]
            var_source = f"Category benchmark ({archetype['variable_cost_note']})"
            missing_inputs.append("Exact per-unit material, packaging, and direct labor cost")

        cost_sources.append({
            "item": f"Unit Variable Cost ({classification['pricing_unit']})",
            "value": f"₹{unit_var_cost:,.2f}",
            "source": var_source,
        })

        # Target Profit Margin
        if _safe_num(overrides.get("target_profit_margin")) is not None:
            target_margin = float(overrides["target_profit_margin"])
        else:
            target_margin = archetype["default_target_margin"]

        custom_price = _safe_num(overrides.get("custom_selling_price"))

        # --- Core Deterministic Economics ---
        unit_economics = calculate_unit_economics(
            unit_variable_cost=unit_var_cost,
            monthly_fixed_costs=monthly_fixed,
            expected_monthly_volume=monthly_volume,
            target_profit_margin=target_margin,
            custom_selling_price=custom_price,
        )

        # --- Build up to 3 Business-Specific Tiers / Offerings ---
        tiers: List[Dict[str, Any]] = []
        raw_offerings = archetype["offerings"][:3]
        extracted_names = classification["products_services"]

        for idx, off in enumerate(raw_offerings):
            tier_uvc = round(unit_var_cost * off["cost_factor"], 2)
            # Allocate fixed cost across expected monthly volume proportional to unit weight
            tier_econ = calculate_unit_economics(
                unit_variable_cost=tier_uvc,
                monthly_fixed_costs=monthly_fixed,
                expected_monthly_volume=monthly_volume,
                target_profit_margin=off["margin"],
            )
            display_name = off["name"]
            if (
                classification["matched_key"] == "general_offline"
                and idx < len(extracted_names)
                and extracted_names[idx] != off["name"]
            ):
                display_name = extracted_names[idx]

            tiers.append({
                "tier": display_name,
                "description": off["description"],
                "target": off["target_customer"],
                "pricing_unit": off["unit"],
                "recommended_price": tier_econ["recommended_selling_price"],
                "price_display": f"₹{tier_econ['recommended_selling_price']:,.0f}",
                "estimated_cost": tier_econ["total_unit_cost"],
                "unit_variable_cost": tier_econ["unit_variable_cost"],
                "allocated_fixed_cost": tier_econ["allocated_fixed_cost_per_unit"],
                "profit_per_unit": tier_econ["profit_per_unit"],
                "profit_margin_pct": tier_econ["profit_margin_pct"],
                "features": off["features"],
                "business_justification": off["justification"],
                "popular": idx == 1,
                "source_label": "Calculated from cost assumptions" if missing_inputs else "Calculated from financial inputs",
            })

        # --- Competitor Intelligence ---
        competitor_intel = build_competitor_price_intelligence(
            context=context,
            classification=classification,
            archetype=archetype,
            competitors=competitors,
        )

        # Confidence indicator
        if overrides:
            confidence = "User-Calibrated"
        elif not missing_inputs:
            confidence = "Moderate (Financial Model Inputs)"
        else:
            confidence = "Preliminary (Benchmark Assumptions)"

        return {
            "engine_version": "2.0-dynamic-offline",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "classification": classification,
            "confidence": confidence,
            "is_planning_assumption": bool(missing_inputs),
            "missing_inputs_guidance": missing_inputs,
            "cost_sources": cost_sources,
            "unit_economics": unit_economics,
            "pricing_tiers": tiers,
            "competitor_intelligence": competitor_intel,
            "assumptions": {
                "unit_variable_cost": unit_var_cost,
                "monthly_fixed_costs": monthly_fixed,
                "expected_monthly_volume": monthly_volume,
                "target_profit_margin_pct": round((target_margin * 100.0) if target_margin <= 1.0 else target_margin, 1),
                "custom_selling_price": custom_price,
            },
        }
