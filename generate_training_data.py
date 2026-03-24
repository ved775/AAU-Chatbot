"""
Generate comprehensive training data from university_data.json
"""

import json

def generate_training_data():
    """Generate all Q&A pairs from structured data"""
    print("=" * 70)
    print("GENERATING COMPREHENSIVE TRAINING DATA")
    print("=" * 70)
    
    # Load data
    with open('university_data.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    qa_pairs = []
    
    # University information
    print("\n[1/7] Processing university information...")
    univ = data['university']
    
    # Basic university info
    qa_pairs.extend([
        {
            "q": "What is AAU?",
            "a": f"{univ['name']} ({univ['short_name']}) is {univ['description']}"
        },
        {
            "q": "Tell me about Anand Agricultural University",
            "a": f"{univ['name']} is {univ['description']} Established in {univ['established']}, located in {univ['location']}."
        },
        {
            "q": "When was AAU established?",
            "a": f"Anand Agricultural University was established in {univ['established']}."
        }
    ])
    
    # Current administration
    admin = univ.get('current_administration', {})
    
    if 'vice_chancellor' in admin:
        qa_pairs.extend([
            {
                "q": "Who is the Vice Chancellor of AAU?",
                "a": f"{admin['vice_chancellor']['name']} is the Vice Chancellor of Anand Agricultural University."
            },
            {
                "q": f"Who is {admin['vice_chancellor']['name']}?",
                "a": f"{admin['vice_chancellor']['name']} is the Vice Chancellor of Anand Agricultural University."
            }
        ])
    
    if 'registrar' in admin:
        qa_pairs.append({
            "q": "Who is the Registrar?",
            "a": f"{admin['registrar']['name']} is the Registrar of Anand Agricultural University."
        })
    
    if 'director_research_dean_pg' in admin:
        qa_pairs.append({
            "q": "Who is the Director of Research?",
            "a": f"{admin['director_research_dean_pg']['name']} is the {admin['director_research_dean_pg']['designation']} at Anand Agricultural University."
        })
    
    # Former Vice Chancellors
    if 'former_vice_chancellors' in univ:
        for former in univ['former_vice_chancellors']:
            qa_pairs.append({
                "q": f"Who is {former['name']}?",
                "a": f"{former['name']} is a {former['period']} Vice Chancellor of Anand Agricultural University."
            })
        
        qa_pairs.append({
            "q": "List of former Vice Chancellors",
            "a": "Former Vice Chancellors of AAU: " + ", ".join([f"{fvc['name']} ({fvc['period']})" for fvc in univ['former_vice_chancellors']])
        })
    
    # Colleges
    print("[2/7] Processing colleges...")
    
    # College list
    college_names = [c['name'] for c in data['colleges']]
    qa_pairs.extend([
        {
            "q": "List of colleges in AAU",
            "a": f"Anand Agricultural University has {len(college_names)} colleges: " + ", ".join(college_names)
        },
        {
            "q": "How many colleges are there in AAU?",
            "a": f"Anand Agricultural University has {len(college_names)} constituent colleges."
        },
        {
            "q": "What are the colleges in AAU?",
            "a": "Colleges in AAU: " + ", ".join(college_names)
        }
    ])
    
    # Each college
    print("[3/7] Processing college details...")
    for college in data['colleges']:
        # College description
        qa_pairs.extend([
            {
                "q": f"Tell me about {college['name']}",
                "a": f"{college['name']} ({college['short_name']}), {college['location']}. {college['description']} Established in {college['established']}."
            },
            {
                "q": f"What is {college['short_name']}?",
                "a": f"{college['short_name']} is {college['name']}, located in {college['location']}. {college['description']}"
            },
            {
                "q": f"{college['name']}",
                "a": f"{college['name']} ({college['short_name']}), {college['location']}. {college['description']}"
            }
        ])
        
        # Current principal
        principal = college['current_principal']
        designation = principal.get('designation', 'Principal')
        qa_pairs.extend([
            {
                "q": f"Who is the principal of {college['name']}?",
                "a": f"{principal['name']} is the {designation} of {college['name']}, AAU."
            },
            {
                "q": f"Who is the principal of {college['short_name']}?",
                "a": f"{principal['name']} is the {designation} of {college['name']}."
            },
            {
                "q": f"Principal of {college['name']}",
                "a": f"{principal['name']} is the Principal of {college['name']}."
            }
        ])
        
        # Former principals
        if 'former_principals' in college and college['former_principals']:
            for former in college['former_principals']:
                qa_pairs.append({
                    "q": f"Former principal of {college['name']}",
                    "a": f"{former['name']} was a former principal of {college['name']} ({former['period']})."
                })
        
        # Faculty
        print(f"[4/7] Processing faculty for {college['short_name']}...")
        for faculty in college['faculty']:
            # Basic info
            roles_text = ""
            if 'additional_roles' in faculty and faculty['additional_roles']:
                roles_text = f" Additional roles: {', '.join(faculty['additional_roles'])}."
            
            spec_text = ""
            if 'specialization' in faculty:
                spec_text = f" Specialization: {faculty['specialization']}."
            
            contact_text = ""
            if 'contact' in faculty:
                contact_parts = []
                if faculty['contact'].get('email'):
                    contact_parts.append(f"Email: {faculty['contact']['email']}")
                if faculty['contact'].get('phone'):
                    contact_parts.append(f"Phone: {faculty['contact']['phone']}")
                if contact_parts:
                    contact_text = f" Contact: {', '.join(contact_parts)}."
            
            full_info = f"{faculty['name']} is {faculty['designation']}, {faculty['department']}, {college['name']}, AAU.{roles_text}{spec_text}{contact_text}"
            
            qa_pairs.extend([
                {
                    "q": f"Who is {faculty['name']}?",
                    "a": full_info
                },
                {
                    "q": f"{faculty['name']}",
                    "a": full_info
                },
                {
                    "q": f"Information about {faculty['name']}",
                    "a": full_info
                }
            ])
            
            # Additional roles
            if 'additional_roles' in faculty:
                for role in faculty['additional_roles']:
                    qa_pairs.append({
                        "q": f"Who is the {role}?",
                        "a": f"{faculty['name']} is the {role} at {college['name']}, Anand Agricultural University."
                    })
                    qa_pairs.append({
                        "q": f"{role} of {college['short_name']}",
                        "a": f"{faculty['name']} is the {role}."
                    })
        
        # Complete Faculty list
        if college['faculty']:
            # Detailed list
            faculty_details = []
            for f in college['faculty']:
                roles = f" - {', '.join(f['additional_roles'])}" if f.get('additional_roles') else ""
                faculty_details.append(f"{f['name']} ({f['designation']}{roles})")
            
            faculty_list_detailed = "; ".join(faculty_details)
            
            qa_pairs.extend([
                {
                    "q": f"Faculty at {college['name']}",
                    "a": f"Faculty members at {college['name']}: {faculty_list_detailed}"
                },
                {
                    "q": f"Faculty of {college['short_name']}",
                    "a": f"Faculty at {college['short_name']}: {faculty_list_detailed}"
                },
                {
                    "q": f"All faculty at {college['name']}",
                    "a": f"Complete faculty list of {college['name']}: {faculty_list_detailed}"
                },
                {
                    "q": f"List of faculty at {college['short_name']}",
                    "a": f"Faculty members: {faculty_list_detailed}"
                }
            ])
        
        # Departments
        if college['departments']:
            dept_list = ", ".join(college['departments'])
            qa_pairs.extend([
                {
                    "q": f"Departments in {college['name']}",
                    "a": f"Departments in {college['name']}: {dept_list}"
                },
                {
                    "q": f"What departments are there in {college['short_name']}?",
                    "a": f"{college['short_name']} has the following departments: {dept_list}"
                }
            ])
        
        # Syllabus
        if 'programs' in college:
            print(f"[5/7] Processing syllabus for {college['short_name']}...")
            for prog_type, prog in college['programs'].items():
                qa_pairs.append({
                    "q": f"What is the syllabus of {college['name']}?",
                    "a": f"{college['name']} offers {prog['name']} ({prog['duration']}). The program includes subjects in agricultural informatics, computer science, and data analytics."
                })
                
                # Semester-wise
                if 'semesters' in prog:
                    for sem in prog['semesters']:
                        subjects = ", ".join(sem['subjects'])
                        qa_pairs.extend([
                            {
                                "q": f"Semester {sem['semester']} syllabus of {college['name']}",
                                "a": f"Semester {sem['semester']} subjects at {college['name']}: {subjects}"
                            },
                            {
                                "q": f"What are the subjects in semester {sem['semester']} of {college['short_name']}?",
                                "a": f"Semester {sem['semester']} subjects: {subjects}"
                            }
                        ])
    
    # Programs offered
    print("[6/7] Processing programs...")
    if 'programs_offered' in data:
        progs = data['programs_offered']
        
        # Undergraduate
        ug_list = ", ".join(progs['undergraduate'])
        qa_pairs.extend([
            {
                "q": "What bachelor programs does AAU offer?",
                "a": f"AAU offers the following undergraduate programs: {ug_list}"
            },
            {
                "q": "Bachelor program list",
                "a": f"Undergraduate programs at AAU: {ug_list}"
            },
            {
                "q": "UG programs at AAU",
                "a": f"AAU offers: {ug_list}"
            }
        ])
        
        # Postgraduate
        pg_list = ", ".join(progs['postgraduate'])
        qa_pairs.extend([
            {
                "q": "What PG programs does AAU offer?",
                "a": f"AAU offers the following postgraduate programs: {pg_list}"
            },
            {
                "q": "PG program list",
                "a": f"Postgraduate programs at AAU: {pg_list}"
            },
            {
                "q": "Master programs at AAU",
                "a": f"AAU offers: {pg_list}"
            }
        ])
        
        # Doctoral
        phd_list = ", ".join(progs['doctoral'])
        qa_pairs.extend([
            {
                "q": "What PhD programs does AAU offer?",
                "a": f"AAU offers the following doctoral programs: {phd_list}"
            },
            {
                "q": "PhD program list",
                "a": f"Doctoral programs at AAU: {phd_list}"
            },
            {
                "q": "Doctorate programs at AAU",
                "a": f"AAU offers: {phd_list}"
            }
        ])
    
    # Institutes
    if 'institutes' in data:
        for inst in data['institutes']:
            qa_pairs.extend([
                {
                    "q": f"What is {inst['short_name']}?",
                    "a": f"{inst['short_name']} is {inst['name']}. {inst['description']}"
                },
                {
                    "q": f"Tell me about {inst['name']}",
                    "a": f"{inst['name']} ({inst['short_name']}), {inst['location']}. {inst['description']} Director: {inst['director']}"
                },
                {
                    "q": inst['short_name'],
                    "a": f"{inst['name']} - {inst['description']}"
                }
            ])
    
    # General Q&A
    print("[7/7] Processing general Q&A...")
    for item in data['general_qa']:
        qa_pairs.append({
            "q": item['question'],
            "a": item['answer']
        })
    
    # Save to JSONL
    print("[8/8] Saving training data...")
    with open('train_data.jsonl', 'w', encoding='utf-8') as f:
        for qa in qa_pairs:
            item = {
                "messages": [
                    {"role": "user", "content": qa['q']},
                    {"role": "assistant", "content": qa['a']}
                ]
            }
            f.write(json.dumps(item, ensure_ascii=False) + '\n')
    
    print("\n" + "=" * 70)
    print("DONE!")
    print("=" * 70)
    print(f"\n✓ Generated {len(qa_pairs)} Q&A pairs")
    print(f"✓ Saved to: train_data.jsonl")
    print("\nNext steps:")
    print("1. Delete cache: del embeddings.pkl")
    print("2. Restart app: python app_simple.py")
    print("\n" + "=" * 70)

if __name__ == '__main__':
    generate_training_data()
