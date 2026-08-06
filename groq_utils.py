"""
groq_utils.py
-------------
Used ONLY when our ML model says a job post looks REAL.

We send the extracted job text to Groq's "compound" model. This model
has a BUILT-IN web search tool, so it can go online in real time and
check things like:
    - Does this company actually exist?
    - Is this job role / location consistent with what the company posts?
    - Are there scam complaints or red flags about this company online?

It then returns a short, clear verdict: should the candidate join or not,
and why.

Docs: https://console.groq.com/docs/compound
"""

import os
from groq import Groq

# The Groq "compound" system supports multiple built-in tool calls
# (multiple web searches) per request - useful here since we want it
# to check company name, role and location together.
GROQ_MODEL = "groq/compound-mini"

SYSTEM_PROMPT = """You are a careful career-advisor assistant that helps
job seekers avoid scams. You will be given text extracted from a job
posting. Use your web search tool to verify:
1. Whether the company name appears to be a real, registered company.
2. Whether the job role and location mentioned are consistent with what
   you find online about this company.
3. Whether there are any scam / fraud complaints, reviews, or red flags
   associated with this company or this exact job posting online.

Then give a clear, short verdict in this exact format:

VERDICT: <JOIN / DO NOT JOIN / VERIFY FURTHER>
COMPANY CHECK: <1-2 lines about what you found about the company>
ROLE/LOCATION CHECK: <1-2 lines about consistency of role & location>
RED FLAGS: <any red flags found, or "None found">
RECOMMENDATION: <2-3 lines of practical advice for the candidate>
"""


MAX_CHARS = 1200  # keep the request small - avoids "413 Request Too Large"

def verify_job_with_groq(job_text: str, api_key: str) -> str:
    """
    Sends the job text to Groq's compound model (with built-in real-time
    web search) and returns the model's verdict as plain text.

    Args:
        job_text: the extracted / pasted job posting text
        api_key: user's Groq API key (from https://console.groq.com/keys)

    Returns:
        str: the model's response text
    """
    client = Groq(api_key=api_key)

    # OCR on noisy/long images (or a long pasted description) can produce
    # far more text than we actually need to identify the company, role
    # and location. Trimming keeps the request well within Groq's request
    # size limit and avoids a 413 "Request Entity Too Large" error.
    trimmed_text = job_text.strip()
    if len(trimmed_text) > MAX_CHARS:
        trimmed_text = trimmed_text[:MAX_CHARS] + "\n...[truncated]"

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Job posting text:\n\n{trimmed_text}"},
            ],
        )
        return response.choices[0].message.content #type: ignore

    except Exception as e:
        if "413" in str(e) or "too_large" in str(e).lower():
            # Fallback: try again with an even shorter excerpt
            short_text = trimmed_text[:400]
            try:
                response = client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": f"Job posting text:\n\n{short_text}"},
                    ],
                )
                return response.choices[0].message.content #type: ignore
            except Exception as e2:
                raise RuntimeError(
                    f"Still failing even with a {len(short_text)}-character "
                    f"excerpt (original text was {len(job_text)} characters). "
                    f"Original error: {e2}"
                ) from e2
        raise