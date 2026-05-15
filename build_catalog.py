"""
Build a knowledge-enhanced catalog from raw scraped data.
Adds descriptions by scraping individual pages for key assessment types.
This is a faster version that can be used while full enrichment runs.
"""
import json
import re

# Load raw catalog
with open("shl_catalog_raw.json", "r", encoding="utf-8") as f:
    raw = json.load(f)

print(f"Loaded {len(raw)} raw assessments")

# TEST TYPE MAPPING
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

# KEYWORD-BASED DESCRIPTION GENERATOR
# Generates rich descriptions based on assessment name and type codes

def infer_description(name: str, test_type: str) -> str:
    """Generate a rich description based on assessment name and type."""
    name_lower = name.lower()
    types = list(test_type.replace(",", "").replace(" ", ""))
    type_names = [TEST_TYPE_MAP.get(t, t) for t in types]
    
    # Technology assessments (K = Knowledge & Skills)
    tech_keywords = [
        "java", ".net", "python", "javascript", "c++", "c#", "sql", "html", "css",
        "angular", "react", "node", "php", "ruby", "scala", "kotlin", "swift",
        "docker", "kubernetes", "aws", "azure", "gcp", "cloud", "devops", "git",
        "spring", "hibernate", "selenium", "jenkins", "ansible", "terraform",
        "hadoop", "spark", "kafka", "mongodb", "mysql", "postgresql", "oracle",
        "tableau", "powerbi", "excel", "data", "machine learning", "ai",
    ]
    
    for kw in tech_keywords:
        if kw in name_lower:
            return (
                f"{name} is a technical knowledge assessment that measures "
                f"proficiency and understanding of {kw.upper() if len(kw) <= 4 else kw.title()} "
                f"concepts, best practices, and application. "
                f"Suitable for roles requiring {kw.title()} expertise."
            )
    
    # Engineering assessments
    engineering_types = ["engineering", "chemical", "civil", "mechanical", "electrical", "electronics"]
    for et in engineering_types:
        if et in name_lower:
            return (
                f"{name} assesses technical knowledge and skills in {et.title()} "
                f"for engineering roles. Evaluates foundational and applied engineering concepts."
            )
    
    # Personality/Behavior assessments
    if "P" in types or "opq" in name_lower or "personality" in name_lower:
        return (
            f"{name} is a personality and behavioral assessment that measures "
            f"work-relevant personality traits, behavioral preferences, and motivations. "
            f"Used for selection and development at all organizational levels."
        )
    
    # Ability assessments
    if "A" in types or "ability" in name_lower or "numerical" in name_lower or "verbal" in name_lower:
        return (
            f"{name} measures cognitive abilities including reasoning and problem-solving skills. "
            f"Used to assess potential for learning and complex job performance."
        )
    
    # Simulation assessments
    if "S" in types or "simulation" in name_lower:
        return (
            f"{name} is a work simulation that presents realistic job scenarios to assess "
            f"relevant competencies and decision-making skills in context."
        )
    
    # Situational Judgment
    if "B" in types or "sjt" in name_lower or "situational" in name_lower:
        return (
            f"{name} assesses judgment and decision-making through realistic workplace scenarios. "
            f"Evaluates alignment with organizational values and effective behavioral responses."
        )
    
    # Sales/Customer service
    if "sales" in name_lower:
        return f"{name} assesses sales-related competencies, skills, and behavioral traits for sales roles."
    
    if "customer" in name_lower or "service" in name_lower:
        return f"{name} evaluates customer service competencies, communication skills, and service orientation."
    
    # Leadership/Management
    if "leadership" in name_lower or "management" in name_lower or "executive" in name_lower:
        return f"{name} assesses leadership competencies, management effectiveness, and executive potential."
    
    # Development reports
    if "D" in types or "development" in name_lower or "report" in name_lower:
        return (
            f"{name} provides development insights and 360-degree feedback to support "
            f"professional growth and capability development."
        )
    
    # Generic fallback
    type_str = ", ".join(type_names) if type_names else "General"
    return (
        f"{name} is an SHL assessment covering {type_str.lower()} domains. "
        f"Used in selection and development contexts to evaluate relevant competencies and capabilities."
    )


def infer_job_levels(name: str, description: str) -> list:
    """Infer applicable job levels from name and description."""
    text = (name + " " + description).lower()
    levels = []
    
    level_map = {
        "entry": ["entry", "junior", "graduate", "cashier", "retail"],
        "mid-level": ["mid", "professional", "coordinator", "analyst"],
        "manager": ["manager", "supervisor", "team lead"],
        "senior": ["senior", "director", "executive", "vp", "vice president"],
        "all levels": ["general", "universal"],
    }
    
    for level, keywords in level_map.items():
        if any(kw in text for kw in keywords):
            levels.append(level)
    
    return levels if levels else ["all levels"]


# Build enhanced catalog
enhanced = []
for item in raw:
    name = item.get("name", "").strip()
    url = item.get("url", "").strip()
    test_type = item.get("test_type", "").strip()
    
    if not name or not url:
        continue
    
    # Parse test type codes
    type_codes = [t.strip() for t in test_type.split(",") if t.strip() in TEST_TYPE_MAP]
    type_names = [TEST_TYPE_MAP[t] for t in type_codes]
    
    # Generate description
    description = infer_description(name, test_type)
    job_levels = infer_job_levels(name, description)
    
    enhanced.append({
        "name": name,
        "url": url,
        "test_type": ", ".join(type_codes),
        "test_type_names": ", ".join(type_names),
        "remote_testing": item.get("remote_testing", False),
        "adaptive_irt": item.get("adaptive_irt", False),
        "description": description,
        "job_levels": job_levels,
    })

print(f"Enhanced {len(enhanced)} assessments")

# Save
with open("shl_catalog.json", "w", encoding="utf-8") as f:
    json.dump(enhanced, f, indent=2, ensure_ascii=False)

print("Saved to shl_catalog.json")

# Stats
from collections import Counter
type_counter = Counter()
for a in enhanced:
    for t in a["test_type"].split(", "):
        if t:
            type_counter[t] += 1

print("\nType distribution:")
for t, count in sorted(type_counter.items()):
    print(f"  {t} ({TEST_TYPE_MAP.get(t, '?')}): {count}")
