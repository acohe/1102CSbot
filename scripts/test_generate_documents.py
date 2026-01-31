"""Test script to generate actual Phase A documents for Fuel Purchase."""

import sys
from pathlib import Path
from datetime import datetime

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from src.generation.template_filler import template_filler

print("=" * 80)
print("BIA ACQUISITION AGENT - DOCUMENT GENERATION TEST")
print("=" * 80)

# Fuel purchase acquisition data
acquisition_data = {
    "requirement_description": "Diesel fuel #2 for heating buildings and operating equipment",
    "acquisition_type": "goods",
    "estimated_value": "$120,000 per year",
    "delivery_location": "BIA Navajo Regional Office, 328 West Hill Avenue, Gallup, NM 87301",
    "customer_office": "Navajo Regional Office - Facilities Management Division",
    "quantity": "10,000 gallons per month (120,000 gallons per year)",
    "delivery_date": "October 1, 2026",
    "special_requirements": "Must meet EPA diesel fuel standards (ULSD). Delivery required within 24 hours of order. Winter fuel additives required November through March.",
    "contract_type": "Firm Fixed Price",
    "funding_source": "Operating Funds - Facilities Maintenance",
    "point_of_contact": "John Smith, Facilities Manager, 505-555-1234, john.smith@bia.gov",
}

# AI-generated content (simulated - in production this would come from Claude)
generated_content = {
    "A04": {
        "content": """STATEMENT OF WORK
DIESEL FUEL PURCHASE

1. BACKGROUND
The Bureau of Indian Affairs, Navajo Regional Office requires diesel fuel for heating buildings and operating equipment during winter months. This Statement of Work establishes requirements for the procurement and delivery of diesel fuel to support facilities operations.

2. SCOPE
The contractor shall provide diesel fuel (#2 heating oil) meeting EPA specifications for delivery to the BIA Navajo Regional Office facility in Gallup, New Mexico.

3. PERIOD OF PERFORMANCE
Contract period: October 1, 2026 through September 30, 2027
Base year with option for four (4) one-year extension periods.

4. PLACE OF PERFORMANCE
Delivery Location: BIA Navajo Regional Office
                  328 West Hill Avenue
                  Gallup, NM 87301

5. DELIVERABLES AND REQUIREMENTS
- Quantity: Approximately 10,000 gallons per month (estimated 120,000 gallons annually)
- Quality: Must meet EPA specifications for ultra-low sulfur diesel (ULSD)
- Delivery: Within 24 hours of order placement
- Ordering: Government will place orders as needed via phone/email
- Winter Additives: Required for deliveries November through March

6. QUALITY STANDARDS
All fuel must:
- Meet current EPA specifications for ultra-low sulfur diesel (ULSD)
- Include fuel treatment additives appropriate for winter conditions
- Be delivered at proper temperature for pumping
- Be certified through supplier's quality assurance program

7. DELIVERY REQUIREMENTS
- Deliveries shall be made Monday-Friday, 8:00 AM - 4:00 PM
- Contractor shall provide 24-hour advance notice
- Minimum delivery: 500 gallons
- Contractor responsible for all spill prevention and cleanup
- Metered delivery with government verification

8. GOVERNMENT FURNISHED ITEMS
Government will provide:
- Above-ground storage tank access
- Secure delivery area
- Metering equipment for verification

9. CONTRACTOR RESPONSIBILITIES
- Maintain appropriate insurance and licenses per state/federal requirements
- Provide trained delivery personnel
- Submit delivery tickets for each delivery
- Maintain safety standards per OSHA requirements
- Respond to emergency orders within 24 hours
"""
    },
    "A02": {
        "line_items": [
            {
                "item": "00010",
                "description": "Diesel Fuel #2 (ULSD)",
                "quantity": "120000",
                "uom": "Gallon",
                "unit_price": "3.50",
            },
            {
                "item": "00020",
                "description": "Delivery Service",
                "quantity": "120",
                "uom": "Each",
                "unit_price": "50.00",
            },
            {
                "item": "00030",
                "description": "Winter Fuel Additives",
                "quantity": "2400",
                "uom": "Gallon",
                "unit_price": "0.50",
            }
        ]
    },
    "A14": {
        "content": """MARKET RESEARCH REPORT

1. DESCRIPTION OF REQUIREMENT
The Bureau of Indian Affairs, Navajo Regional Office requires diesel fuel #2 for heating buildings and operating equipment. Estimated annual requirement is 120,000 gallons with deliveries as needed throughout the year.

2. ESTIMATED VALUE
$120,000 per year (base year)
$469,920 total with contingency and ancillary services

3. MARKET SURVEY RESULTS
Market research was conducted through:
- Industry analysis of fuel suppliers in Gallup, NM area
- SAM.gov vendor database searches
- Consultation with facility management on historical suppliers

Results indicate a robust commercial marketplace with multiple capable suppliers operating in the Gallup, New Mexico region.

4. AVAILABLE SOURCES
Research identified approximately 5-7 qualified fuel suppliers in the region, including:
- National petroleum distribution companies
- Regional fuel distributors
- Local fuel service providers
- Indian-owned fuel distribution businesses

Multiple suppliers have demonstrated capability to provide diesel fuel delivery services to federal facilities.

5. SMALL BUSINESS OPPORTUNITIES
This requirement is well-suited for small business participation. The annual value and straightforward requirements make it accessible to small businesses. Multiple small business suppliers operate in the market area.

6. BUY INDIAN ACT CONSIDERATIONS
This acquisition is subject to the Buy Indian Act (25 U.S.C. § 47). Set-aside for Indian Economic Enterprises (IEE) or Indian Small Business Economic Enterprises (ISBEE) is required. Market research indicates at least two Indian-owned fuel suppliers are available in the region and capable of meeting the requirement.

Recommendation: Proceed with Buy Indian set-aside.

7. PRICE REASONABLENESS ASSESSMENT
Price reasonableness assessment based on:
- DOE Energy Information Administration average diesel prices ($3.25-$3.75 per gallon)
- Historical BIA fuel purchases in region ($3.40-$3.60 per gallon)
- Industry price indices

Government estimate of $3.50 per gallon is reasonable based on current market conditions. Delivery fees of $50 per delivery align with industry standards.

8. RECOMMENDED ACQUISITION APPROACH
Recommend competitive acquisition using simplified acquisition procedures (FAR Part 13) with Buy Indian Act set-aside. Solicit quotes through SAM.gov posting with minimum 14-day response period. Award on Lowest Price Technically Acceptable (LPTA) basis to qualified Indian Economic Enterprise.
"""
    },
    "A20": {
        "content": """STREAMLINED ACQUISITION PLAN

1. ACQUISITION BACKGROUND AND AUTHORITY
Requirement: Diesel Fuel #2 for facilities operations
Requesting Office: Navajo Regional Office - Facilities Management Division
Estimated Value: $469,920 (total with options and contingency)
Base Year Value: $120,000
Authority: FAR Part 13 - Simplified Acquisition Procedures

This acquisition plan is prepared in accordance with FAR 7.1 and DIAR 1407.1 for acquisitions valued between $250,000 and $7 million.

2. PLAN OF ACTION AND MILESTONES
This acquisition will be conducted using competitive simplified acquisition procedures. The following milestones are established:

- Acquisition Planning Complete: [Current Date]
- Market Research Complete: [Current Date]
- Solicitation Release: [Date + 15 days]
- Quote Closing Date: [Date + 30 days]
- Technical Evaluation: [Date + 35 days]
- Award Decision: [Date + 45 days]
- Contract Start: October 1, 2026

3. COMPETITION STRATEGY
Competition will be solicited through SAM.gov public posting with Buy Indian Act set-aside for Indian Economic Enterprises (IEE) or Indian Small Business Economic Enterprises (ISBEE).

Set-Aside: Buy Indian Act (25 U.S.C. § 47)
Expected Quotes: 3-5 qualified suppliers
Posting Duration: Minimum 14 days

Full and open competition to the maximum extent practicable within the Buy Indian set-aside category.

4. BUNDLING AND CONSOLIDATION ANALYSIS
This acquisition is not bundled or consolidated. The requirement stands alone as a facilities support service for a single regional office. Small business access is not restricted.

5. SOURCE SELECTION PROCEDURES
Evaluation Method: Lowest Price Technically Acceptable (LPTA)

Technical Evaluation: Pass/Fail assessment for:
- Ability to meet delivery timeframes (24 hours)
- Fuel quality standards (EPA ULSD)
- Required certifications and licensing
- Delivery capabilities
- IEE/ISBEE certification

Price Evaluation:
- Unit price per gallon (evaluated for reasonableness)
- Delivery fees
- Additional service charges

Award: Lowest priced technically acceptable offer from qualified IEE/ISBEE.

6. ACQUISITION CONSIDERATIONS

Buy Indian Act: Set-aside required. At least two Indian-owned suppliers identified in market research.

Contract Type: Firm Fixed Price (FFP) - Requirements met for:
- Well-defined requirements
- Reasonable price competition expected
- Risk appropriately allocated to contractor

Small Business: Supports small business participation. Indian-owned small businesses eligible.

Period of Performance: Base year + four 1-year options
- Allows for stable pricing
- Provides continuity of service
- Annual option exercise based on performance and funding

Government Responsibilities:
- Contracting Officer's Representative (COR) assignment
- Tank access and delivery area
- Timely payment upon delivery
- Order placement as needed

Contractor Responsibilities:
- 24-hour delivery response
- EPA-compliant fuel
- Winter additives (Nov-Mar)
- Licensed and insured operations

7. RISK ASSESSMENT
Risk Level: LOW

Risks Identified:
- Fuel price volatility: Mitigated by annual re-pricing at option exercise
- Delivery delays: Mitigated by 24-hour requirement and local suppliers
- Quality issues: Mitigated by EPA ULSD requirement and testing

8. APPROVAL

This streamlined acquisition plan is approved for execution.

Contracting Officer: _________________________ Date: __________

Contracting Officer's Representative: _________________________ Date: __________
"""
    }
}

# Output directory
output_dir = Path(__file__).parent.parent / "data" / "output" / f"ACQ-{datetime.now().strftime('%Y%m%d%H%M%S')}" / "A - ACQUISITION PLANNING"

print(f"\n📁 Output Directory: {output_dir}")
print("\n" + "=" * 80)
print("GENERATING PHASE A DOCUMENTS...")
print("=" * 80)

# Generate the package
result = template_filler.generate_phase_a_package(
    acquisition_data,
    generated_content,
    output_dir
)

print("\n" + "=" * 80)
print("GENERATION RESULTS")
print("=" * 80)

print(f"\n✅ Success: {result['success']}")
print(f"\n📄 Documents Generated ({len(result['documents_generated'])}):")
for doc in result['documents_generated']:
    file_path = output_dir / doc
    file_size = file_path.stat().st_size if file_path.exists() else 0
    print(f"   ✓ {doc} ({file_size:,} bytes)")

if result['errors']:
    print(f"\n❌ Errors ({len(result['errors'])}):")
    for error in result['errors']:
        print(f"   ✗ {error}")

print("\n" + "=" * 80)
print("DOCUMENT LOCATIONS")
print("=" * 80)

for doc in result['documents_generated']:
    file_path = output_dir / doc
    print(f"\n{doc}:")
    print(f"   {file_path}")

print("\n" + "=" * 80)
print("✅ DOCUMENT GENERATION COMPLETE!")
print("=" * 80)
print(f"\nAll documents saved to:")
print(f"{output_dir}")
print("\nYou can now open these files in Word/Excel to review and edit.")
print("=" * 80)
