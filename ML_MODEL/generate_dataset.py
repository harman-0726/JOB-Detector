"""
generate_dataset.py
--------------------
Creates our OWN training dataset for the Fake Job Post detector.

Instead of downloading a ready-made dataset, we build one ourselves using
templates. This is exactly how many real "fake job posting" datasets look:
short job-post style text labelled as FAKE (1) or REAL (0).

FAKE job posts (based on common patterns found while researching real
fake-job/training-institute scams):
    - Urgency words: "urgent hiring", "limited seats", "seats filling fast"
    - Registration / training / security fee required
    - No proper company website / only WhatsApp number given
    - Work from home + huge salary + no experience/qualification needed
    - Vague company name ("XYZ Group of Companies", "Pvt Ltd Institute")
    - Asks to pay for "training kit", "ID card", "certificate"

REAL job posts:
    - Clear job description, responsibilities, required skills
    - Salary range mentioned realistically or "as per industry standards"
    - Official company email domain, proper interview process
    - No payment asked from candidate
    - Mentions specific technologies / qualifications / experience

Run:
    python generate_dataset.py
Produces:
    dataset.csv  (columns: text, label)  label 1 = fake, 0 = real
"""

import csv
import random

random.seed(42)

# ---------------------------------------------------------------------
# Building blocks for FAKE job posts (training-institute / scam style)
# ---------------------------------------------------------------------
fake_urgency = [
    "URGENT HIRING!!! Limited seats available, apply now.",
    "Seats filling fast, only few slots left, join today.",
    "Immediate joining, urgent requirement, don't miss this golden chance.",
    "Hurry up! Only 10 seats remaining for this batch.",
    "Urgent requirement of freshers, apply within 24 hours.",
]

fake_company = [
    "XYZ Group of Companies",
    "ABC Career Institute Pvt Ltd",
    "Bright Future Training Academy",
    "Global Skill Development Institute",
    "Shine India Career Solutions",
    "SuccessPath Consultancy",
]

fake_fee = [
    "A refundable registration fee of Rs. 500 is required to confirm your seat.",
    "Candidates must pay Rs. 999 for the training kit and ID card before joining.",
    "Please pay a small security deposit of Rs. 1500 which will be refunded after training.",
    "A one-time registration charge of Rs. 799 is mandatory to process your application.",
    "Pay Rs. 2000 for the certification course, fee is fully refundable after joining.",
]

fake_easy = [
    "No experience or qualification required, 10th pass can also apply.",
    "Anyone can join, no interview, no resume needed.",
    "Freshers and students welcome, no skills required.",
    "Work from home, just 2 hours a day, earn up to Rs 50,000 per month.",
    "Simple data entry job, no computer knowledge needed, huge salary guaranteed.",
]

fake_contact = [
    "For more details contact only on WhatsApp number given below.",
    "Send your details on WhatsApp, no email required.",
    "Call this number directly, no official email available.",
    "Message us on WhatsApp to confirm your seat immediately.",
]

fake_extra = [
    "This is a limited period offer by our training institute.",
    "Guaranteed placement after paying the course fee.",
    "100% job guarantee, salary up to 40k without any interview.",
    "Our institute has tie-up with top companies, just pay and join.",
    "Certificate and job both guaranteed after short term training.",
]

# ---------------------------------------------------------------------
# Building blocks for REAL job posts
# ---------------------------------------------------------------------
real_roles = [
    "Software Engineer", "Data Analyst", "Backend Developer",
    "Frontend Developer", "Business Analyst", "HR Executive",
    "Digital Marketing Specialist", "Mechanical Design Engineer",
    "Customer Support Associate", "Content Writer",
]

real_company = [
    "Infotech Solutions Pvt Ltd", "NextGen Systems", "Bluewave Technologies",
    "Orion Software Services", "Meridian Consulting", "Pinnacle Analytics",
    "Vertex Engineering Ltd", "Clearline Retail Pvt Ltd",
]

real_desc = [
    "We are looking for a candidate with strong problem solving skills and knowledge of {skill}.",
    "The ideal candidate should have {exp} years of relevant experience in {skill}.",
    "Responsibilities include developing features, writing clean code and collaborating with the {team} team.",
    "Candidate should hold a degree in a relevant field and have hands-on experience with {skill}.",
    "You will work closely with the product and design teams to deliver high quality solutions.",
]

skills = ["Python", "Java", "SQL", "React", "AWS", "Excel",
          "digital marketing tools", "CAD software", "communication and CRM tools",
          "content management systems"]
teams = ["engineering", "product", "marketing", "operations", "sales"]

real_process = [
    "Interested candidates can apply through our official careers page and will go through a structured interview process.",
    "Shortlisted candidates will be contacted via their official registered email for a technical interview.",
    "Please send your updated resume to careers@{company}.com, no fee is charged at any stage of hiring.",
    "The selection process includes an online assessment followed by two rounds of interviews.",
    "We follow a transparent hiring process and do not charge any fee from candidates.",
]

real_salary = [
    "Salary will be as per industry standards and based on your experience.",
    "CTC ranges from 4 to 8 LPA depending on skills and experience.",
    "We offer a competitive salary along with health insurance and other benefits.",
    "Compensation will be discussed during the interview based on your profile.",
]

# ---------------------------------------------------------------------
# SHORT / VAGUE templates - real-world scam and legitimate messages are
# often just one or two casual lines (e.g. a WhatsApp/DM/text message),
# not a full formatted job post. Without examples like these, the model
# has no signal on short text and defaults to ~50% confidence. These
# templates are intentionally brief.
# ---------------------------------------------------------------------

fake_short = [
    "hello we want to hire you join our team stipend upto 80k",
    "hi you are selected for job just pay registration fee to confirm",
    "congratulations you are shortlisted, send rs 500 for id card",
    "work from home job available, earn 50k monthly, no experience needed, contact on whatsapp",
    "hey we saw your profile, urgent opening, only whatsapp interview, join today",
    "job confirmed for you, just complete kyc by paying small refundable fee",
    "hi there is a great opportunity for you huge salary no interview required",
    "you have been selected, pay training fee first then joining letter will be issued",
    "hello sir/madam great job offer for you, message me on whatsapp for details",
    "great news you got the job, please pay processing charges to hr",
    "hi we are hiring urgently, apply now limited seats, no qualification required",
    "your resume is shortlisted, kindly deposit security amount to proceed",
]

real_short = [
    "hi, thanks for applying, we'd like to schedule a technical interview next week",
    "hello, please find attached the job description, let us know if interested",
    "we reviewed your application and would like to invite you for a first round interview",
    "thank you for your interest, our hr team will reach out via email to schedule a call",
    "hi, we're hiring for a backend developer role, please share your resume and portfolio",
    "your application has been shortlisted, please expect a call from our recruiter this week",
    "hello, we'd like to move forward with your candidacy, can you share your availability for a call",
    "thanks for reaching out, please apply through our official careers page for this role",
    "hi, we're impressed by your profile, let's set up a quick intro call to discuss the role",
    "we have an opening on our team, feel free to apply via the link on our company website",
]


SHORT_SAMPLE_RATIO = 0.3  # ~30% of samples will be short/vague-style text


def make_fake_sample():
    if random.random() < SHORT_SAMPLE_RATIO:
        return random.choice(fake_short)

    parts = [
        random.choice(fake_urgency),
        f"Company: {random.choice(fake_company)}.",
        random.choice(fake_easy),
        random.choice(fake_fee),
        random.choice(fake_contact),
        random.choice(fake_extra),
    ]
    random.shuffle(parts)
    return " ".join(parts)


def make_real_sample():
    if random.random() < SHORT_SAMPLE_RATIO:
        return random.choice(real_short)

    role = random.choice(real_roles)
    company = random.choice(real_company)
    skill = random.choice(skills)
    exp = random.choice(["1-2", "2-4", "3-5", "0-1"])
    team = random.choice(teams)
    desc = random.choice(real_desc).format(skill=skill, exp=exp, team=team)
    process = random.choice(real_process).format(
        company=company.lower().replace(" ", "").replace(".", "")
    )
    salary = random.choice(real_salary)
    parts = [
        f"We are hiring for the position of {role} at {company}.",
        desc,
        salary,
        process,
    ]
    random.shuffle(parts)
    return " ".join(parts)


def build_dataset(n_per_class=250):
    rows = []
    seen = set()
    while len([r for r in rows if r[1] == 1]) < n_per_class:
        s = make_fake_sample()
        if s not in seen:
            seen.add(s)
            rows.append((s, 1))
    while len([r for r in rows if r[1] == 0]) < n_per_class:
        s = make_real_sample()
        if s not in seen:
            seen.add(s)
            rows.append((s, 0))
    random.shuffle(rows)
    return rows


if __name__ == "__main__":
    rows = build_dataset(250)
    with open("dataset.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "label"])
        writer.writerows(rows)
    print(f"dataset.csv created with {len(rows)} rows "
          f"({sum(r[1] for r in rows)} fake, {len(rows) - sum(r[1] for r in rows)} real)")