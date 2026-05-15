"""
Merge the detail-scraped catalog (with remote_testing, adaptive_irt flags)
with the inferred-description catalog.
"""
import json

# Load detail-scraped (has correct remote/adaptive flags, bad descriptions)
with open("shl_catalog.json", "r", encoding="utf-8") as f:
    detail_scraped = json.load(f)

# Load raw (has correct structure)
with open("shl_catalog_raw.json", "r", encoding="utf-8") as f:
    raw = json.load(f)

# Build lookup by URL from detail-scraped
detail_by_url = {a["url"]: a for a in detail_scraped if a.get("url")}
raw_by_url = {a["url"]: a for a in raw if a.get("url")}

print(f"Detail scraped: {len(detail_scraped)}")
print(f"Raw: {len(raw)}")

# Check remote_testing counts
remote_count = sum(1 for a in detail_scraped if a.get("remote_testing"))
print(f"Remote testing (detail): {remote_count}")

# The detail-scraped catalog already has the inferred descriptions from build_catalog.py
# and the remote/adaptive flags. We just need to fix the descriptions.
# Re-run build_catalog.py logic on the detail-scraped data

TEST_TYPE_MAP = {
    "A": "Ability & Aptitude",
    "B": "Biodata & Situational Judgement",
    "C": "Competencies",
    "D": "Development & 360",
    "E": "Assessment Exercises",
    "K": "Knowledge & Skills",
    "P": "Personality & Behavior",
    "S": "Simulations",
}

def infer_description(name: str, test_type: str) -> str:
    name_lower = name.lower()
    types = [t.strip() for t in test_type.split(",") if t.strip()]
    type_names = [TEST_TYPE_MAP.get(t, t) for t in types]
    
    tech_keywords = [
        "java", ".net", "python", "javascript", "c++", "c#", "sql", "html", "css",
        "angular", "react", "node", "php", "ruby", "scala", "kotlin", "swift",
        "docker", "kubernetes", "aws", "azure", "gcp", "cloud", "devops", "git",
        "spring", "hibernate", "selenium", "jenkins", "ansible", "terraform",
        "hadoop", "spark", "kafka", "mongodb", "mysql", "postgresql", "oracle",
        "tableau", "power bi", "excel", "machine learning", "data science",
        "cobol", "sap", "salesforce", "sharepoint", "ios", "android",
    ]
    
    for kw in tech_keywords:
        if kw in name_lower:
            kw_display = kw.upper() if len(kw) <= 4 else kw.title()
            return (
                f"{name} is a technical knowledge and skills assessment measuring proficiency "
                f"in {kw_display} concepts, syntax, best practices, and practical application. "
                f"Ideal for technical roles requiring demonstrated {kw_display} expertise."
            )
    
    if "opq" in name_lower or ("personality" in name_lower and "P" in types):
        return (
            f"{name} is a comprehensive personality and behavioral assessment measuring "
            f"work-relevant personality dimensions including leadership style, interpersonal skills, "
            f"thinking style, and emotional resilience. Used for selection, development, and talent management."
        )
    
    if "numerical" in name_lower:
        return (
            f"{name} measures numerical reasoning ability — the capacity to work with numbers, "
            f"interpret data, and draw logical conclusions from quantitative information. "
            f"Used for roles requiring data analysis, finance, and analytical thinking."
        )
    
    if "verbal" in name_lower:
        return (
            f"{name} measures verbal reasoning ability — understanding written information, "
            f"drawing inferences, and evaluating arguments. Used for roles requiring communication "
            f"and comprehension of complex information."
        )
    
    if "inductive" in name_lower or "abstract" in name_lower:
        return (
            f"{name} measures abstract and inductive reasoning — the ability to identify patterns, "
            f"think conceptually, and solve novel problems. A strong predictor of learning potential."
        )
    
    if "deductive" in name_lower or "logical" in name_lower:
        return (
            f"{name} measures deductive reasoning and logical thinking — applying rules to reach "
            f"conclusions and solve structured problems."
        )
    
    if "situational" in name_lower or "sjt" in name_lower or "B" in types:
        return (
            f"{name} presents realistic workplace scenarios to assess judgment, values alignment, "
            f"and effective behavioral responses. Used for cultural fit and potential assessment."
        )
    
    if "simulation" in name_lower or "S" in types:
        return (
            f"{name} is a work simulation that replicates real job tasks to assess competencies "
            f"in a realistic context. Measures job-specific skills and behavioral tendencies."
        )
    
    if "leadership" in name_lower or "executive" in name_lower:
        return (
            f"{name} assesses leadership competencies, executive potential, and management "
            f"effectiveness. Evaluates strategic thinking, influence, and organizational impact."
        )
    
    if "360" in name_lower or "multi-rater" in name_lower or "D" in types:
        return (
            f"{name} is a 360-degree feedback and development tool providing multi-rater "
            f"insights into competencies and performance for professional development."
        )
    
    if "customer service" in name_lower or "contact center" in name_lower:
        return (
            f"{name} evaluates customer service competencies including communication, "
            f"problem resolution, empathy, and service orientation for customer-facing roles."
        )
    
    if "sales" in name_lower:
        return (
            f"{name} assesses sales competencies including persuasion, relationship-building, "
            f"prospecting, and closing skills for sales roles."
        )
    
    if "cashier" in name_lower or "retail" in name_lower:
        return (
            f"{name} evaluates key competencies for retail and cashier roles including "
            f"customer interaction, attention to detail, and basic numeracy."
        )
    
    if "entry level" in name_lower:
        return (
            f"{name} is designed for entry-level role assessment, evaluating fundamental "
            f"competencies, work values, and potential for growth."
        )
    
    if "graduate" in name_lower or "apprentice" in name_lower:
        return (
            f"{name} is designed for graduate and apprentice-level candidates, assessing "
            f"cognitive potential, personality traits, and learning agility."
        )
    
    if "data entry" in name_lower or "typing" in name_lower or "filing" in name_lower:
        return (
            f"{name} measures clerical and administrative skills including speed, accuracy, "
            f"and attention to detail for administrative roles."
        )
    
    if "writing" in name_lower or "communication" in name_lower:
        return (
            f"{name} assesses written communication skills — clarity, structure, grammar, "
            f"and professional tone for roles requiring strong written communication."
        )
    
    # Engineering domains
    engineering = ["engineering", "chemical", "civil", "mechanical", "electrical", 
                    "electronics", "biotech", "ceramic", "fire"]
    for eng in engineering:
        if eng in name_lower:
            return (
                f"{name} assesses technical knowledge and competencies in {eng.title()} "
                f"domains for engineering and technical roles."
            )
    
    # Medical/healthcare
    medical = ["cardiology", "dermatology", "medical", "pharmacy", "nursing", "health"]
    for med in medical:
        if med in name_lower:
            return (
                f"{name} evaluates knowledge and competencies in {med.title()} "
                f"for healthcare and clinical roles."
            )
    
    # General fallback
    type_str = ", ".join(type_names) if type_names else "General Assessment"
    return (
        f"{name} is an SHL assessment in the {type_str} category. "
        f"Used in talent selection and development to evaluate relevant competencies "
        f"and capabilities for professional roles."
    )


def infer_job_levels(name: str) -> list:
    n = name.lower()
    levels = []
    if "entry level" in n or "cashier" in n or "apprentice" in n:
        levels.append("Entry Level")
    if "graduate" in n:
        levels.append("Graduate")
    if "manager" in n or "supervisor" in n:
        levels.append("Manager")
    if "senior" in n or "director" in n or "executive" in n:
        levels.append("Senior/Executive")
    return levels or ["All Levels"]


# Rebuild the catalog with proper inferred descriptions
enhanced = []
for item in detail_scraped:
    name = item.get("name", "").strip()
    url = item.get("url", "").strip()
    test_type = item.get("test_type", "").strip()
    
    if not name or not url or "shl.com" not in url:
        continue
    
    # Fix description - replace browser warning
    desc = item.get("description", "")
    if not desc or "Outdated browser" in desc or len(desc) < 50:
        desc = infer_description(name, test_type)
    
    type_codes = [t.strip() for t in test_type.split(",") if t.strip() in TEST_TYPE_MAP]
    type_names = [TEST_TYPE_MAP[t] for t in type_codes]
    
    enhanced.append({
        "name": name,
        "url": url,
        "test_type": ", ".join(type_codes),
        "test_type_names": ", ".join(type_names),
        "remote_testing": item.get("remote_testing", False),
        "adaptive_irt": item.get("adaptive_irt", False),
        "description": desc,
        "job_levels": item.get("job_levels") or infer_job_levels(name),
    })

print(f"\nFinal catalog: {len(enhanced)} assessments")
print(f"Remote testing enabled: {sum(1 for a in enhanced if a['remote_testing'])}")

# Type distribution
from collections import Counter
type_counter = Counter()
for a in enhanced:
    for t in a["test_type"].split(", "):
        if t.strip():
            type_counter[t.strip()] += 1

print("\nType distribution:")
for t, c in sorted(type_counter.items()):
    print(f"  {t} ({TEST_TYPE_MAP.get(t,'?')}): {c}")

# Save
with open("shl_catalog.json", "w", encoding="utf-8") as f:
    json.dump(enhanced, f, indent=2, ensure_ascii=False)

print("\nSaved merged catalog to shl_catalog.json")

# Sample
print("\nSample entries:")
for a in enhanced[:3]:
    print(f"\n  {a['name']}")
    print(f"  URL: {a['url']}")
    print(f"  Type: {a['test_type_names']}")
    print(f"  Remote: {a['remote_testing']}")
    print(f"  Desc: {a['description'][:100]}")
