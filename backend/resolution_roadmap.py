"""
CivicResolve Secure — Resolution Roadmap Engine
Generates step-by-step resolution workflows for complaints.
Maps each governance sector to responsible departments with ordered task pipelines.
When multiple departments are involved, builds a sequential chain: Dept A → Dept B → Dept C.
"""
import random
from datetime import datetime, timedelta


# ═══════════════════════════════════════════════════════════════
#  DEPARTMENT TASK MAPPINGS
#  Each sector maps to an ordered list of departments.
#  Each department has specific tasks, a responsible authority,
#  and an estimated completion time.
# ═══════════════════════════════════════════════════════════════

DEPARTMENT_WORKFLOWS = {
    "Water & Sanitation": [
        {
            "department": "Water Supply Department",
            "authority": "Junior Engineer (Water)",
            "level": "local_officer",
            "icon": "💧",
            "tasks": [
                {"task": "Inspect reported pipeline/water source at location", "hours": 4},
                {"task": "Identify root cause of supply disruption", "hours": 2},
                {"task": "Deploy emergency water tanker if supply is critical", "hours": 6},
                {"task": "Repair pipeline/restore water supply", "hours": 24},
                {"task": "Verify water flow restoration with affected residents", "hours": 2},
            ]
        },
        {
            "department": "Public Health Department",
            "authority": "Health Inspector",
            "level": "local_officer",
            "icon": "🏥",
            "tasks": [
                {"task": "Collect water samples for quality testing", "hours": 4},
                {"task": "Test for bacterial contamination and chemical levels", "hours": 12},
                {"task": "Issue health advisory if contamination detected", "hours": 2},
                {"task": "Deploy medical response if residents report illness", "hours": 6},
            ]
        },
        {
            "department": "Sanitation Division",
            "authority": "Sanitation Supervisor",
            "level": "local_officer",
            "icon": "🧹",
            "tasks": [
                {"task": "Inspect drainage and sewage systems in the area", "hours": 4},
                {"task": "Clear blockages and repair sewage overflows", "hours": 12},
                {"task": "Disinfect affected public areas", "hours": 6},
            ]
        }
    ],

    "Roads & Infrastructure": [
        {
            "department": "Public Works Department (PWD)",
            "authority": "Assistant Engineer (Roads)",
            "level": "local_officer",
            "icon": "🛣️",
            "tasks": [
                {"task": "Site inspection and damage assessment of reported area", "hours": 4},
                {"task": "Prepare cost estimate and material requisition", "hours": 8},
                {"task": "Deploy emergency pothole patching / barricades", "hours": 6},
                {"task": "Complete road resurfacing and structural repair", "hours": 48},
                {"task": "Quality inspection of completed repair work", "hours": 4},
            ]
        },
        {
            "department": "Traffic Management Cell",
            "authority": "Traffic Inspector",
            "level": "local_officer",
            "icon": "🚦",
            "tasks": [
                {"task": "Install temporary warning signs and reflectors", "hours": 2},
                {"task": "Arrange traffic diversion if road is unsafe", "hours": 4},
                {"task": "Remove diversions after repairs are completed", "hours": 2},
            ]
        },
        {
            "department": "Street Lighting Division",
            "authority": "Electrical Supervisor",
            "level": "local_officer",
            "icon": "💡",
            "tasks": [
                {"task": "Inspect and restore streetlights in repaired area", "hours": 4},
                {"task": "Install reflective road markers for safety", "hours": 4},
            ]
        }
    ],

    "Electricity": [
        {
            "department": "Electricity Board (KSEB/DISCOM)",
            "authority": "Line Inspector",
            "level": "local_officer",
            "icon": "⚡",
            "tasks": [
                {"task": "Isolate power in affected area for safety", "hours": 1},
                {"task": "Deploy line repair crew to reported location", "hours": 4},
                {"task": "Inspect transformer and distribution infrastructure", "hours": 6},
                {"task": "Complete electrical repair and restoration", "hours": 12},
                {"task": "Verify power restoration with load testing", "hours": 2},
            ]
        },
        {
            "department": "Tree Clearing Division",
            "authority": "Forest Range Officer",
            "level": "local_officer",
            "icon": "🌳",
            "tasks": [
                {"task": "Clear fallen trees/branches from power lines", "hours": 6},
                {"task": "Trim vegetation near power corridors", "hours": 12},
            ]
        },
        {
            "department": "Public Safety Unit",
            "authority": "Safety Officer",
            "level": "local_officer",
            "icon": "🛡️",
            "tasks": [
                {"task": "Secure area around exposed/damaged electrical lines", "hours": 2},
                {"task": "Alert nearby residents about electrocution hazard", "hours": 1},
                {"task": "Remove safety cordons after repair completion", "hours": 1},
            ]
        }
    ],

    "Public Health": [
        {
            "department": "Primary Health Centre (PHC)",
            "authority": "Medical Officer",
            "level": "local_officer",
            "icon": "🏥",
            "tasks": [
                {"task": "Deploy mobile health unit to affected area", "hours": 6},
                {"task": "Conduct health screening of affected population", "hours": 12},
                {"task": "Provide immediate medical treatment for reported cases", "hours": 24},
                {"task": "Issue preventive medicine and health kits", "hours": 6},
            ]
        },
        {
            "department": "Disease Surveillance Unit",
            "authority": "Epidemiologist",
            "level": "district_authority",
            "icon": "🔬",
            "tasks": [
                {"task": "Activate disease surveillance protocol", "hours": 2},
                {"task": "Collect and analyze samples for pathogen identification", "hours": 24},
                {"task": "Map disease spread pattern and identify source", "hours": 12},
                {"task": "Report findings to district health authority", "hours": 4},
            ]
        },
        {
            "department": "Sanitation & Hygiene Division",
            "authority": "Sanitation Inspector",
            "level": "local_officer",
            "icon": "🧼",
            "tasks": [
                {"task": "Inspect sanitation conditions at reported location", "hours": 4},
                {"task": "Deploy fogging/disinfection in affected areas", "hours": 8},
                {"task": "Organize community hygiene awareness campaign", "hours": 12},
            ]
        }
    ],

    "Waste Management": [
        {
            "department": "Solid Waste Management Cell",
            "authority": "Ward Sanitation Officer",
            "level": "local_officer",
            "icon": "♻️",
            "tasks": [
                {"task": "Deploy waste collection vehicle to reported dump site", "hours": 4},
                {"task": "Complete debris removal and site cleanup", "hours": 8},
                {"task": "Install additional waste bins at identified hotspot", "hours": 12},
                {"task": "Establish regular collection schedule for the area", "hours": 6},
            ]
        },
        {
            "department": "Environmental Health Unit",
            "authority": "Environmental Inspector",
            "level": "local_officer",
            "icon": "🌍",
            "tasks": [
                {"task": "Assess health hazards from waste accumulation", "hours": 4},
                {"task": "Deploy pest control measures (rat/mosquito)", "hours": 12},
                {"task": "Issue compliance notice to violators if applicable", "hours": 2},
            ]
        },
        {
            "department": "Public Awareness Division",
            "authority": "Community Coordinator",
            "level": "local_officer",
            "icon": "📢",
            "tasks": [
                {"task": "Conduct waste segregation awareness drive", "hours": 8},
                {"task": "Distribute segregation bins to households", "hours": 12},
            ]
        }
    ],

    "Transport": [
        {
            "department": "Transport Authority",
            "authority": "Regional Transport Officer",
            "level": "district_authority",
            "icon": "🚌",
            "tasks": [
                {"task": "Survey reported route for service adequacy", "hours": 8},
                {"task": "Increase bus frequency on under-served route", "hours": 24},
                {"task": "Optimize route schedule based on demand data", "hours": 12},
            ]
        },
        {
            "department": "Traffic Police",
            "authority": "Traffic Sub-Inspector",
            "level": "local_officer",
            "icon": "👮",
            "tasks": [
                {"task": "Deploy traffic management personnel at congestion point", "hours": 2},
                {"task": "Review and optimize traffic signal timings", "hours": 12},
                {"task": "Implement one-way or diversion plan if needed", "hours": 6},
            ]
        },
        {
            "department": "Road Safety Division",
            "authority": "Road Safety Officer",
            "level": "local_officer",
            "icon": "🛡️",
            "tasks": [
                {"task": "Install pedestrian crossing and speed limit signage", "hours": 8},
                {"task": "Mark road lanes and zebra crossings", "hours": 12},
            ]
        }
    ],

    "Environmental Issues": [
        {
            "department": "Pollution Control Board",
            "authority": "Environmental Engineer",
            "level": "state_department",
            "icon": "🏭",
            "tasks": [
                {"task": "Deploy air/water quality monitoring team", "hours": 6},
                {"task": "Collect and analyze environmental samples", "hours": 24},
                {"task": "Issue compliance notice to identified pollution source", "hours": 4},
                {"task": "Monitor compliance and re-test after remediation", "hours": 48},
            ]
        },
        {
            "department": "Forest & Wildlife Department",
            "authority": "District Forest Officer",
            "level": "district_authority",
            "icon": "🌲",
            "tasks": [
                {"task": "Assess green cover impact and encroachment", "hours": 12},
                {"task": "Coordinate habitat restoration if needed", "hours": 24},
            ]
        },
        {
            "department": "Municipal Health Division",
            "authority": "Environmental Health Officer",
            "level": "local_officer",
            "icon": "🏥",
            "tasks": [
                {"task": "Assess health impact on surrounding population", "hours": 8},
                {"task": "Provide health advisories and protective measures", "hours": 4},
            ]
        }
    ],

    "Social Welfare Delivery": [
        {
            "department": "District Social Welfare Office",
            "authority": "District Welfare Officer",
            "level": "district_authority",
            "icon": "🤝",
            "tasks": [
                {"task": "Verify beneficiary records and eligibility", "hours": 12},
                {"task": "Expedite pending benefit disbursements", "hours": 24},
                {"task": "Audit DBT records for identified delays", "hours": 12},
            ]
        },
        {
            "department": "Block Development Office",
            "authority": "Block Development Officer",
            "level": "local_officer",
            "icon": "📋",
            "tasks": [
                {"task": "Conduct field verification of reported case", "hours": 8},
                {"task": "Schedule awareness camp for scheme eligibility", "hours": 24},
                {"task": "Establish local help desk for claim assistance", "hours": 12},
            ]
        },
        {
            "department": "Women & Child Development",
            "authority": "ICDS Supervisor",
            "level": "local_officer",
            "icon": "👩‍👧",
            "tasks": [
                {"task": "Ensure Anganwadi/ICDS supplies are replenished", "hours": 12},
                {"task": "Verify mid-day meal program compliance", "hours": 8},
                {"task": "Report supply chain gaps to district office", "hours": 4},
            ]
        }
    ],

    "Disaster Response": [
        {
            "department": "District Disaster Management Authority",
            "authority": "District Collector / Magistrate",
            "level": "district_authority",
            "icon": "🚨",
            "tasks": [
                {"task": "Activate district disaster management protocol", "hours": 1},
                {"task": "Coordinate multi-agency emergency response", "hours": 2},
                {"task": "Establish relief camps and supply distribution", "hours": 6},
                {"task": "Begin damage assessment for compensation", "hours": 24},
            ]
        },
        {
            "department": "NDRF/SDRF Teams",
            "authority": "NDRF Commander",
            "level": "central_oversight",
            "icon": "🆘",
            "tasks": [
                {"task": "Deploy rescue and relief teams to affected area", "hours": 4},
                {"task": "Conduct search and rescue operations", "hours": 24},
                {"task": "Evacuate vulnerable populations", "hours": 12},
            ]
        },
        {
            "department": "Revenue & Relief Department",
            "authority": "Tahsildar / Revenue Officer",
            "level": "district_authority",
            "icon": "💰",
            "tasks": [
                {"task": "Enumerate affected families and properties", "hours": 24},
                {"task": "Process emergency relief compensation claims", "hours": 48},
                {"task": "Distribute relief materials and provisions", "hours": 12},
            ]
        }
    ],

    # Fallback for categories not explicitly mapped
    "General Administration": [
        {
            "department": "Administrative Office",
            "authority": "Administrative Officer",
            "level": "local_officer",
            "icon": "🏛️",
            "tasks": [
                {"task": "Review and categorize the complaint", "hours": 4},
                {"task": "Assign to relevant department for investigation", "hours": 8},
                {"task": "Follow up with assigned department for resolution", "hours": 24},
                {"task": "Verify resolution and close complaint", "hours": 4},
            ]
        }
    ],

    "Education & Welfare": [
        {
            "department": "Education Department",
            "authority": "Block Education Officer",
            "level": "district_authority",
            "icon": "📚",
            "tasks": [
                {"task": "Inspect reported institution and verify complaint", "hours": 8},
                {"task": "Coordinate with school/centre administration", "hours": 4},
                {"task": "Deploy supply replenishment if resource shortage", "hours": 24},
            ]
        },
        {
            "department": "ICDS / Anganwadi Division",
            "authority": "ICDS Supervisor",
            "level": "local_officer",
            "icon": "👶",
            "tasks": [
                {"task": "Verify food/supply delivery to children's centres", "hours": 6},
                {"task": "Ensure mid-day meal program continuity", "hours": 12},
                {"task": "Report gaps to district welfare office", "hours": 4},
            ]
        },
        {
            "department": "Social Welfare Department",
            "authority": "District Welfare Officer",
            "level": "district_authority",
            "icon": "🤝",
            "tasks": [
                {"task": "Assess impact on beneficiary families", "hours": 12},
                {"task": "Expedite emergency aid for affected families", "hours": 24},
            ]
        }
    ],

    "Public Safety": [
        {
            "department": "Local Police Station",
            "authority": "Station House Officer (SHO)",
            "level": "local_officer",
            "icon": "👮",
            "tasks": [
                {"task": "Dispatch patrol to reported area", "hours": 2},
                {"task": "Investigate reported threat/incident", "hours": 8},
                {"task": "Coordinate with animal control if applicable", "hours": 4},
            ]
        },
        {
            "department": "Animal Control Department",
            "authority": "Animal Welfare Officer",
            "level": "local_officer",
            "icon": "🐕",
            "tasks": [
                {"task": "Deploy animal control team to reported area", "hours": 6},
                {"task": "Capture and vaccinate stray animals", "hours": 12},
                {"task": "Establish regular patrolling near schools/public areas", "hours": 24},
            ]
        },
        {
            "department": "Municipal Health Division",
            "authority": "Health Inspector",
            "level": "local_officer",
            "icon": "🏥",
            "tasks": [
                {"task": "Provide medical assistance to affected persons", "hours": 4},
                {"task": "Administer anti-rabies vaccination if animal attack", "hours": 2},
            ]
        }
    ],

    "Electricity & Lighting": [
        {
            "department": "Electricity Board (KSEB/DISCOM)",
            "authority": "Line Inspector",
            "level": "local_officer",
            "icon": "⚡",
            "tasks": [
                {"task": "Isolate power in affected area for safety", "hours": 1},
                {"task": "Deploy line repair crew to reported location", "hours": 4},
                {"task": "Inspect transformer and distribution infrastructure", "hours": 6},
                {"task": "Complete electrical repair and restoration", "hours": 12},
                {"task": "Verify power restoration with load testing", "hours": 2},
            ]
        },
        {
            "department": "Street Lighting Division",
            "authority": "Electrical Supervisor",
            "level": "local_officer",
            "icon": "💡",
            "tasks": [
                {"task": "Inspect reported streetlight failure", "hours": 4},
                {"task": "Replace faulty bulbs/fixtures/wiring", "hours": 8},
                {"task": "Restore lighting and verify operation at night", "hours": 4},
            ]
        },
        {
            "department": "Public Safety Unit",
            "authority": "Safety Officer",
            "level": "local_officer",
            "icon": "🛡️",
            "tasks": [
                {"task": "Secure area around exposed/damaged electrical lines", "hours": 2},
                {"task": "Alert nearby residents about electrocution hazard", "hours": 1},
            ]
        }
    ],

    "Roads & Transport": [
        {
            "department": "Public Works Department (PWD)",
            "authority": "Assistant Engineer (Roads)",
            "level": "local_officer",
            "icon": "🛣️",
            "tasks": [
                {"task": "Site inspection and damage assessment", "hours": 4},
                {"task": "Prepare cost estimate and material requisition", "hours": 8},
                {"task": "Deploy emergency pothole patching / barricades", "hours": 6},
                {"task": "Complete road resurfacing and structural repair", "hours": 48},
                {"task": "Quality inspection of completed work", "hours": 4},
            ]
        },
        {
            "department": "Traffic Management Cell",
            "authority": "Traffic Inspector",
            "level": "local_officer",
            "icon": "🚦",
            "tasks": [
                {"task": "Install warning signs and safety reflectors", "hours": 2},
                {"task": "Arrange traffic diversion if road is unsafe", "hours": 4},
            ]
        }
    ],
}


# ═══════════════════════════════════════════════════════════════
#  AUTHORITY LEVEL LABELS
# ═══════════════════════════════════════════════════════════════

AUTHORITY_LABELS = {
    "local_officer": "Local Officer / Panchayath",
    "district_authority": "District Authority",
    "state_department": "State Department",
    "central_oversight": "Central Oversight",
    "system_admin": "System Administrator",
}


# ═══════════════════════════════════════════════════════════════
#  CROSS-SECTOR COORDINATION RULES
#  When a complaint involves multiple sectors,
#  additional coordination steps are injected.
# ═══════════════════════════════════════════════════════════════

CROSS_SECTOR_COORDINATION = {
    ("Water & Sanitation", "Public Health"): {
        "coordination_task": "Joint inspection by Water and Health departments for contamination assessment",
        "meeting": "Emergency coordination meeting between Water Supply and PHC",
        "hours": 4,
    },
    ("Roads & Infrastructure", "Transport"): {
        "coordination_task": "Joint assessment of road condition impact on public transport routes",
        "meeting": "Coordination between PWD and Transport Authority",
        "hours": 4,
    },
    ("Environmental Issues", "Public Health"): {
        "coordination_task": "Joint environmental health impact assessment",
        "meeting": "Coordination between Pollution Control and Health departments",
        "hours": 6,
    },
    ("Waste Management", "Public Health"): {
        "coordination_task": "Joint waste-related health hazard assessment",
        "meeting": "Coordination between Waste Management and Health Inspector",
        "hours": 4,
    },
    ("Disaster Response", "Public Health"): {
        "coordination_task": "Integrated disaster medical response deployment",
        "meeting": "Emergency coordination between DDMA and Health authorities",
        "hours": 2,
    },
}


def generate_resolution_roadmap(complaint: dict) -> dict:
    """
    Generate a complete resolution roadmap for a complaint.

    Returns a structured roadmap with:
    - Ordered departments (pipeline)
    - Per-department task checklists
    - Estimated timelines
    - Cross-sector coordination steps
    - Authority assignments
    """
    category = complaint.get("category", "General Administration")
    priority = complaint.get("priority", "medium")
    status = complaint.get("status", "submitted")
    complaint_id = complaint.get("id", 0)
    pipeline_step_val = complaint.get("pipeline_step", 1)
    affected_sectors = []

    # Get AI analysis if available
    ai_analysis = complaint.get("ai_analysis", {})
    if ai_analysis:
        affected_sectors = ai_analysis.get("affected_sectors", [])

    # Determine sectors involved
    if not affected_sectors:
        affected_sectors = [category]

    # Get primary workflow
    primary_workflow = DEPARTMENT_WORKFLOWS.get(category, DEPARTMENT_WORKFLOWS.get("General Administration"))
    if not primary_workflow:
        primary_workflow = DEPARTMENT_WORKFLOWS["General Administration"]

    # Build the pipeline steps
    pipeline = []
    step_number = 1

    # Step 0: Admin receives and categorizes
    pipeline.append({
        "step": step_number,
        "phase": "intake",
        "department": "Administrative Office",
        "authority": "Receiving Officer",
        "level": "local_officer",
        "level_label": AUTHORITY_LABELS.get("local_officer", ""),
        "icon": "🏛️",
        "status": _determine_step_status(status, step_number, pipeline_step_val),
        "tasks": [
            {"task": "Receive and log citizen complaint", "hours": 1, "done": _is_task_done(status, step_number, pipeline_step_val)},
            {"task": "AI-powered category classification and priority assessment", "hours": 0.5, "done": _is_task_done(status, step_number, pipeline_step_val)},
            {"task": "Route complaint to primary responsible department", "hours": 1, "done": _is_task_done(status, step_number, pipeline_step_val)},
        ],
        "estimated_hours": 2.5,
        "forward_to": primary_workflow[0]["department"] if primary_workflow else "Administrative Review",
        "forward_action": f"Route complaint to {primary_workflow[0]['department']}" if primary_workflow else "Forward for review",
        "show_forward_button": _determine_step_status(status, step_number, pipeline_step_val) == "in_progress",
    })
    step_number += 1

    # Main department steps from the workflow
    for i, dept_info in enumerate(primary_workflow):
        dept_step = {
            "step": step_number,
            "phase": "execution",
            "department": dept_info["department"],
            "authority": dept_info["authority"],
            "level": dept_info["level"],
            "level_label": AUTHORITY_LABELS.get(dept_info["level"], ""),
            "icon": dept_info["icon"],
            "status": _determine_step_status(status, step_number, pipeline_step_val),
            "tasks": [],
            "estimated_hours": 0,
            "show_forward_button": False
        }
        for task_info in dept_info["tasks"]:
            dept_step["tasks"].append({
                "task": task_info["task"],
                "hours": task_info["hours"],
                "done": _is_task_done(status, step_number, pipeline_step_val),
            })
            dept_step["estimated_hours"] += task_info["hours"]

        # Add cross-sector coordination if this isn't the last department
        if i < len(primary_workflow) - 1:
            dept_step["forward_to"] = primary_workflow[i + 1]["department"]
            dept_step["forward_action"] = f"Forward findings and handover to {primary_workflow[i + 1]['department']}"
        else:
            dept_step["forward_to"] = "Administrative Review"
            dept_step["forward_action"] = "Forward for final review and archiving"

        if dept_step["status"] == "in_progress":
            dept_step["show_forward_button"] = True

        pipeline.append(dept_step)
        step_number += 1

    # Check for cross-sector coordination needs
    coordination_steps = []
    if len(affected_sectors) > 1:
        for s1 in affected_sectors:
            for s2 in affected_sectors:
                if s1 != s2:
                    key = (s1, s2)
                    coord = CROSS_SECTOR_COORDINATION.get(key)
                    if coord and coord not in coordination_steps:
                        coordination_steps.append(coord)

    # Final resolution step
    pipeline.append({
        "step": step_number,
        "phase": "resolution",
        "department": "Administrative Review",
        "authority": "Supervising Officer",
        "level": "district_authority",
        "level_label": AUTHORITY_LABELS.get("district_authority", ""),
        "icon": "✅",
        "status": _determine_step_status(status, step_number, pipeline_step_val),
        "tasks": [
            {"task": "Review resolution reports from all departments", "hours": 4, "done": _is_task_done(status, step_number, pipeline_step_val)},
            {"task": "Verify citizen satisfaction and complaint resolution", "hours": 2, "done": _is_task_done(status, step_number, pipeline_step_val)},
            {"task": "Close complaint and archive records", "hours": 1, "done": _is_task_done(status, step_number, pipeline_step_val)},
        ],
        "estimated_hours": 7,
        "forward_to": None,
        "show_forward_button": False
    })

    # Calculate totals
    total_hours = sum(step["estimated_hours"] for step in pipeline)
    total_tasks = sum(len(step["tasks"]) for step in pipeline)
    completed_tasks = sum(1 for step in pipeline for task in step["tasks"] if task.get("done"))

    # Adjust timeline based on priority
    priority_multipliers = {
        "emergency": 0.25,  # 4x faster
        "critical": 0.5,    # 2x faster
        "high": 0.75,
        "medium": 1.0,
        "low": 1.5,
    }
    adjusted_hours = total_hours * priority_multipliers.get(priority, 1.0)

    roadmap = {
        "complaint_id": complaint_id,
        "category": category,
        "priority": priority,
        "current_status": status,
        "affected_sectors": affected_sectors,
        "pipeline": pipeline,
        "coordination_steps": coordination_steps,
        "summary": {
            "total_departments": len(pipeline),
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "progress_percent": round(completed_tasks / max(total_tasks, 1) * 100, 1),
            "estimated_hours": round(adjusted_hours, 1),
            "estimated_days": round(adjusted_hours / 8, 1),  # 8-hour workday
            "priority_note": _get_priority_timeline_note(priority),
        },
    }

    return roadmap


def _determine_step_status(complaint_status: str, step_number: int, current_pipeline_step: int) -> str:
    """Determine the status of a roadmap step based on the pipeline progress."""
    if complaint_status == "rejected":
        return "rejected"
    if complaint_status in ["resolved", "closed"]:
        return "completed"
    if step_number < current_pipeline_step:
        return "completed"
    elif step_number == current_pipeline_step:
        return "in_progress"
    else:
        return "pending"


def _is_task_done(complaint_status: str, step_number: int, current_pipeline_step: int) -> bool:
    """Check if tasks in a step should be marked as done."""
    step_status = _determine_step_status(complaint_status, step_number, current_pipeline_step)
    return step_status == "completed"


def _get_priority_timeline_note(priority: str) -> str:
    """Get a human-readable timeline note based on priority."""
    notes = {
        "emergency": "⚡ EMERGENCY PROTOCOL — All departments activated simultaneously. Target: 2-6 hours.",
        "critical": "🔴 CRITICAL — Priority fast-track. Departments work with expedited timelines. Target: 24-48 hours.",
        "high": "🟠 HIGH PRIORITY — Accelerated processing. Target: 3-5 working days.",
        "medium": "🟡 STANDARD — Normal processing timeline. Target: 7-14 working days.",
        "low": "🟢 LOW PRIORITY — Routine scheduling. Target: 15-30 working days.",
    }
    return notes.get(priority, notes["medium"])
