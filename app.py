import streamlit as st
import requests
import feedparser
from bs4 import BeautifulSoup


st.set_page_config(page_title="Job Search")


def get_indeed_jobs(keyword, location):
    jobs = []
    query = keyword.replace(" ", "+")
    place = location.replace(" ", "+")
    url = f"https://in.indeed.com/rss?q={query}&l={place}&sort=date"
    feed = feedparser.parse(url)

    for item in feed.entries[:10]:
        description = BeautifulSoup(
            item.get("summary", ""), "html.parser"
        ).get_text()

        jobs.append({
            "title": item.get("title", "Job"),
            "company": item.get("author", "Not given"),
            "location": location or "India",
            "description": description[:200],
            "link": item.get("link", "https://in.indeed.com"),
            "source": "Indeed",
        })

    return jobs


def get_internshala_jobs(keyword, location):
    jobs = []
    query = keyword.lower().replace(" ", "-")
    url = f"https://internshala.com/jobs/{query}-jobs"
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        for card in soup.select(".internship_meta")[:10]:
            title = card.select_one(".job-internship-name, .profile")
            company = card.select_one(".company_name, .company-name")
            place = card.select_one(".location_link, .locations a")
            link = card.find_parent("a") or card.select_one("a")

            job_link = url
            if link and link.get("href"):
                job_link = "https://internshala.com" + link["href"]

            jobs.append({
                "title": title.get_text(strip=True) if title else keyword,
                "company": company.get_text(strip=True) if company else "Not given",
                "location": place.get_text(strip=True) if place else location or "India",
                "description": "Open the job page to read full details.",
                "link": job_link,
                "source": "Internshala",
            })
    except requests.RequestException:
        st.warning("Internshala could not be reached.")

    return jobs


def get_search_link(source, keyword, location):
    query = keyword.replace(" ", "%20")
    place = location.replace(" ", "%20")

    if source == "LinkedIn":
        return f"https://www.linkedin.com/jobs/search/?keywords={query}&location={place}"

    job = keyword.lower().replace(" ", "-")
    city = (location or "india").lower().replace(" ", "-")
    return f"https://www.naukri.com/{job}-jobs-in-{city}"


def show_job(job):
    st.subheader(job["title"])
    st.write("Company:", job["company"])
    st.write("Location:", job["location"])
    st.write("Source:", job["source"])
    st.write(job["description"])
    st.link_button("View job", job["link"])
    st.divider()


st.title("Job Search")
st.write("Search jobs from different websites.")

keyword = st.text_input("Job title or skill")
location = st.text_input("Location", "India")
experience = st.selectbox(
    "Experience",
    ["Any", "Fresher", "1-3 years", "3-5 years", "5+ years"],
)
job_type = st.selectbox(
    "Job type",
    ["Any", "Full time", "Part time", "Internship"],
)
remote_only = st.checkbox("Remote jobs only")
sources = st.multiselect(
    "Select websites",
    ["Indeed", "Internshala", "LinkedIn", "Naukri"],
    default=["Indeed", "Internshala"],
)

if st.button("Search"):
    if not keyword:
        st.warning("Please enter a job title.")
    elif not sources:
        st.warning("Please select at least one website.")
    else:
        jobs = []
        search_keyword = keyword
        search_location = location

        if experience != "Any":
            search_keyword += " " + experience

        if job_type != "Any":
            search_keyword += " " + job_type

        if remote_only:
            search_location = "Remote"

        with st.spinner("Searching..."):
            if "Indeed" in sources:
                jobs.extend(get_indeed_jobs(search_keyword, search_location))

            if "Internshala" in sources:
                jobs.extend(get_internshala_jobs(search_keyword, search_location))

        st.write("Jobs found:", len(jobs))

        for job in jobs:
            show_job(job)

        for source in ["LinkedIn", "Naukri"]:
            if source in sources:
                link = get_search_link(source, search_keyword, search_location)
                st.link_button(f"Search on {source}", link)

        if not jobs and "LinkedIn" not in sources and "Naukri" not in sources:
            st.info("No jobs found. Try another keyword.")
